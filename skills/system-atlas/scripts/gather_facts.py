#!/usr/bin/env python3
"""Read-only repository & PR fact collector for agent-authored HTML briefs.

Zero external Python dependencies (Python 3.10+ stdlib only).
Does NOT generate generic HTML. Outputs compact, grounded JSON facts so the
coding agent can author a sharp, visual, zero-boilerplate single-HTML brief:
  - Internal module dependency graph (AST/imports/links, fan-in/fan-out, cycles)
  - External & toolchain dependencies (package.json, pyproject.toml, requirements,
    go.mod, Cargo.toml, Terraform providers)
  - Linter/CI configs, exact code suppressions with file:line, factory artifacts,
    and recent git history / PR diff stats.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", "out", ".next", ".nuxt",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".venv", "venv", "target", "vendor", ".terraform", ".tofu", "coverage",
}

CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb", ".cs", ".swift", ".php", ".tf", ".sh", ".sql",
}

SUPPRESSION_RE = re.compile(
    r"(eslint-disable|@ts-ignore|@ts-expect-error|@ts-nocheck|#\s*type:\s*ignore|#\s*noqa\b|#\[allow\(|//\s*nolint\b)",
    re.I,
)

LINT_CONFIG_NAMES = {
    "eslint.config.js", "eslint.config.mjs", "eslint.config.ts", ".eslintrc", ".eslintrc.js", ".eslintrc.json",
    "biome.json", "biome.jsonc", "tsconfig.json", "pyproject.toml", "ruff.toml", ".ruff.toml",
    "mypy.ini", ".flake8", ".golangci.yml", ".golangci.yaml", "clippy.toml", "rustfmt.toml",
    ".pre-commit-config.yaml", "validate-jstack.mjs",
}

JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[^'"]+\s+from\s+)?|export\s+[^'"]+\s+from\s+|require\s*\(\s*)['"]([^'"]+)['"]"""
)
GO_IMPORT_RE = re.compile(r'^\s*"([^"]+)"', re.M)
RUST_USE_RE = re.compile(r"^\s*use\s+crate::([a-zA-Z0-9_]+)", re.M)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#?\s]+)")
TF_PROVIDER_RE = re.compile(r'source\s*=\s*"([^"]+)"')


def run_git(repo: Path, args: list[str]) -> str:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except Exception:
        return ""


def module_name_for(rel: Path) -> str:
    parts = rel.parts
    if len(parts) == 1:
        return "(root)"
    top = parts[0]
    if top in {"src", "apps", "packages", "services", "libs", "skills", "infra", "docs", "cmd", "internal", "pkg"} and len(parts) >= 3:
        return f"{parts[0]}/{parts[1]}"
    return top


def extract_python_imports(text: str, rel: Path) -> list[str]:
    targets: list[str] = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return targets
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                targets.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                base = rel.parent
                for _ in range(node.level - 1):
                    base = base.parent
                targets.append(str(base / Path(*node.module.split("."))) if node.module else str(base))
            elif node.module:
                targets.append(node.module.split(".")[0])
    return targets


def parse_external_deps(repo: Path, rel_paths: list[Path]) -> list[dict[str, Any]]:
    manifests: list[dict[str, Any]] = []
    for rel in rel_paths:
        fpath = repo / rel
        rel_str = rel.as_posix()
        name = rel.name
        try:
            if name == "package.json":
                pkg = json.loads(fpath.read_text(encoding="utf-8", errors="ignore"))
                deps = sorted(list((pkg.get("dependencies") or {}).keys()))
                dev_deps = sorted(list((pkg.get("devDependencies") or {}).keys()))
                if deps or dev_deps:
                    manifests.append({
                        "ecosystem": "npm/js",
                        "manifest": rel_str,
                        "dependencies": deps[:30],
                        "dev_dependencies": dev_deps[:30],
                    })
            elif name == "requirements.txt":
                pkgs = [
                    re.split(r"[=<>!~;\s\[]", ln.strip())[0]
                    for ln in fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
                    if ln.strip() and not ln.strip().startswith(("#", "-"))
                ]
                if pkgs:
                    manifests.append({"ecosystem": "python", "manifest": rel_str, "dependencies": sorted(set(pkgs))[:40]})
            elif name == "pyproject.toml":
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
                deps = re.findall(r'^\s*"([a-zA-Z0-9_.-]+)(?:\[[^\]]+\])?(?:[><=!~][^"]*)?"', txt, re.M)
                if deps:
                    manifests.append({"ecosystem": "python", "manifest": rel_str, "dependencies": sorted(set(deps))[:40]})
            elif name == "go.mod":
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
                deps = re.findall(r"^\s*([a-zA-Z0-9.-]+/[a-zA-Z0-9._/-]+)\s+v[0-9]", txt, re.M)
                if deps:
                    manifests.append({"ecosystem": "go", "manifest": rel_str, "dependencies": sorted(set(deps))[:40]})
            elif name == "Cargo.toml":
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
                in_deps = False
                deps = []
                for ln in txt.splitlines():
                    s = ln.strip()
                    if s.startswith("["):
                        in_deps = s in {"[dependencies]", "[dev-dependencies]", "[workspace.dependencies]"}
                    elif in_deps and "=" in s and not s.startswith("#"):
                        deps.append(s.split("=", 1)[0].strip())
                if deps:
                    manifests.append({"ecosystem": "rust", "manifest": rel_str, "dependencies": sorted(set(deps))[:40]})
            elif rel.suffix.lower() in {".tf", ".tofu"}:
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
                provs = sorted(set(TF_PROVIDER_RE.findall(txt)))
                if provs:
                    manifests.append({"ecosystem": "terraform", "manifest": rel_str, "dependencies": provs[:20]})
        except Exception:
            continue
    return manifests


