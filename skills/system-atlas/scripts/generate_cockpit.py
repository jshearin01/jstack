#!/usr/bin/env python3
"""Generate a per-repo AI-Native Software Factory Cockpit HTML dashboard.

Zero external Python dependencies (Python 3.10+ stdlib only).
Designed to be run and updated by jstack on every PR so the team always has
one zero-server browser-openable (`file://`) live view of:
  1. Team AI-Native Factory Operating Score (L1-L5 Maturity + jstack Loop Map)
  2. Recent Updates & PR Feed (git history + PR summaries + TSV trails)
  3. Live Architecture & Lints (AST/import graph + linter configs + suppressions)
  4. Visual & Functional Reality (feature maps, holdout scenarios, statecharts, UI)
  5. Team Habits & 2 AM Ownership (Shift-Left, Tech Credit, Repo Evals, 2 AM audit)

Merges live repo scans with `.jstack/factory-metrics.json` (committed in the repo
and updated on PRs) plus interactive `localStorage` overrides with Export JSON
and Reset / Clear State.
"""

from __future__ import annotations

import argparse
import ast
import base64
import html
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
    ".git",
    "node_modules",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "env",
    "target",
    "vendor",
    ".terraform",
    ".tofu",
    "coverage",
    ".turbo",
    ".cache",
}

CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb", ".cs", ".swift", ".php", ".tf", ".sh", ".sql",
}

TEST_PATTERNS = (
    re.compile(r"(^|/)__tests__/"),
    re.compile(r"(^|/)tests?/"),
    re.compile(r"\.(test|spec)\.[a-z0-9]+$", re.I),
    re.compile(r"_test\.(go|py|rs)$", re.I),
    re.compile(r"(^|/)test_[^/]+\.py$", re.I),
)

