#!/usr/bin/env python3
"""Read-only repository & PR fact collector for agent-authored HTML briefs.

Zero external Python dependencies (Python 3.10+ stdlib only).
Does NOT generate generic HTML. Outputs compact, grounded JSON facts (real git
commits, diff stats, linter/CI configs, exact code suppressions with file:line,
key specs/ADRs/PSP/CDE/verify paths, and root agent prose sizes) so the coding
agent can author a sharp, truthful, zero-boilerplate single-HTML brief.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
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


def gather_repo_facts(repo: Path) -> dict[str, Any]:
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
    total_files = 0

    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        root_p = Path(root)
        for fname in sorted(files):
            fpath = root_p / fname
            try:
                rel = fpath.relative_to(repo)
            except ValueError:
                continue
            rel_str = rel.as_posix()
            ext = rel.suffix.lower()
            total_files += 1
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

            if ext in CODE_EXTS:
                lang_counts[ext] += 1
                if rel.name == "gather_facts.py":
                    continue
                try:
                    if fpath.stat().st_size <= 400_000:
                        for idx, ln in enumerate(fpath.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                            m = SUPPRESSION_RE.search(ln)
                            if m and len(suppressions) < 60:
                                suppressions.append({"file": rel_str, "line": idx, "token": m.group(1), "snippet": ln.strip()[:120]})
                except OSError:
                    pass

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
        "total_files": total_files,
        "top_level_areas": dict(top_dirs.most_common(15)),
        "code_by_ext": dict(lang_counts.most_common(12)),
        "lint_and_validation_configs": sorted(set(lint_configs)),
        "ci_workflows": sorted(set(ci_files)),
        "root_agent_docs": root_agent_docs,
        "factory_artifacts": {k: v[:25] for k, v in factory_artifacts.items() if v},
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
        files.append({"path": parts[2], "added": add_n, "deleted": del_n})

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
        "new_suppressions": new_suppressions,
        "commits": commits,
        "files": files[:100],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect grounded repo or PR facts as JSON for agent-authored HTML briefs.")
    parser.add_argument("--repo", default=".", help="Repository path (default: .)")
    parser.add_argument("--mode", choices=["repo", "pr"], default="repo", help="Fact collection mode")
    parser.add_argument("--base", default="main", help="Base ref for --mode pr (default: main)")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repo not found: {repo}", file=sys.stderr)
        return 1

    facts = gather_repo_facts(repo) if args.mode == "repo" else gather_pr_facts(repo, args.base)
    print(json.dumps(facts, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