def detect_cycles(edges: list[dict[str, Any]]) -> list[list[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for e in edges:
        adj[e["from"]].add(e["to"])
    cycles: list[list[str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for a, neighbors in adj.items():
        for b in neighbors:
            if a in adj.get(b, set()):
                pair = tuple(sorted((a, b)))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    cycles.append([pair[0], pair[1]])
    return sorted(cycles)[:20]


def gather_repo_facts(repo: Path, max_modules: int) -> dict[str, Any]:
    lang_counts: Counter[str] = Counter()
    top_dirs: Counter[str] = Counter()
    lint_configs: list[str] = []
    ci_files: list[str] = []
    factory_artifacts: dict[str, list[str]] = {
        "psp": [], "specs": [], "scenarios": [], "adrs": [],
        "verify_harnesses": [], "cde_iac": [], "formal": [], "trails": [], "prototypes": [],
    }
    suppressions: list[dict[str, Any]] = []
    root_agent_docs: list[dict[str, Any]] = []
    modules: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"files": 0, "code_files": 0, "doc_files": 0, "loc": 0, "suppressions": 0, "scripts": []}
    )
    raw_edges: dict[tuple[str, str], int] = Counter()
    file_edges: list[dict[str, str]] = []
    seen_file_edges: set[tuple[str, str]] = set()

    all_rel_paths: list[Path] = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        root_p = Path(root)
        for fname in sorted(files):
            fpath = root_p / fname
            try:
                rel = fpath.relative_to(repo)
            except ValueError:
                continue
            all_rel_paths.append(rel)

    module_lookup: dict[str, str] = {}
    for rel in all_rel_paths:
        mod = module_name_for(rel)
        module_lookup[rel.as_posix()] = mod
        module_lookup[rel.with_suffix("").as_posix()] = mod
        if len(rel.parts) >= 2:
            module_lookup[rel.parts[0]] = rel.parts[0]
            module_lookup[f"{rel.parts[0]}/{rel.parts[1]}"] = mod

    for rel in all_rel_paths:
        fpath = repo / rel
        rel_str = rel.as_posix()
        ext = rel.suffix.lower()
        mod = module_name_for(rel)
        m = modules[mod]
        m["files"] += 1
        top_dirs[rel.parts[0] if len(rel.parts) > 1 else "(root)"] += 1

        if rel.name in LINT_CONFIG_NAMES or rel_str.startswith("scripts/validate"):
            lint_configs.append(rel_str)
        if rel_str.startswith(".github/workflows/") or rel_str in {".gitlab-ci.yml", "Makefile", "justfile"}:
            ci_files.append(rel_str)
        if rel_str.startswith("docs/psp/") or rel.name == "PSP.md":
            factory_artifacts["psp"].append(rel_str)
        if "docs/specs/" in rel_str or rel.name == "feature_list.json":
            factory_artifacts["specs"].append(rel_str)
        if rel_str.startswith("scenarios/") or "/scenarios/" in rel_str:
            factory_artifacts["scenarios"].append(rel_str)
        if "docs/adr/" in rel_str or "ADR-" in rel.name:
            factory_artifacts["adrs"].append(rel_str)
        if "verify-" in rel_str and rel.name == "SKILL.md":
            factory_artifacts["verify_harnesses"].append(rel_str)
        if ext in {".tf", ".tofu"} or "infra/cde/" in rel_str:
            factory_artifacts["cde_iac"].append(rel_str)
        if ext in {".tla", ".lean", ".coq"}:
            factory_artifacts["formal"].append(rel_str)
        if ext == ".tsv" and ("audit" in rel_str or "decision" in rel_str):
            factory_artifacts["trails"].append(rel_str)
        if ext == ".html" and ("prototype" in rel_str.lower() or "mockup" in rel_str.lower()):
            factory_artifacts["prototypes"].append(rel_str)
        if len(rel.parts) == 1 and rel.name in {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules"}:
            try:
                root_agent_docs.append({"path": rel_str, "bytes": fpath.stat().st_size})
            except OSError:
                pass

        is_code = ext in CODE_EXTS
        is_doc = ext in {".md", ".mdx"}
        if is_code:
            lang_counts[ext] += 1
            m["code_files"] += 1
            if ("/scripts/" in rel_str or rel_str.startswith("scripts/")) and "/test/" not in rel_str and len(m["scripts"]) < 15:
                m["scripts"].append(rel_str)
        elif is_doc:
            m["doc_files"] += 1

        if not (is_code or is_doc):
            continue
        try:
            if fpath.stat().st_size > 400_000:
                continue
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        lines = text.splitlines()
        m["loc"] += len(lines)

        if is_code and rel.name != "gather_facts.py":
            for idx, ln in enumerate(lines, 1):
                match = SUPPRESSION_RE.search(ln)
                if match:
                    m["suppressions"] += 1
                    if len(suppressions) < 60:
                        suppressions.append({"file": rel_str, "line": idx, "token": match.group(1), "snippet": ln.strip()[:120]})

        targets: list[str] = []
        if ext == ".py":
            targets.extend(extract_python_imports(text, rel))
        elif ext in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}:
            for imp in JS_IMPORT_RE.findall(text):
                if imp.startswith("."):
                    targets.append(os.path.normpath(os.path.join(rel.parent.as_posix(), imp)).replace("\\", "/"))
                else:
                    targets.append(imp.split("/")[0])
        elif ext == ".go":
            for imp in GO_IMPORT_RE.findall(text):
                targets.append(imp.split("/")[-1])
        elif ext == ".rs":
            for imp in RUST_USE_RE.findall(text):
                targets.append(imp)
        elif is_doc:
            for href in MD_LINK_RE.findall(text):
                if href.startswith(("http://", "https://", "mailto:", "file://", "#")):
                    continue
                targets.append(os.path.normpath(os.path.join(rel.parent.as_posix(), href)).replace("\\", "/"))
            for ref in re.findall(r"`((?:\.\./)+[a-z0-9_-]+/SKILL\.md|skills/[a-z0-9_-]+(?:/[a-z0-9_.-]+)*)`", text):
                if ref.startswith(".."):
                    targets.append(os.path.normpath(os.path.join(rel.parent.as_posix(), ref)).replace("\\", "/"))
                else:
                    targets.append(ref)

        for t in targets:
            t_clean = t.lstrip("./")
            target_mod = module_lookup.get(t_clean)
            if not target_mod:
                for cand in (t_clean, t_clean.split("/")[0]):
                    if cand in modules:
                        target_mod = cand
                        break
                if not target_mod and "/" in t_clean:
                    cand_mod = module_name_for(Path(t_clean))
                    if cand_mod in modules or any(k.startswith(cand_mod + "/") for k in module_lookup):
                        target_mod = cand_mod
            if target_mod and target_mod != mod:
                raw_edges[(mod, target_mod)] += 1
                edge_key = (rel_str, target_mod)
                if edge_key not in seen_file_edges and len(file_edges) < 250:
                    seen_file_edges.add(edge_key)
                    file_edges.append({"source_file": rel_str, "source_module": mod, "target_module": target_mod})

    # Rank modules and compute fan-in / fan-out
    sorted_mods = sorted(
        modules.items(),
        key=lambda kv: (kv[1]["code_files"] * 3 + kv[1]["files"], kv[1]["loc"]),
        reverse=True,
    )[:max_modules]
    top_names = {k for k, _ in sorted_mods}

    outgoing_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    incoming_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    internal_edges: list[dict[str, Any]] = []
    for (src, dst), weight in sorted(raw_edges.items(), key=lambda x: -x[1]):
        if src in top_names and dst in top_names:
            internal_edges.append({"from": src, "to": dst, "weight": weight})
            outgoing_map[src].append({"target": dst, "weight": weight})
            incoming_map[dst].append({"source": src, "weight": weight})

    module_summary = [
        {
            "name": name,
            "files": info["files"],
            "code_files": info["code_files"],
            "doc_files": info["doc_files"],
            "loc": info["loc"],
            "suppressions": info["suppressions"],
            "scripts": info["scripts"],
            "fan_out": len(outgoing_map[name]),
            "fan_in": len(incoming_map[name]),
            "depends_on": outgoing_map[name],
            "used_by": incoming_map[name],
        }
        for name, info in sorted_mods
    ]

    raw_log = run_git(repo, ["log", "-n", "12", "--pretty=format:%h\t%cs\t%an\t%s"])
    commits = []
    for ln in raw_log.splitlines():
        parts = ln.split("\t", 3)
        if len(parts) == 4:
            commits.append({"sha": parts[0], "date": parts[1], "author": parts[2], "subject": parts[3]})

    return {
        "repo": repo.resolve().name,
        "branch": run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]) or "unknown",
        "head_sha": run_git(repo, ["rev-parse", "--short", "HEAD"]) or "uncommitted",
        "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total_files": len(all_rel_paths),
        "top_level_areas": dict(top_dirs.most_common(15)),
        "code_by_ext": dict(lang_counts.most_common(12)),
        "lint_and_validation_configs": sorted(set(lint_configs)),
        "ci_workflows": sorted(set(ci_files)),
        "root_agent_docs": root_agent_docs,
        "factory_artifacts": {k: v[:25] for k, v in factory_artifacts.items() if v},
        "modules": module_summary,
        "internal_edges": internal_edges[:80],
        "file_edges": file_edges,
        "circular_dependencies": detect_cycles(internal_edges),
        "external_dependencies": parse_external_deps(repo, all_rel_paths),
        "suppression_count": len(suppressions),
        "suppressions": suppressions,
        "recent_commits": commits,
    }