SUPPRESSION_RE = re.compile(
    r"(eslint-disable|@ts-ignore|@ts-expect-error|@ts-nocheck|#\s*type:\s*ignore|#\s*noqa\b|#\[allow\(|//\s*nolint\b|pragma:\s*no\s*cover)",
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
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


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
    if top in {"src", "apps", "packages", "services", "libs", "skills", "infra", "docs", "cmd", "internal", "pkg", "scripts"} and len(parts) >= 3:
        return f"{parts[0]}/{parts[1]}"
    return top


def is_test_file(rel_str: str) -> bool:
    return any(p.search(rel_str) for p in TEST_PATTERNS)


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


def load_metrics_file(repo: Path, explicit_path: Path | None) -> tuple[dict[str, Any], str]:
    candidates = [explicit_path] if explicit_path else [repo / ".jstack" / "factory-metrics.json"]
    for p in candidates:
        if p and p.exists():
            try:
                parsed = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(parsed, dict):
                    rel = p.relative_to(repo).as_posix() if p.is_relative_to(repo) else str(p)
                    return parsed, rel
            except Exception:
                pass
    return {}, ""


def scan_repo(
    repo: Path,
    metrics_file: Path | None,
    screenshots_dir: Path | None,
    max_modules: int,
) -> dict[str, Any]:
    metrics_data, metrics_source = load_metrics_file(repo, metrics_file)

    modules: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "files": [],
            "code_files": 0,
            "test_files": 0,
            "doc_files": 0,
            "loc": 0,
            "suppressions": [],
            "languages": Counter(),
        }
    )
    raw_edges: dict[tuple[str, str], int] = Counter()
    all_suppressions: list[dict[str, Any]] = []
    lint_configs: list[str] = []
    functional_docs: list[dict[str, Any]] = []
    lineage_docs: list[dict[str, Any]] = []
    tsv_rows: list[dict[str, str]] = []
    formal_files: list[str] = []
    visual_assets: list[dict[str, Any]] = []
    agent_prose_files: list[dict[str, Any]] = []
    feature_list_items: list[dict[str, Any]] = []
    ci_workflows: list[str] = []
    cde_files: list[str] = []
    verify_harnesses: list[str] = []
    pr_review_surfaces: list[str] = []
    psp_files: list[str] = []
    spec_files: list[str] = []
    scenario_files: list[str] = []
    adr_files: list[str] = []
    prototype_files: list[str] = []
    total_files = 0
    total_code_files = 0
    total_test_files = 0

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
            if rel.parts and rel.parts[0] == ".git":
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
        total_files += 1
        mod = module_name_for(rel)
        m = modules[mod]
        m["files"].append(rel_str)

        # Tooling & Factory primitive detection
        if rel.name in LINT_CONFIG_NAMES or rel_str.startswith("scripts/validate"):
            lint_configs.append(rel_str)
        if rel_str.startswith(".github/workflows/") or rel_str in {".gitlab-ci.yml", "Makefile", "justfile"} or rel_str.startswith("scripts/validate"):
            ci_workflows.append(rel_str)
        if ext in {".tf", ".tofu"} or "infra/cde/" in rel_str or "cloud-dev-env" in rel_str:
            cde_files.append(rel_str)
        if ("verify-" in rel_str and rel.name == "SKILL.md") or rel_str.endswith("/verify/SKILL.md"):
            verify_harnesses.append(rel_str)
        if ext in {".tla", ".lean", ".coq"} or "statechart" in rel_str.lower():
            formal_files.append(rel_str)
        if rel_str.startswith("docs/psp/") or rel.name == "PSP.md":
            psp_files.append(rel_str)
        if "docs/specs/" in rel_str or rel.name == "feature_list.json":
            spec_files.append(rel_str)
        if rel_str.startswith("scenarios/") or "/scenarios/" in rel_str:
            scenario_files.append(rel_str)
        if "docs/adr/" in rel_str or "ADR-" in rel.name:
            adr_files.append(rel_str)
        if ext == ".html" and ("pr-" in rel.name.lower() and "review" in rel.name.lower()):
            pr_review_surfaces.append(rel_str)
        if ext == ".html" and ("prototype" in rel_str.lower() or "mockup" in rel_str.lower()):
            prototype_files.append(rel_str)

        if rel.name in {"AGENTS.md", "CLAUDE.md", ".cursorrules", "GEMINI.md"} or rel_str.endswith("/SKILL.md"):
            try:
                agent_prose_files.append({"path": rel_str, "bytes": fpath.stat().st_size})
            except OSError:
                pass

        # Functional docs
        if (
            "features/" in rel_str
            or rel_str.startswith("scenarios/")
            or "/scenarios/" in rel_str
            or "specs/" in rel_str
        ) and ext in {".md", ".json"}:
            preview = rel.stem
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
                preview = next((ln.lstrip("# ").strip() for ln in content.splitlines() if ln.strip().startswith("#")), rel.stem)[:120]
                if rel.name == "feature_list.json":
                    parsed = json.loads(content)
                    if isinstance(parsed, list):
                        for item in parsed[:50]:
                            if isinstance(item, dict):
                                feature_list_items.append(
                                    {
                                        "id": str(item.get("id", item.get("name", "item"))),
                                        "description": str(item.get("description", item.get("title", "")))[:160],
                                        "passes": bool(item.get("passes", False)),
                                        "source": rel_str,
                                    }
                                )
            except Exception:
                pass
            kind = "scenario" if "scenario" in rel_str else ("feature" if "feature" in rel_str else "spec")
            functional_docs.append({"path": rel_str, "title": preview, "kind": kind})

        # Lineage & TSV trails
        if (
            rel_str.startswith("docs/psp/")
            or rel.name == "PSP.md"
            or "docs/adr/" in rel_str
            or "decisions/" in rel_str
            or rel.name.endswith(".tsv")
        ):
            title = rel.stem
            try:
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
                if ext == ".md":
                    title = next((ln.lstrip("# ").strip() for ln in txt.splitlines() if ln.strip().startswith("#")), rel.stem)[:120]
                elif ext == ".tsv":
                    lines_tsv = [l for l in txt.splitlines() if l.strip()]
                    rows_n = max(0, len(lines_tsv) - 1)
                    title = f"{rel.name} ({rows_n} decision rows)"
                    if len(lines_tsv) > 1:
                        headers = lines_tsv[0].split("\t")
                        for row_line in lines_tsv[-10:]:
                            if row_line == lines_tsv[0]:
                                continue
                            cols = row_line.split("\t")
                            if len(cols) >= 4:
                                tsv_rows.append(
                                    {
                                        "file": rel_str,
                                        "ts": cols[0] if len(cols) > 0 else "",
                                        "phase": cols[1] if len(cols) > 1 else "",
                                        "decision": cols[2] if len(cols) > 2 else "",
                                        "result": cols[5] if len(cols) > 5 else (cols[-1] if cols else ""),
                                    }
                                )
            except Exception:
                pass
            kind = "PSP" if "psp" in rel_str.lower() else ("ADR" if "adr" in rel_str.lower() else ("TRAIL" if ext == ".tsv" else "PDR"))
            lineage_docs.append({"path": rel_str, "title": title, "kind": kind})

        # Visual assets
        if ext == ".html" and ("prototype" in rel_str.lower() or "mockup" in rel_str.lower()):
            visual_assets.append({"path": rel_str, "kind": "html", "name": rel.name, "data_uri": ""})
        elif ext in IMAGE_EXTS and len(visual_assets) < 24:
            data_uri = ""
            try:
                if fpath.stat().st_size <= 250_000:
                    mime = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")
                    data_uri = f"data:{mime};base64," + base64.b64encode(fpath.read_bytes()).decode("ascii")
            except OSError:
                pass
            visual_assets.append({"path": rel_str, "kind": "image", "name": rel.name, "data_uri": data_uri})

        is_code = ext in CODE_EXTS
        is_doc = ext in {".md", ".mdx"}
        if is_code:
            total_code_files += 1
            m["code_files"] += 1
            m["languages"][ext] += 1
            if is_test_file(rel_str):
                total_test_files += 1
                m["test_files"] += 1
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

        if is_code and not rel.name in {"generate_cockpit.py", "generate_pr_review.py"}:
            for idx, ln in enumerate(lines, start=1):
                match = SUPPRESSION_RE.search(ln)
                if match:
                    entry = {"file": rel_str, "line": idx, "token": match.group(1), "snippet": ln.strip()[:120]}
                    m["suppressions"].append(entry)
                    if len(all_suppressions) < 100:
                        all_suppressions.append(entry)

        # Edge extraction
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

        for t in targets:
            t_clean = t.lstrip("./")
            target_mod = None
            if t_clean in module_lookup:
                target_mod = module_lookup[t_clean]
            else:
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

    if screenshots_dir and screenshots_dir.exists():
        for p in sorted(screenshots_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS and len(visual_assets) < 30:
                data_uri = ""
                try:
                    if p.stat().st_size <= 350_000:
                        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
                        data_uri = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
                except OSError:
                    pass
                visual_assets.append({"path": str(p), "kind": "image", "name": p.name, "data_uri": data_uri})

    # Rank top modules
    sorted_mods = sorted(
        modules.items(),
        key=lambda kv: (kv[1]["code_files"] * 3 + len(kv[1]["files"]), kv[1]["loc"]),
        reverse=True,
    )
    top_mods = dict(sorted_mods[:max_modules])
    top_mod_names = set(top_mods.keys())

    incoming: dict[str, list[dict[str, Any]]] = defaultdict(list)
    outgoing: dict[str, list[dict[str, Any]]] = defaultdict(list)
    edges_list: list[dict[str, Any]] = []
    for (src, dst), weight in sorted(raw_edges.items(), key=lambda x: -x[1]):
        if src in top_mod_names and dst in top_mod_names:
            edges_list.append({"from": src, "to": dst, "weight": weight})
            outgoing[src].append({"target": dst, "weight": weight})
            incoming[dst].append({"source": src, "weight": weight})

    module_cards = [
        {
            "name": name,
            "file_count": len(info["files"]),
            "code_files": info["code_files"],
            "test_files": info["test_files"],
            "doc_files": info["doc_files"],
            "loc": info["loc"],
            "suppressions": len(info["suppressions"]),
            "sample_files": info["files"][:12],
            "incoming": incoming[name],
            "outgoing": outgoing[name],
        }
        for name, info in top_mods.items()
    ]

    git_branch = run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]) or "unknown"
    git_sha = run_git(repo, ["rev-parse", "--short", "HEAD"]) or "uncommitted"
    raw_log = run_git(repo, ["log", "-n", "15", "--pretty=format:%h\t%cs\t%an\t%s"])
    recent_commits = []
    for line in raw_log.splitlines():
        parts = line.split("\t", 3)
        if len(parts) == 4:
            recent_commits.append({"sha": parts[0], "date": parts[1], "author": parts[2], "subject": parts[3]})

    # Compute the 8-stage jstack AI-Native Software Factory Loop status for THIS repo
    has_psp = len(psp_files) > 0
    has_proto = len(prototype_files) > 0
    has_specs = len(spec_files) > 0 or len(scenario_files) > 0
    has_arch = len(adr_files) > 0 or len(lint_configs) > 0
    has_cde = len(cde_files) > 0
    has_verify = len(verify_harnesses) > 0 or len(ci_workflows) > 0 or total_test_files > 0
    has_metrics = bool(metrics_source)
    has_shift_left = len(metrics_data.get("shift_left_log", [])) > 0 or len(all_suppressions) == 0

    factory_stages = [
        {
            "step": "1. Strategy (PSP)",
            "skill": "product-strategy-philosophy",
            "status": "active" if has_psp else "missing",
            "evidence": f"{len(psp_files)} PSP file(s)" if has_psp else "No docs/psp/ or PSP.md",
            "action": "Use jstack-mode (playbooks/product-strategy.md) to create docs/psp/ with Anti-Goals & Even-Over trade-offs.",
        },
        {
            "step": "2. Triage & Prototypes",
            "skill": "jstack-mode · ux-design",
            "status": "active" if (has_proto or len(metrics_data.get("tech_credit", [])) > 0) else "partial",
            "evidence": f"{len(prototype_files)} prototype(s) · {len(metrics_data.get('tech_credit', []))} Tech Credit items",
            "action": "Use playbooks/prototype.md (>=3 distinct variants in one HTML) before coding uncertain UX forks.",
        },
        {
            "step": "3. Specs & Holdouts",
            "skill": "spec-prd",
            "status": "active" if (len(spec_files) > 0 and len(scenario_files) > 0) else ("partial" if has_specs else "missing"),
            "evidence": f"{len(spec_files)} spec file(s) · {len(scenario_files)} holdout scenario(s)",
            "action": "Use playbooks/spec-and-scenarios.md to create vertical-slice PRDs, feature_list.json, and holdout scenarios.",
        },
        {
            "step": "4. Architecture & Lints",
            "skill": "architect · security-auditor",
            "status": "active" if (has_arch and len(all_suppressions) == 0) else ("partial" if has_arch else "missing"),
            "evidence": f"{len(adr_files)} ADR(s) · {len(lint_configs)} lint/validator config(s) · {len(all_suppressions)} suppressions",
            "action": "Use playbooks/repo-hardening.md to eliminate lint/type suppressions and enforce module boundaries in CI.",
        },
        {
            "step": "5. Ephemeral CDE Sandbox",
            "skill": "cloud-dev-env",
            "status": "active" if has_cde else "missing",
            "evidence": f"{len(cde_files)} Terraform/CDE file(s)" if has_cde else "No infra/cde/ Terraform sandbox yet",
            "action": "Use cloud-dev-env to scaffold cloud-agnostic Terraform VM/container sandboxes with env-ctl and OIDC.",
        },
        {
            "step": "6. Deterministic Verification",
            "skill": "verify · formal-verification",
            "status": "active" if (len(verify_harnesses) > 0 and (len(ci_workflows) > 0 or total_test_files > 0)) else ("partial" if has_verify else "missing"),
            "evidence": f"{len(verify_harnesses)} verify-* harness · {len(ci_workflows)} CI/validator · {len(formal_files)} formal specs",
            "action": "Use verify (CREATE-HARNESS + REPO-EVAL) so agents have fast hermetic eyes and real repo evals.",
        },
        {
            "step": "7. Visual PR & Cockpit Loop",
            "skill": "system-atlas · communicate",
            "status": "active" if has_metrics else "partial",
            "evidence": f"Metrics: {metrics_source or 'not initialized'} · {len(pr_review_surfaces)} PR surface(s) · {len(tsv_rows)} trail rows",
            "action": "Commit .jstack/factory-metrics.json and refresh docs/factory-cockpit.html + .audit/pr-review.html on every PR.",
        },
        {
            "step": "8. Shift-Left Compounding",
            "skill": "compound",
            "status": "active" if (has_shift_left and len(all_suppressions) <= 5) else "partial",
            "evidence": f"{len(metrics_data.get('shift_left_log', []))} logged Shift-Left check(s) · {len(metrics_data.get('repo_evals', []))} repo evals",
            "action": "Say 'shift left' on every PR correction (compound SHIFT-LEFT) and log checks in .jstack/factory-metrics.json.",
        },
    ]

    score_points = sum(2 if s["status"] == "active" else (1 if s["status"] == "partial" else 0) for s in factory_stages)
    score_pct = round((score_points / (len(factory_stages) * 2)) * 100)
    if score_pct >= 85:
        maturity_label = "L5 · Autonomous AI-Native Factory"
    elif score_pct >= 70:
        maturity_label = "L4 · Verified Supervised Factory"
    elif score_pct >= 50:
        maturity_label = "L3 · Hardened Agent-Ready Repo"
    elif score_pct >= 30:
        maturity_label = "L2 · Guardrailed AI-Assisted"
    else:
        maturity_label = "L1 · Ad-Hoc AI Coding"

    root_agents_bytes = sum(f["bytes"] for f in agent_prose_files if "/" not in f["path"])
    layers_health = [
        {
            "layer": "1. Codebase Shape",
            "status": "strong" if len(top_mods) >= 2 else "info",
            "metric": f"{len(modules)} modules · {total_code_files} code files",
            "detail": "Live bounded modules extracted directly from directory layout & imports.",
        },
        {
            "layer": "2. Static Analysis & Lints",
            "status": "strong" if (len(all_suppressions) == 0 and len(lint_configs) > 0) else ("warn" if len(all_suppressions) <= 10 else "risk"),
            "metric": f"{len(lint_configs)} lint/check configs · {len(all_suppressions)} suppressions",
            "detail": "Zero suppressions prevents agents from copying escape hatches.",
        },
        {
            "layer": "3. Behavioral & Property Tests",
            "status": "strong" if (total_test_files > 0 or len(scenario_files) > 0) else "warn",
            "metric": f"{total_test_files} test files · {len(scenario_files)} holdout scenarios",
            "detail": "Prefer integration, E2E, holdout scenarios, and property tests over brittle mocks.",
        },
        {
            "layer": "4. Formal Methods & Statecharts",
            "status": "strong" if formal_files else "info",
            "metric": f"{len(formal_files)} formal/statechart specs",
            "detail": "Model critical state machines via `formal-verification` (TLA+/Lean/statecharts).",
        },
        {
            "layer": "5. Runtime & CDE Isolation",
            "status": "strong" if cde_files else "info",
            "metric": f"{len(cde_files)} IaC/CDE files",
            "detail": "Ephemeral Terraform/container sandboxes + Digital Twins isolate agent runs.",
        },
        {
            "layer": "6. Agent Feedback Loop & CI",
            "status": "strong" if (ci_workflows or verify_harnesses) else "warn",
            "metric": f"{len(ci_workflows)} CI/validators · {len(verify_harnesses)} verify-* harnesses",
            "detail": "Cold-start verified harnesses + fast CI give agents deterministic eyes.",
        },
        {
            "layer": "7. Agent Prose Budget (Last Resort)",
            "status": "strong" if root_agents_bytes <= 8000 else "warn",
            "metric": f"{root_agents_bytes:,}B root prose · {len(agent_prose_files)} skill/rule docs",
            "detail": "Keep root AGENTS.md concise (~80–120 lines); shift enforceable rules left.",
        },
    ]

    return {
        "repo_name": metrics_data.get("project_name") or repo.resolve().name,
        "team_name": metrics_data.get("team_name") or "Engineering & Product Team",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "git_branch": git_branch,
        "git_sha": git_sha,
        "metrics_source": metrics_source,
        "factory_score": {
            "pct": score_pct,
            "maturity": maturity_label,
            "active_stages": sum(1 for s in factory_stages if s["status"] == "active"),
            "total_stages": len(factory_stages),
        },
        "factory_stages": factory_stages,
        "totals": {
            "files": total_files,
            "code_files": total_code_files,
            "test_files": total_test_files,
            "modules": len(modules),
            "edges": len(edges_list),
            "lint_configs": len(lint_configs),
            "suppressions": len(all_suppressions),
            "functional_docs": len(functional_docs),
            "lineage_docs": len(lineage_docs),
            "visual_assets": len(visual_assets),
        },
        "modules": module_cards,
        "edges": edges_list[:80],
        "lint_configs": sorted(set(lint_configs)),
        "suppressions": all_suppressions,
        "functional_docs": functional_docs[:60],
        "feature_list": feature_list_items,
        "formal_files": formal_files[:30],
        "visual_assets": visual_assets,
        "lineage_docs": lineage_docs[:60],
        "tsv_rows": tsv_rows[-15:],
        "recent_commits": recent_commits,
        "layers_health": layers_health,
        "team_metrics": {
            "recent_prs": metrics_data.get("recent_prs", []),
            "shift_left_log": metrics_data.get("shift_left_log", []),
            "tech_credit": metrics_data.get("tech_credit", []),
            "repo_evals": metrics_data.get("repo_evals", []),
        },
    }


def build_mermaid_graph(modules: list[dict[str, Any]], edges: list[dict[str, Any]]) -> str:
    if not modules:
        return "flowchart LR\n  empty[No modules discovered]"
    id_map = {m["name"]: f"M{i}" for i, m in enumerate(modules)}
    lines = ["flowchart LR"]
    for m in modules[:20]:
        mid = id_map[m["name"]]
        label = f"{m['name']} ({m['file_count']}f)".replace('"', "'")
        lines.append(f'  {mid}["{label}"]')
    shown = {m["name"] for m in modules[:20]}
    edge_count = 0
    for e in edges:
        if e["from"] in shown and e["to"] in shown:
            lines.append(f"  {id_map[e['from']]} -->|{e['weight']}| {id_map[e['to']]}")
            edge_count += 1
            if edge_count >= 40:
                break
    return "\n".join(lines)


def render_html(data: dict[str, Any], title: str) -> str:
    mermaid_src = build_mermaid_graph(data["modules"], data["edges"])
    safe_title = html.escape(title)
    payload_json = json.dumps(data).replace("</", "<\\/")
    mermaid_json = json.dumps(mermaid_src).replace("</", "<\\/")
    storage_key = f"jstack-factory-cockpit:{re.sub(r'[^a-z0-9_-]+', '-', data['repo_name'].lower())}:v1"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>{safe_title}</title>