def gather_pr_facts(repo: Path, base_ref: str) -> dict[str, Any]:
    diff_range = f"{base_ref}...HEAD"
    numstat = run_git(repo, ["diff", "--numstat", diff_range])
    unified = run_git(repo, ["diff", "-U0", diff_range])
    commits_raw = run_git(repo, ["log", f"{base_ref}..HEAD", "--pretty=format:%h\t%cs\t%s"])

    if not numstat:
        diff_range = "HEAD (working tree)"
        numstat = run_git(repo, ["diff", "--numstat", "HEAD"])
        unified = run_git(repo, ["diff", "-U0", "HEAD"])
    if not numstat:
        diff_range = "HEAD~1..HEAD"
        numstat = run_git(repo, ["diff", "--numstat", "HEAD~1..HEAD"])
        unified = run_git(repo, ["diff", "-U0", "HEAD~1..HEAD"])
        commits_raw = run_git(repo, ["log", "-n", "1", "--pretty=format:%h\t%cs\t%s"])

    files = []
    touched_modules: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "added": 0, "deleted": 0})
    added_total = 0
    deleted_total = 0
    for ln in numstat.splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        add_n = int(parts[0]) if parts[0].isdigit() else 0
        del_n = int(parts[1]) if parts[1].isdigit() else 0
        added_total += add_n
        deleted_total += del_n
        mod = module_name_for(Path(parts[2]))
        touched_modules[mod]["files"] += 1
        touched_modules[mod]["added"] += add_n
        touched_modules[mod]["deleted"] += del_n
        files.append({"path": parts[2], "module": mod, "added": add_n, "deleted": del_n})

    new_suppressions = []
    cur_file = ""
    for ln in unified.splitlines():
        if ln.startswith("+++ b/"):
            cur_file = ln[6:]
        elif ln.startswith("+") and not ln.startswith("+++"):
            if Path(cur_file).suffix.lower() not in CODE_EXTS or cur_file.endswith("gather_facts.py"):
                continue
            m = SUPPRESSION_RE.search(ln)
            if m and len(new_suppressions) < 40:
                new_suppressions.append({"file": cur_file, "token": m.group(1), "line": ln[1:].strip()[:120]})

    commits = []
    for ln in commits_raw.splitlines():
        parts = ln.split("\t", 2)
        if len(parts) == 3:
            commits.append({"sha": parts[0], "date": parts[1], "subject": parts[2]})

    return {
        "repo": repo.resolve().name,
        "branch": run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]) or "unknown",
        "head_sha": run_git(repo, ["rev-parse", "--short", "HEAD"]) or "uncommitted",
        "diff_range": diff_range,
        "files_changed": len(files),
        "lines_added": added_total,
        "lines_deleted": deleted_total,
        "touched_modules": [{"name": k, **v} for k, v in sorted(touched_modules.items(), key=lambda kv: -(kv[1]["added"] + kv[1]["deleted"]))],
        "new_suppressions": new_suppressions,
        "commits": commits,
        "files": files[:100],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect grounded repo or PR facts as JSON for agent-authored HTML briefs.")
    parser.add_argument("--repo", default=".", help="Repository path (default: .)")
    parser.add_argument("--mode", choices=["repo", "pr"], default="repo", help="Fact collection mode")
    parser.add_argument("--base", default="main", help="Base ref for --mode pr (default: main)")
    parser.add_argument("--max-modules", type=int, default=32, help="Max bounded modules to return")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repo not found: {repo}", file=sys.stderr)
        return 1

    facts = gather_repo_facts(repo, max(4, args.max_modules)) if args.mode == "repo" else gather_pr_facts(repo, args.base)
    print(json.dumps(facts, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