<style>
*, *::before, *::after {{ box-sizing: border-box; }}
:root {{
  --bg: #f8f8f6; --surface: #ffffff; --surface-2: #f1f1ed; --text: #181816; --muted: #5c5c57; --faint: #84847c;
  --border: #e0e0da; --border-strong: #c8c8c0; --accent: #1d5bbf; --accent-soft: #e8f0fc;
  --good: #1b6b3a; --good-soft: #e7f4ec; --warn: #945d00; --warn-soft: #fcf3db;
  --bad: #a62b17; --bad-soft: #fceae6; --code-bg: #f3f3ef;
  color-scheme: light;
}}
:root[data-theme="dark"] {{
  --bg: #111110; --surface: #1a1a18; --surface-2: #242421; --text: #ededeb; --muted: #a6a69e; --faint: #7d7d76;
  --border: #2e2e2a; --border-strong: #45453f; --accent: #7cb0ff; --accent-soft: #1a2942;
  --good: #7bd49a; --good-soft: #162e1f; --warn: #f0c05a; --warn-soft: #332a14;
  --bad: #f28b78; --bad-soft: #3b1c17; --code-bg: #1f1f1c;
  color-scheme: dark;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --bg: #111110; --surface: #1a1a18; --surface-2: #242421; --text: #ededeb; --muted: #a6a69e; --faint: #7d7d76;
    --border: #2e2e2a; --border-strong: #45453f; --accent: #7cb0ff; --accent-soft: #1a2942;
    --good: #7bd49a; --good-soft: #162e1f; --warn: #f0c05a; --warn-soft: #332a14;
    --bad: #f28b78; --bad-soft: #3b1c17; --code-bg: #1f1f1c;
    color-scheme: dark;
  }}
}}
body {{ margin: 0; background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 15px; line-height: 1.56; }}
.wrap {{ max-width: 1200px; margin: 0 auto; padding: 24px 20px 84px; }}
.top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }}
.top h1 {{ margin: 0 0 6px; font-size: 28px; letter-spacing: -0.015em; line-height: 1.2; }}
.meta {{ color: var(--muted); font-size: 14px; display: flex; gap: 12px; flex-wrap: wrap; }}
.actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
button {{ min-height: 36px; padding: 6px 12px; border-radius: 9px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; font-size: 14px; cursor: pointer; }}
button:hover {{ border-color: var(--accent); }}
.btn-primary {{ background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }}
.btn-danger {{ color: var(--bad); border-color: var(--bad); }}
.nav {{ position: sticky; top: 0; z-index: 20; background: var(--bg); border-bottom: 1px solid var(--border); padding: 10px 0; margin: 16px 0 20px; display: flex; gap: 6px; flex-wrap: wrap; }}
.tab {{ border-radius: 999px; border: 1px solid var(--border); padding: 7px 14px; background: var(--surface); }}
.tab[aria-selected="true"] {{ background: var(--text); color: var(--bg); border-color: var(--text); font-weight: 600; }}
.panel[hidden] {{ display: none; }}
.hero-banner {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 18px; margin-bottom: 16px; align-items: center; }}
@media (max-width: 820px) {{ .hero-banner {{ grid-template-columns: 1fr; }} }}
.score-big {{ font-size: 40px; font-weight: 800; line-height: 1; font-variant-numeric: tabular-nums; }}
.bar {{ height: 10px; background: var(--surface-2); border-radius: 999px; overflow: hidden; margin-top: 8px; border: 1px solid var(--border); }}
.bar > span {{ display: block; height: 100%; background: var(--accent); border-radius: 999px; }}
.metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 10px; margin-bottom: 18px; }}
.metric {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 13px; }}
.metric-v {{ font-size: 24px; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1.15; }}
.metric-l {{ font-size: 13px; color: var(--muted); font-weight: 600; margin-top: 4px; }}
.card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
.card h2 {{ margin: 0 0 8px; font-size: 19px; }}
.card h3 {{ margin: 0 0 8px; font-size: 16px; }}
.muted {{ color: var(--muted); }}
.split {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; align-items: start; }}
.grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }}
.stage-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }}
@media (max-width: 820px) {{ .split, .grid-2 {{ grid-template-columns: 1fr; }} }}
.stage {{ border: 1px solid var(--border); border-radius: 12px; padding: 13px; background: var(--surface-2); display: flex; flex-direction: column; gap: 6px; }}
.stage.active {{ border-left: 4px solid var(--good); }}
.stage.partial {{ border-left: 4px solid var(--warn); }}
.stage.missing {{ border-left: 4px solid var(--bad); }}
.pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; background: var(--surface); border: 1px solid var(--border); color: var(--muted); }}
.pill.strong, .pill.active, .pill.good, .pill.merged {{ background: var(--good-soft); color: var(--good); border-color: transparent; }}
.pill.warn, .pill.partial {{ background: var(--warn-soft); color: var(--warn); border-color: transparent; }}
.pill.risk, .pill.missing, .pill.bad {{ background: var(--bad-soft); color: var(--bad); border-color: transparent; }}
.pill.info {{ background: var(--accent-soft); color: var(--accent); border-color: transparent; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
th {{ font-size: 12.5px; color: var(--muted); background: var(--surface-2); }}
code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; background: var(--code-bg); padding: 1px 5px; border-radius: 5px; }}
pre {{ margin: 0; background: var(--code-bg); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow-x: auto; font-size: 13px; }}
.mermaid-box {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 14px; overflow-x: auto; }}
input[type="search"], input[type="text"], input[type="number"], select {{ width: 100%; min-height: 38px; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; font-size: 14px; }}
.form-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 8px; margin-bottom: 10px; }}
.mod-list {{ display: flex; flex-direction: column; gap: 8px; max-height: 460px; overflow-y: auto; }}
.mod-item {{ text-align: left; width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--border); background: var(--surface); display: flex; justify-content: space-between; gap: 8px; align-items: center; }}
.mod-item[aria-current="true"] {{ border-color: var(--accent); background: var(--accent-soft); }}
.gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; }}
.shot {{ border: 1px solid var(--border); border-radius: 10px; overflow: hidden; background: var(--surface-2); }}
.shot img {{ width: 100%; height: 160px; object-fit: cover; display: block; }}
.shot-body {{ padding: 9px 11px; font-size: 13px; }}
.check-item {{ display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; margin-bottom: 8px; cursor: pointer; background: var(--surface-2); }}
.check-item input {{ width: 18px; height: 18px; margin-top: 2px; accent-color: var(--accent); }}
.foot {{ margin-top: 36px; border-top: 1px solid var(--border); padding-top: 12px; font-size: 13px; color: var(--faint); }}
</style>
</head>
<body>
<main class="wrap">
  <header class="top">
    <div>
      <h1>{safe_title}</h1>
      <div class="meta">
        <span>Repo: <code>{html.escape(data['repo_name'])}</code></span>
        <span>Team: <strong>{html.escape(data['team_name'])}</strong></span>
        <span>Branch: <code>{html.escape(data['git_branch'])}</code> @ <code>{html.escape(data['git_sha'])}</code></span>
        <span>Updated: {html.escape(data['generated_at'])}</span>
      </div>
    </div>
    <div class="actions">
      <button type="button" class="btn-primary" id="export-metrics">Export factory-metrics.json</button>
      <button type="button" id="theme-toggle">Toggle theme</button>
      <button type="button" class="btn-danger" id="reset-btn">Reset / Clear State</button>
    </div>
  </header>

  <nav class="nav" role="tablist" aria-label="Per-Repo Factory Cockpit sections">
    <button type="button" class="tab" role="tab" data-tab="overview" aria-selected="true">1. Factory Score &amp; jstack Loop</button>
    <button type="button" class="tab" role="tab" data-tab="updates" aria-selected="false">2. Recent Updates &amp; PRs</button>
    <button type="button" class="tab" role="tab" data-tab="arch" aria-selected="false">3. Architecture &amp; Lints</button>
    <button type="button" class="tab" role="tab" data-tab="reality" aria-selected="false">4. Visual &amp; Functional Reality</button>
    <button type="button" class="tab" role="tab" data-tab="habits" aria-selected="false">5. Team Habits &amp; 2 AM Ownership</button>
  </nav>

  <section class="hero-banner" id="hero-banner"></section>
  <section class="metrics" id="summary-metrics"></section>

  <!-- TAB 1: FACTORY SCORE & JSTACK LOOP -->
  <section class="panel" data-panel="overview">
    <div class="card">
      <h2>How This Repo Ties Together with jstack &amp; the AI-Native Software Factory</h2>
      <p class="muted">Live status across all 8 stages of the <code>jstack</code> loop. Click <strong>Copy Next Prompt</strong> on any partial or missing stage to close the gap in your coding agent.</p>
      <div class="stage-grid" id="stages-grid"></div>
    </div>
    <div class="card">
      <h2>7-Layer Deterministic Verification Stack (Live Repo Health)</h2>
      <div id="health-table-box"></div>
    </div>
  </section>

  <!-- TAB 2: RECENT UPDATES & PRS -->
  <section class="panel" data-panel="updates" hidden>
    <div class="card">
      <h2>Recent PR Highlights &amp; Review Surfaces</h2>
      <p class="muted">Populated from <code>.jstack/factory-metrics.json</code> (updated by <code>jstack</code> on each PR) and recent git commits.</p>
      <div id="recent-prs-box"></div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3>Recent Git Commits</h3>
        <div id="commits-box"></div>
      </div>
      <div class="card">
        <h3>Decision Lineage &amp; Audit Trails (PSP · ADR · TSV)</h3>
        <div id="lineage-box"></div>
      </div>
    </div>
  </section>

  <!-- TAB 3: ARCHITECTURE & LINTS -->
  <section class="panel" data-panel="arch" hidden>
    <div class="card">
      <h2>Live Module Dependency Graph</h2>
      <p class="muted">Extracted directly from real imports and relative links across this repository (zero hand-drawn fiction).</p>
      <div class="mermaid-box" id="mermaid-container"><pre id="mermaid-fallback"></pre></div>
    </div>
    <div class="split">
      <div class="card">
        <h3>Bounded Modules (<span id="mod-count">0</span>)</h3>
        <input type="search" id="mod-search" placeholder="Filter modules or files..." style="margin-bottom:10px">
        <div class="mod-list" id="mod-list"></div>
      </div>
      <div class="card" id="mod-detail"></div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3>Active Linter, Typecheck &amp; Validator Configs</h3>
        <div id="lint-configs-box"></div>
      </div>
      <div class="card">
        <h3>Surviving Lint &amp; Type Suppressions (<span id="supp-count">0</span>)</h3>
        <p class="muted">Every suppression gives future agents permission to copy shortcuts. Shift left with AST codemods + CI bans.</p>
        <div id="suppressions-box"></div>
      </div>
    </div>
  </section>

  <!-- TAB 4: VISUAL & FUNCTIONAL REALITY -->
  <section class="panel" data-panel="reality" hidden>
    <div class="card">
      <h2>Vertical-Slice Progress (<code>feature_list.json</code>)</h2>
      <div id="feature-list-box"></div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3>User-POV Feature Maps, Specs &amp; Holdout Scenarios</h3>
        <div id="functional-docs-box"></div>
      </div>
      <div class="card">
        <h3>Formal Models &amp; Statecharts</h3>
        <div id="formal-docs-box"></div>
      </div>
    </div>
    <div class="card">
      <h2>Visual Gallery (UI Captures &amp; Single-HTML Prototypes)</h2>
      <div class="gallery" id="visual-gallery"></div>
    </div>
  </section>

  <!-- TAB 5: TEAM HABITS & 2 AM OWNERSHIP -->
  <section class="panel" data-panel="habits" hidden>
    <div class="grid-2">
      <div class="card">
        <h2>2 AM Incident Rule — Cognitive-Ownership Checklist</h2>
        <p class="muted">Tick a module only when you can explain its data flow, invariants, failure modes, and rollback lever in 60s. Persisted in <code>localStorage</code>.</p>
        <p><strong id="ownership-score">0 / 0 modules verified</strong></p>
        <div id="ownership-list"></div>
      </div>
      <div class="card">
        <h2>Shift-Left Log (Corrections → Permanent Checks)</h2>
        <div class="form-row">
          <input type="text" id="sl-mistake" placeholder="Mistake caught in review...">
          <select id="sl-tier">
            <option value="Tier 1: Architecture">Tier 1: Architecture</option>
            <option value="Tier 2: Type / Custom Lint" selected>Tier 2: Type / Custom Lint</option>
            <option value="Tier 3: Property / E2E Test">Tier 3: Property / E2E Test</option>
          </select>
        </div>
        <div class="form-row">
          <input type="text" id="sl-enforcer" placeholder="Mechanical check added...">
          <button type="button" class="btn-primary" id="sl-add">+1 Shift Left</button>
        </div>
        <div id="sl-list"></div>
      </div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h2>Tech Credit Ledger (Intentional Deferrals)</h2>
        <div class="form-row">
          <input type="text" id="tc-item" placeholder="Deferred edge capability...">
          <input type="text" id="tc-trigger" placeholder="Revisit trigger (e.g. next frontier drop)">
          <button type="button" class="btn-primary" id="tc-add">Add Tech Credit</button>
        </div>
        <div id="tc-list"></div>
      </div>
      <div class="card">
        <h2>Repo Eval Leaderboard (<code>verify</code> <code>REPO-EVAL</code>)</h2>
        <div class="form-row">
          <input type="text" id="ev-model" placeholder="Model + Harness">
          <input type="number" id="ev-pass" placeholder="Pass %" min="0" max="100">
          <input type="text" id="ev-cost" placeholder="Cost / Latency">
          <button type="button" class="btn-primary" id="ev-add">Log Eval</button>
        </div>
        <div id="ev-list"></div>
      </div>
    </div>
  </section>

  <footer class="foot">Generated by <code>jstack</code> (<code>system-atlas/scripts/generate_cockpit.py</code>) · Zero-server single HTML · Local edits persist in <code>localStorage</code> and export cleanly back to <code>.jstack/factory-metrics.json</code>.</footer>
</main>

<script>
const DATA = {payload_json};
const MERMAID_SRC = {mermaid_json};
const STORAGE_KEY = {json.dumps(storage_key)};

const DEFAULT_STATE = () => ({{
  theme: null,
  tab: "overview",
  owned: {{}},
  shiftLeftLog: JSON.parse(JSON.stringify(DATA.team_metrics.shift_left_log || [])),
  techCredit: JSON.parse(JSON.stringify(DATA.team_metrics.tech_credit || [])),
  repoEvals: JSON.parse(JSON.stringify(DATA.team_metrics.repo_evals || []))
}});

const store = {{
  load() {{
    try {{
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return DEFAULT_STATE();
      return Object.assign(DEFAULT_STATE(), JSON.parse(raw));
    }} catch (_) {{ return DEFAULT_STATE(); }}
  }},
  save(v) {{ try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(v)); }} catch (_) {{}} }},
  clear() {{ try {{ localStorage.removeItem(STORAGE_KEY); }} catch (_) {{}} }}
}};

let state = store.load();

function esc(s) {{
  return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

function copyText(text, btn, label) {{
  const done = () => {{ btn.textContent = "Copied!"; setTimeout(() => {{ btn.textContent = label; }}, 1400); }};
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done);
  else {{ prompt("Copy:", text); done(); }}
}}

const root = document.documentElement;
function applyTheme(t) {{
  if (t === "dark" || t === "light") root.setAttribute("data-theme", t);
  else root.removeAttribute("data-theme");
}}
applyTheme(state.theme);
document.getElementById("theme-toggle").addEventListener("click", () => {{
  const cur = root.getAttribute("data-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  state.theme = cur === "dark" ? "light" : "dark";
  applyTheme(state.theme);
  store.save(state);
}});

const tabs = [...document.querySelectorAll(".tab")];
const panels = [...document.querySelectorAll(".panel")];
function showTab(id) {{
  tabs.forEach(t => t.setAttribute("aria-selected", t.dataset.tab === id ? "true" : "false"));
  panels.forEach(p => p.hidden = p.dataset.panel !== id);
  state.tab = id;
  store.save(state);
}}
tabs.forEach(t => t.addEventListener("click", () => showTab(t.dataset.tab)));
showTab(state.tab);

function renderHeaderMetrics() {{
  const fs = DATA.factory_score;
  const mods = DATA.modules.slice(0, 20);
  const ownedDone = mods.filter(m => state.owned[m.name]).length;
  document.getElementById("hero-banner").innerHTML = `
    <div>
      <span class="pill info">AI-Native Software Factory Operating Status</span>
      <div style="margin-top:8px;font-size:22px;font-weight:700">${{esc(fs.maturity)}}</div>
      <p class="muted" style="margin:6px 0 0">${{fs.active_stages}} of ${{fs.total_stages}} jstack factory stages active in this repo · Updated automatically on each PR via <code>system-atlas</code>.</p>
    </div>
    <div>
      <div style="display:flex;justify-content:space-between;align-items:baseline">
        <span class="score-big">${{fs.pct}}%</span>
        <span class="muted">Factory Readiness Score</span>
      </div>
      <div class="bar"><span style="width:${{fs.pct}}%"></span></div>
      <div class="muted" style="font-size:13px;margin-top:8px">2 AM Cognitive Ownership: <strong>${{ownedDone}} / ${{mods.length}}</strong> modules · Suppressions: <strong>${{DATA.totals.suppressions}}</strong></div>
    </div>
  `;

  const T = DATA.totals;
  document.getElementById("summary-metrics").innerHTML = [
    [T.modules, "Bounded Modules"],
    [T.edges, "Live Import Edges"],
    [T.lint_configs, "Lint & CI Configs"],
    [T.suppressions, "Lint/Type Suppressions"],
    [state.shiftLeftLog.length, "Shift-Left Checks"],
    [state.repoEvals.length, "Repo Eval Runs"]
  ].map(([v, l]) => `<div class="metric"><div class="metric-v">${{esc(v)}}</div><div class="metric-l">${{esc(l)}}</div></div>`).join("");
}}

// Tab 1: Factory Stages + 7-Layer Health
const stagesBox = document.getElementById("stages-grid");
stagesBox.innerHTML = DATA.factory_stages.map((s, idx) => `
  <article class="stage ${{esc(s.status)}}">
    <div style="display:flex;justify-content:space-between;gap:8px;align-items:center">
      <strong>${{esc(s.step)}}</strong>
      <span class="pill ${{esc(s.status)}}">${{esc(s.status.toUpperCase())}}</span>
    </div>
    <div class="muted" style="font-size:13px">Skill: <code>${{esc(s.skill)}}</code></div>
    <div style="font-size:13.5px">${{esc(s.evidence)}}</div>
    <div class="muted" style="font-size:12.5px">${{esc(s.action)}}</div>
    <div><button type="button" data-stage-copy="${{idx}}" style="font-size:12.5px;min-height:30px;padding:3px 9px">Copy Next Prompt</button></div>
  </article>
`).join("");
stagesBox.querySelectorAll("[data-stage-copy]").forEach(btn => btn.addEventListener("click", () => {{
  const s = DATA.factory_stages[Number(btn.dataset.stageCopy)];
  copyText(s.action, btn, "Copy Next Prompt");
}}));

document.getElementById("health-table-box").innerHTML = `<table><thead><tr><th>Layer</th><th>Status</th><th>Measured</th><th>Guidance</th></tr></thead><tbody>` +
  DATA.layers_health.map(l => `<tr><td><strong>${{esc(l.layer)}}</strong></td><td><span class="pill ${{esc(l.status)}}">${{esc(l.status.toUpperCase())}}</span></td><td><code>${{esc(l.metric)}}</code></td><td class="muted">${{esc(l.detail)}}</td></tr>`).join("") +
  `</tbody></table>`;

// Tab 2: Recent Updates
const prs = DATA.team_metrics.recent_prs || [];
document.getElementById("recent-prs-box").innerHTML = prs.length
  ? `<table><thead><tr><th>PR</th><th>Date</th><th>Update &amp; Summary</th><th>Holdouts</th><th>Status</th></tr></thead><tbody>` +
    prs.map(p => `<tr><td><code>${{esc(p.id)}}</code></td><td>${{esc(p.date || "")}}</td><td><strong>${{esc(p.title)}}</strong><br><span class="muted">${{esc(p.summary || "")}}</span>${{p.review_surface ? `<br><span class="muted">Surface: <code>${{esc(p.review_surface)}}</code></span>` : ""}}</td><td><code>${{esc(p.holdout_pass_rate || "n/a")}}</code></td><td><span class="pill ${{esc(p.status || "info")}}">${{esc((p.status || "open").toUpperCase())}}</span></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No PR highlights logged yet in <code>.jstack/factory-metrics.json</code>. <code>playbooks/opening-a-pr.md</code> updates this list on every PR.</p>`;

document.getElementById("commits-box").innerHTML = DATA.recent_commits.length
  ? `<table><thead><tr><th>SHA</th><th>Date</th><th>Summary</th></tr></thead><tbody>` +
    DATA.recent_commits.map(c => `<tr><td><code>${{esc(c.sha)}}</code></td><td>${{esc(c.date)}}</td><td>${{esc(c.subject)}}</td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No git history found.</p>`;

document.getElementById("lineage-box").innerHTML = (DATA.lineage_docs.length || DATA.tsv_rows.length)
  ? (DATA.lineage_docs.length ? `<table><thead><tr><th>Type</th><th>Document</th><th>Path</th></tr></thead><tbody>` + DATA.lineage_docs.slice(0, 15).map(d => `<tr><td><span class="pill info">${{esc(d.kind)}}</span></td><td>${{esc(d.title)}}</td><td><code>${{esc(d.path)}}</code></td></tr>`).join("") + `</tbody></table>` : "") +
    (DATA.tsv_rows.length ? `<h4 style="margin:12px 0 6px">Latest TSV Decision Trail Rows</h4><table><thead><tr><th>Phase</th><th>Decision</th><th>Result</th></tr></thead><tbody>` + DATA.tsv_rows.map(r => `<tr><td><code>${{esc(r.phase)}}</code></td><td>${{esc(r.decision)}}</td><td><code>${{esc(r.result)}}</code></td></tr>`).join("") + `</tbody></table>` : "")
  : `<p class="muted">No PSP, ADR, PDR, or TSV decision trails yet.</p>`;

// Tab 3: Architecture & Lints
document.getElementById("mermaid-fallback").textContent = MERMAID_SRC;
let selectedMod = DATA.modules[0] ? DATA.modules[0].name : null;
function renderModDetail(name) {{
  const m = DATA.modules.find(x => x.name === name);
  const box = document.getElementById("mod-detail");
  if (!m) {{ box.innerHTML = "<p class='muted'>No module selected.</p>"; return; }}
  box.innerHTML = `
    <h3><code>${{esc(m.name)}}</code></h3>
    <p class="muted">${{m.file_count}} files · ${{m.code_files}} code · ${{m.test_files}} tests · ${{m.loc.toLocaleString()}} LOC · ${{m.suppressions}} suppressions</p>
    <h4>Depends on (${{m.outgoing.length}})</h4>
    <p>${{m.outgoing.length ? m.outgoing.map(e => `<span class="pill">${{esc(e.target)}} (${{e.weight}})</span>`).join(" ") : "<span class='muted'>None detected</span>"}}</p>
    <h4>Used by (${{m.incoming.length}})</h4>
    <p>${{m.incoming.length ? m.incoming.map(e => `<span class="pill">${{esc(e.source)}} (${{e.weight}})</span>`).join(" ") : "<span class='muted'>None detected</span>"}}</p>
    <h4>Sample files</h4>
    <ul>${{m.sample_files.map(f => `<li><code>${{esc(f)}}</code></li>`).join("")}}</ul>
  `;
}}
function renderModList() {{
  const q = (document.getElementById("mod-search").value || "").toLowerCase();
  const filtered = DATA.modules.filter(m => !q || m.name.toLowerCase().includes(q) || m.sample_files.some(f => f.toLowerCase().includes(q)));
  document.getElementById("mod-count").textContent = filtered.length;
  const list = document.getElementById("mod-list");
  list.innerHTML = filtered.map(m => `
    <button type="button" class="mod-item" data-mod="${{esc(m.name)}}" aria-current="${{m.name === selectedMod ? "true" : "false"}}">
      <span><strong><code>${{esc(m.name)}}</code></strong><br><span class="muted">${{m.file_count}} files · ${{m.loc.toLocaleString()}} LOC</span></span>
      <span>${{m.suppressions ? `<span class="pill warn">${{m.suppressions}} supp</span>` : `<span class="pill strong">clean</span>`}}</span>
    </button>
  `).join("") || "<p class='muted'>No matching modules.</p>";
  list.querySelectorAll(".mod-item").forEach(btn => btn.addEventListener("click", () => {{
    selectedMod = btn.dataset.mod;
    renderModList();
    renderModDetail(selectedMod);
  }}));
}}
document.getElementById("mod-search").addEventListener("input", renderModList);
renderModList();
if (selectedMod) renderModDetail(selectedMod);

document.getElementById("lint-configs-box").innerHTML = DATA.lint_configs.length
  ? `<ul>` + DATA.lint_configs.map(c => `<li><code>${{esc(c)}}</code></li>`).join("") + `</ul>`
  : `<p class="muted">No standard linter/typecheck config detected yet. Run <code>playbooks/repo-hardening.md</code>.</p>`;

document.getElementById("supp-count").textContent = DATA.suppressions.length;
document.getElementById("suppressions-box").innerHTML = DATA.suppressions.length
  ? `<table><thead><tr><th>Location</th><th>Token</th><th>Code</th></tr></thead><tbody>` +
    DATA.suppressions.slice(0, 30).map(s => `<tr><td><code>${{esc(s.file)}}:${{s.line}}</code></td><td><span class="pill warn">${{esc(s.token)}}</span></td><td><code>${{esc(s.snippet)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">Zero lint/type suppressions detected across scanned code files.</p>`;

// Tab 4: Visual & Functional Reality
document.getElementById("feature-list-box").innerHTML = DATA.feature_list.length
  ? `<table><thead><tr><th>ID</th><th>Description</th><th>Status</th><th>Source</th></tr></thead><tbody>` +
    DATA.feature_list.map(i => `<tr><td><code>${{esc(i.id)}}</code></td><td>${{esc(i.description)}}</td><td><span class="pill ${{i.passes ? "strong" : "warn"}}">${{i.passes ? "PASS" : "PENDING"}}</span></td><td><code>${{esc(i.source)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No <code>feature_list.json</code> discovered yet. Create one via <code>spec-prd</code>.</p>`;

document.getElementById("functional-docs-box").innerHTML = DATA.functional_docs.length
  ? `<table><thead><tr><th>Type</th><th>Title</th><th>Path</th></tr></thead><tbody>` +
    DATA.functional_docs.map(d => `<tr><td><span class="pill info">${{esc(d.kind)}}</span></td><td>${{esc(d.title)}}</td><td><code>${{esc(d.path)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No <code>verify-*/features/</code>, <code>scenarios/</code>, or <code>docs/specs/</code> files yet.</p>`;

document.getElementById("formal-docs-box").innerHTML = DATA.formal_files.length
  ? `<ul>` + DATA.formal_files.map(f => `<li><code>${{esc(f)}}</code></li>`).join("") + `</ul>`
  : `<p class="muted">No TLA+, Lean, or statechart models discovered yet.</p>`;

document.getElementById("visual-gallery").innerHTML = DATA.visual_assets.length
  ? DATA.visual_assets.map(v => v.kind === "image"
      ? `<div class="shot">${{v.data_uri ? `<img src="${{v.data_uri}}" alt="${{esc(v.name)}}">` : `<div style="padding:28px;text-align:center" class="muted">Large image</div>`}}<div class="shot-body"><strong>${{esc(v.name)}}</strong><br><code>${{esc(v.path)}}</code></div></div>`
      : `<div class="shot"><div style="padding:26px;text-align:center"><strong>Interactive HTML Prototype</strong></div><div class="shot-body"><strong>${{esc(v.name)}}</strong><br><code>${{esc(v.path)}}</code></div></div>`
    ).join("")
  : `<p class="muted">No UI captures or HTML prototypes found yet. Pass <code>--screenshots-dir</code> or run <code>playbooks/prototype.md</code>.</p>`;

// Tab 5: Team Habits & 2 AM Ownership
function renderHabits() {{
  const mods = DATA.modules.slice(0, 20);
  const done = mods.filter(m => state.owned[m.name]).length;
  document.getElementById("ownership-score").textContent = `${{done}} / ${{mods.length}} modules verified for 2 AM readiness`;
  const oList = document.getElementById("ownership-list");
  oList.innerHTML = mods.map(m => `
    <label class="check-item">
      <input type="checkbox" data-own="${{esc(m.name)}}" ${{state.owned[m.name] ? "checked" : ""}}>
      <span><strong><code>${{esc(m.name)}}</code></strong> — I can explain its data flow, boundaries, failure modes, and rollback path in 60s.</span>
    </label>
  `).join("");
  oList.querySelectorAll("input[data-own]").forEach(cb => cb.addEventListener("change", () => {{
    state.owned[cb.dataset.own] = cb.checked;
    store.save(state);
    renderHabits();
    renderHeaderMetrics();
  }}));

  document.getElementById("sl-list").innerHTML = state.shiftLeftLog.length
    ? `<table><thead><tr><th>Tier</th><th>Mistake → Enforcer</th><th></th></tr></thead><tbody>` +
      state.shiftLeftLog.map(s => `<tr><td><span class="pill strong">${{esc(s.tier)}}</span></td><td><strong>${{esc(s.mistake)}}</strong><br><span class="muted">${{esc(s.enforcer)}} (${{esc(s.date || "")}})</span></td><td><button type="button" data-del-sl="${{esc(s.id)}}">✕</button></td></tr>`).join("") + `</tbody></table>`
    : `<p class="muted">No Shift-Left entries yet.</p>`;
  document.querySelectorAll("[data-del-sl]").forEach(b => b.addEventListener("click", () => {{
    state.shiftLeftLog = state.shiftLeftLog.filter(x => x.id !== b.dataset.delSl);
    store.save(state); renderHabits(); renderHeaderMetrics();
  }}));

  document.getElementById("tc-list").innerHTML = state.techCredit.length
    ? `<table><thead><tr><th>Status</th><th>Deferred Capability</th><th></th></tr></thead><tbody>` +
      state.techCredit.map(t => `<tr><td><button type="button" class="pill ${{t.status === "Shipped" ? "strong" : "warn"}}" data-toggle-tc="${{esc(t.id)}}">${{esc(t.status)}}</button></td><td><strong>${{esc(t.item)}}</strong><br><span class="muted">Revisit: ${{esc(t.trigger || "")}}</span></td><td><button type="button" data-del-tc="${{esc(t.id)}}">✕</button></td></tr>`).join("") + `</tbody></table>`
    : `<p class="muted">No Tech Credit deferrals logged.</p>`;
  document.querySelectorAll("[data-toggle-tc]").forEach(b => b.addEventListener("click", () => {{
    const order = ["Deferred", "Revisited", "Shipped"];
    const item = state.techCredit.find(x => x.id === b.dataset.toggleTc);
    if (item) item.status = order[(order.indexOf(item.status) + 1) % order.length];
    store.save(state); renderHabits();
  }}));
  document.querySelectorAll("[data-del-tc]").forEach(b => b.addEventListener("click", () => {{
    state.techCredit = state.techCredit.filter(x => x.id !== b.dataset.delTc);
    store.save(state); renderHabits();
  }}));

  const sortedEvals = [...state.repoEvals].sort((a, b) => Number(b.pass_rate) - Number(a.pass_rate));
  document.getElementById("ev-list").innerHTML = sortedEvals.length
    ? `<table><thead><tr><th>Model &amp; Harness</th><th>Pass %</th><th>Cost / Latency</th><th></th></tr></thead><tbody>` +
      sortedEvals.map(e => `<tr><td><code>${{esc(e.model)}}</code></td><td><span class="pill ${{Number(e.pass_rate) >= 85 ? "strong" : "warn"}}">${{esc(e.pass_rate)}}%</span></td><td>${{esc(e.cost_latency || "n/a")}}</td><td><button type="button" data-del-ev="${{esc(e.id)}}">✕</button></td></tr>`).join("") + `</tbody></table>`
    : `<p class="muted">No repo eval runs logged yet.</p>`;
  document.querySelectorAll("[data-del-ev]").forEach(b => b.addEventListener("click", () => {{
    state.repoEvals = state.repoEvals.filter(x => x.id !== b.dataset.delEv);
    store.save(state); renderHabits(); renderHeaderMetrics();
  }}));
}}

document.getElementById("sl-add").addEventListener("click", () => {{
  const mistake = document.getElementById("sl-mistake").value.trim();
  const enforcer = document.getElementById("sl-enforcer").value.trim();
  const tier = document.getElementById("sl-tier").value;
  if (!mistake) return;
  state.shiftLeftLog.unshift({{ id: "sl-" + Date.now(), date: new Date().toISOString().slice(0, 10), mistake, tier, enforcer: enforcer || "Mechanical check" }});
  document.getElementById("sl-mistake").value = "";
  document.getElementById("sl-enforcer").value = "";
  store.save(state); renderHabits(); renderHeaderMetrics();
}});

document.getElementById("tc-add").addEventListener("click", () => {{
  const item = document.getElementById("tc-item").value.trim();
  const trigger = document.getElementById("tc-trigger").value.trim();
  if (!item) return;
  state.techCredit.unshift({{ id: "tc-" + Date.now(), item, trigger: trigger || "Next frontier drop", status: "Deferred" }});
  document.getElementById("tc-item").value = "";
  document.getElementById("tc-trigger").value = "";
  store.save(state); renderHabits();
}});

document.getElementById("ev-add").addEventListener("click", () => {{
  const model = document.getElementById("ev-model").value.trim();
  const pass_rate = Number(document.getElementById("ev-pass").value);
  const cost_latency = document.getElementById("ev-cost").value.trim();
  if (!model || Number.isNaN(pass_rate)) return;
  state.repoEvals.unshift({{ id: "ev-" + Date.now(), date: new Date().toISOString().slice(0, 10), model, pass_rate: Math.max(0, Math.min(100, pass_rate)), cost_latency: cost_latency || "n/a" }});
  document.getElementById("ev-model").value = "";
  document.getElementById("ev-pass").value = "";
  document.getElementById("ev-cost").value = "";
  store.save(state); renderHabits(); renderHeaderMetrics();
}});

document.getElementById("export-metrics").addEventListener("click", () => {{
  const out = {{
    schema_version: 1,
    project_name: DATA.repo_name,
    team_name: DATA.team_name,
    updated_at: new Date().toISOString(),
    recent_prs: DATA.team_metrics.recent_prs || [],
    shift_left_log: state.shiftLeftLog,
    tech_credit: state.techCredit,
    repo_evals: state.repoEvals
  }};
  const blob = new Blob([JSON.stringify(out, null, 2) + "\\n"], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "factory-metrics.json";
  a.click();
}});

document.getElementById("reset-btn").addEventListener("click", () => {{
  store.clear();
  state = DEFAULT_STATE();
  applyTheme(null);
  showTab("overview");
  renderHabits();
  renderHeaderMetrics();
}});

renderHabits();
renderHeaderMetrics();
</script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js" defer onload="(function(){{ if (!window.mermaid) return; mermaid.initialize({{ startOnLoad: false, theme: document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'neutral' }}); mermaid.render('cockpit-graph-svg', MERMAID_SRC).then(function(r){{ document.getElementById('mermaid-container').innerHTML = r.svg; }}).catch(function(){{}}); }})()"></script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a per-repo AI-Native Factory Cockpit HTML dashboard.")
    parser.add_argument("--repo", default=".", help="Path to repository root (default: .)")
    parser.add_argument("--out", default="docs/factory-cockpit.html", help="Output HTML file path")
    parser.add_argument("--metrics", default="", help="Optional path to .jstack/factory-metrics.json")
    parser.add_argument("--title", default="", help="Custom cockpit title")
    parser.add_argument("--screenshots-dir", default="", help="Optional extra screenshots directory")
    parser.add_argument("--max-modules", type=int, default=32, help="Max modules to display")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repo path not found: {repo}", file=sys.stderr)
        return 1

    metrics_p = Path(args.metrics).resolve() if args.metrics else None
    shots_p = Path(args.screenshots_dir).resolve() if args.screenshots_dir else None
    data = scan_repo(repo, metrics_p, shots_p, max(4, args.max_modules))
    title = args.title or f"{data['repo_name']} — AI-Native Factory Cockpit"
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = repo / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_html(data, title), encoding="utf-8")
    print(
        f"Wrote Factory Cockpit ({data['factory_score']['pct']}% · {data['factory_score']['maturity']} · "
        f"{data['totals']['modules']} modules, {data['totals']['edges']} edges, {data['totals']['suppressions']} suppressions) -> {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
