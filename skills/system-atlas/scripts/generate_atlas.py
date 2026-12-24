#!/usr/bin/env python3
"""Generate a single self-contained HTML Living System Atlas from a live repo.

Zero external Python dependencies (Python 3.10+ stdlib only).
Produces one browser-openable `.html` file (`file://`, zero local server,
CDNs allowed for Mermaid rendering with clean offline fallback, plus
`localStorage` persistence with a visible Reset / Clear State control).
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
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".rb",
    ".cs",
    ".swift",
    ".php",
    ".tf",
    ".sh",
    ".sql",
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
    if top in {"src", "apps", "packages", "services", "libs", "skills", "infra", "docs", "cmd", "internal", "pkg"} and len(parts) >= 3:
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
                if node.module:
                    candidate = base / Path(*node.module.split("."))
                else:
                    candidate = base
                targets.append(str(candidate))
            elif node.module:
                targets.append(node.module.split(".")[0])
    return targets


def scan_repo(repo: Path, screenshots_dir: Path | None, max_modules: int) -> dict[str, Any]:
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
    functional_docs: list[dict[str, Any]] = []
    lineage_docs: list[dict[str, Any]] = []
    formal_files: list[str] = []
    visual_assets: list[dict[str, Any]] = []
    agent_prose_files: list[dict[str, Any]] = []
    feature_list_items: list[dict[str, Any]] = []
    ci_workflows: list[str] = []
    cde_files: list[str] = []
    verify_harnesses: list[str] = []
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

        if rel_str.startswith(".github/workflows/") or rel_str in {".gitlab-ci.yml", "Makefile", "justfile"}:
            ci_workflows.append(rel_str)
        if ext in {".tf", ".tofu"} or "infra/cde/" in rel_str:
            cde_files.append(rel_str)
        if "verify-" in rel_str and rel.name == "SKILL.md":
            verify_harnesses.append(rel_str)
        if ext in {".tla", ".lean", ".coq"} or "statechart" in rel_str.lower():
            formal_files.append(rel_str)

        if rel.name in {"AGENTS.md", "CLAUDE.md", ".cursorrules", "GEMINI.md"} or rel_str.endswith("/SKILL.md"):
            try:
                size = fpath.stat().st_size
                agent_prose_files.append({"path": rel_str, "bytes": size})
            except OSError:
                pass

        # Functional & Lineage discovery
        if (
            "features/" in rel_str
            or rel_str.startswith("scenarios/")
            or "/scenarios/" in rel_str
            or "specs/" in rel_str
        ) and ext in {".md", ".json"}:
            preview = ""
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
                first_h = next((ln.lstrip("# ").strip() for ln in content.splitlines() if ln.strip().startswith("#")), rel.stem)
                preview = first_h[:120]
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
                preview = rel.stem
            functional_docs.append({"path": rel_str, "title": preview, "kind": "scenario" if "scenario" in rel_str else ("feature" if "feature" in rel_str else "spec")})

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
                    rows = max(0, len(txt.splitlines()) - 1)
                    title = f"{rel.name} ({rows} decision rows)"
            except Exception:
                pass
            kind = "PSP" if ("psp" in rel_str.lower()) else ("ADR" if "adr" in rel_str.lower() else ("TRAIL" if ext == ".tsv" else "PDR"))
            lineage_docs.append({"path": rel_str, "title": title, "kind": kind})

        # Visual assets discovery (prototypes & screenshots)
        if ext == ".html" and ("prototype" in rel_str.lower() or "mockup" in rel_str.lower() or "cockpit" in rel_str.lower()):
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

        # Code & suppression & edge analysis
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

        if is_code and not rel_str.endswith("generate_atlas.py") and not rel_str.endswith("generate_pr_review.py"):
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
                    resolved = os.path.normpath(os.path.join(rel.parent.as_posix(), imp)).replace("\\", "/")
                    targets.append(resolved)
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
                resolved = os.path.normpath(os.path.join(rel.parent.as_posix(), href)).replace("\\", "/")
                targets.append(resolved)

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
                    p = Path(t_clean)
                    cand_mod = module_name_for(p)
                    if cand_mod in modules or any(k.startswith(cand_mod + "/") for k in module_lookup):
                        target_mod = cand_mod
            if target_mod and target_mod != mod:
                raw_edges[(mod, target_mod)] += 1

    # Additional screenshots dir if supplied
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

    # Rank modules for graph clarity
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

    module_cards = []
    for name, info in top_mods.items():
        module_cards.append(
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
        )

    git_branch = run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]) or "unknown"
    git_sha = run_git(repo, ["rev-parse", "--short", "HEAD"]) or "uncommitted"
    raw_log = run_git(repo, ["log", "-n", "12", "--pretty=format:%h\t%cs\t%an\t%s"])
    recent_commits = []
    for line in raw_log.splitlines():
        parts = line.split("\t", 3)
        if len(parts) == 4:
            recent_commits.append({"sha": parts[0], "date": parts[1], "author": parts[2], "subject": parts[3]})

    root_agents_bytes = sum(f["bytes"] for f in agent_prose_files if "/" not in f["path"])
    layers_health = [
        {
            "layer": "1. Codebase Shape",
            "status": "strong" if len(top_mods) >= 2 else "info",
            "metric": f"{len(modules)} modules · {total_code_files} code files",
            "detail": "Modules extracted directly from directory layout & live imports/links.",
        },
        {
            "layer": "2. Static Analysis & Suppressions",
            "status": "strong" if len(all_suppressions) == 0 else ("warn" if len(all_suppressions) <= 10 else "risk"),
            "metric": f"{len(all_suppressions)} suppressions found",
            "detail": "Zero lint/type suppressions keeps agents from copying escape hatches.",
        },
        {
            "layer": "3. Behavioral & Property Tests",
            "status": "strong" if total_test_files > 0 else "warn",
            "metric": f"{total_test_files} test files · {len(functional_docs)} specs/scenarios",
            "detail": "Favor integration, E2E, and property-based tests over brittle unit mocks.",
        },
        {
            "layer": "4. Formal Methods & Statecharts",
            "status": "strong" if formal_files else "info",
            "metric": f"{len(formal_files)} formal/statechart specs",
            "detail": "Use TLA+/Lean/statecharts for stateful or high-blast-radius subsystems.",
        },
        {
            "layer": "5. Runtime & Sandbox Isolation",
            "status": "strong" if cde_files else "info",
            "metric": f"{len(cde_files)} IaC/CDE files",
            "detail": "Ephemeral Terraform/container sandboxes + Digital Twins isolate agent runs.",
        },
        {
            "layer": "6. Agent Feedback Loop & CI",
            "status": "strong" if (ci_workflows or verify_harnesses) else "warn",
            "metric": f"{len(ci_workflows)} CI/build files · {len(verify_harnesses)} verify-* harnesses",
            "detail": "Cold-start verified `verify-<app>` harness + fast CI gates give agents eyes.",
        },
        {
            "layer": "7. Agent Prose Budget (Last Resort)",
            "status": "strong" if root_agents_bytes <= 8000 else "warn",
            "metric": f"{root_agents_bytes:,}B root prose · {len(agent_prose_files)} skill/rule docs",
            "detail": "Keep root AGENTS.md/CLAUDE.md concise (~80–120 lines); shift enforceable rules left.",
        },
    ]

    return {
        "repo_name": repo.resolve().name,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "git_branch": git_branch,
        "git_sha": git_sha,
        "totals": {
            "files": total_files,
            "code_files": total_code_files,
            "test_files": total_test_files,
            "modules": len(modules),
            "edges": len(edges_list),
            "suppressions": len(all_suppressions),
            "functional_docs": len(functional_docs),
            "lineage_docs": len(lineage_docs),
            "visual_assets": len(visual_assets),
        },
        "modules": module_cards,
        "edges": edges_list[:80],
        "suppressions": all_suppressions,
        "functional_docs": functional_docs[:60],
        "feature_list": feature_list_items,
        "formal_files": formal_files[:30],
        "visual_assets": visual_assets,
        "lineage_docs": lineage_docs[:60],
        "recent_commits": recent_commits,
        "layers_health": layers_health,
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
    if edge_count == 0 and len(modules) > 1:
        lines.append("  %% No cross-module static imports detected among top modules")
    return "\n".join(lines)


def render_html(data: dict[str, Any], title: str) -> str:
    mermaid_src = build_mermaid_graph(data["modules"], data["edges"])
    safe_title = html.escape(title)
    payload_json = json.dumps(data).replace("</", "<\\/")
    mermaid_json = json.dumps(mermaid_src).replace("</", "<\\/")
    storage_key = f"jstack-atlas:{re.sub(r'[^a-z0-9_-]+', '-', data['repo_name'].lower())}:v1"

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
  --bg: #f8f8f6; --surface: #ffffff; --surface-2: #f1f1ed; --text: #181816; --muted: #5c5c57;
  --border: #e0e0da; --border-strong: #c8c8c0; --accent: #1d5bbf; --accent-soft: #e8f0fc;
  --good: #1b6b3a; --good-soft: #e7f4ec; --warn: #945d00; --warn-soft: #fcf3db;
  --bad: #a62b17; --bad-soft: #fceae6; --code-bg: #f3f3ef;
  color-scheme: light;
}}
:root[data-theme="dark"] {{
  --bg: #111110; --surface: #1a1a18; --surface-2: #242421; --text: #ededeb; --muted: #a6a69e;
  --border: #2e2e2a; --border-strong: #45453f; --accent: #7cb0ff; --accent-soft: #1a2942;
  --good: #7bd49a; --good-soft: #162e1f; --warn: #f0c05a; --warn-soft: #332a14;
  --bad: #f28b78; --bad-soft: #3b1c17; --code-bg: #1f1f1c;
  color-scheme: dark;
}}
body {{ margin: 0; background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 15px; line-height: 1.55; }}
.wrap {{ max-width: 1180px; margin: 0 auto; padding: 24px 20px 80px; }}
.top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }}
.top h1 {{ margin: 0 0 6px; font-size: 28px; letter-spacing: -0.015em; }}
.meta {{ color: var(--muted); font-size: 14px; display: flex; gap: 12px; flex-wrap: wrap; }}
.actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
button, .btn {{ min-height: 38px; padding: 6px 13px; border-radius: 9px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; font-size: 14px; cursor: pointer; }}
button:hover {{ border-color: var(--accent); }}
.btn-danger {{ color: var(--bad); border-color: var(--bad); }}
.nav {{ position: sticky; top: 0; z-index: 20; background: var(--bg); border-bottom: 1px solid var(--border); padding: 10px 0; margin: 16px 0 20px; display: flex; gap: 6px; flex-wrap: wrap; }}
.tab {{ border-radius: 999px; border: 1px solid var(--border); padding: 7px 14px; background: var(--surface); }}
.tab[aria-selected="true"] {{ background: var(--text); color: var(--bg); border-color: var(--text); font-weight: 600; }}
.panel[hidden] {{ display: none; }}
.metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 20px; }}
.metric {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; }}
.metric-v {{ font-size: 26px; font-weight: 700; line-height: 1.15; font-variant-numeric: tabular-nums; }}
.metric-l {{ font-size: 13px; color: var(--muted); margin-top: 4px; font-weight: 600; }}
.card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
.card h2 {{ margin: 0 0 8px; font-size: 19px; }}
.card h3 {{ margin: 0 0 8px; font-size: 16px; }}
.muted {{ color: var(--muted); }}
.split {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; align-items: start; }}
@media (max-width: 820px) {{ .split {{ grid-template-columns: 1fr; }} }}
.mermaid-box {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 14px; overflow-x: auto; }}
.search {{ width: 100%; padding: 9px 12px; border-radius: 9px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; margin-bottom: 12px; }}
.mod-list {{ display: flex; flex-direction: column; gap: 8px; max-height: 520px; overflow-y: auto; }}
.mod-item {{ text-align: left; width: 100%; padding: 11px 13px; border-radius: 10px; border: 1px solid var(--border); background: var(--surface); display: flex; justify-content: space-between; gap: 10px; align-items: center; }}
.mod-item[aria-current="true"] {{ border-color: var(--accent); background: var(--accent-soft); }}
.pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; border: 1px solid var(--border); background: var(--surface-2); color: var(--muted); }}
.pill.strong {{ background: var(--good-soft); color: var(--good); border-color: transparent; }}
.pill.warn {{ background: var(--warn-soft); color: var(--warn); border-color: transparent; }}
.pill.risk {{ background: var(--bad-soft); color: var(--bad); border-color: transparent; }}
.pill.info {{ background: var(--accent-soft); color: var(--accent); border-color: transparent; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ text-align: left; padding: 9px 11px; border-bottom: 1px solid var(--border); vertical-align: top; }}
th {{ font-size: 12.5px; color: var(--muted); background: var(--surface-2); }}
code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; background: var(--code-bg); padding: 1px 5px; border-radius: 5px; }}
.gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }}
.shot {{ border: 1px solid var(--border); border-radius: 10px; overflow: hidden; background: var(--surface-2); }}
.shot img {{ width: 100%; height: 170px; object-fit: cover; display: block; background: var(--bg); }}
.shot-body {{ padding: 10px 12px; font-size: 13px; }}
.check-item {{ display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; margin-bottom: 8px; cursor: pointer; background: var(--surface); }}
.check-item input {{ width: 18px; height: 18px; margin-top: 2px; accent-color: var(--accent); }}
pre {{ margin: 0; background: var(--code-bg); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow-x: auto; font-size: 13px; }}
</style>
</head>
<body>
<main class="wrap">
  <header class="top">
    <div>
      <h1>{safe_title}</h1>
      <div class="meta">
        <span>Repo: <code>{html.escape(data['repo_name'])}</code></span>
        <span>Branch: <code>{html.escape(data['git_branch'])}</code> @ <code>{html.escape(data['git_sha'])}</code></span>
        <span>Generated: {html.escape(data['generated_at'])}</span>
      </div>
    </div>
    <div class="actions">
      <button type="button" id="theme-toggle">Toggle theme</button>
      <button type="button" id="export-btn">Export ownership JSON</button>
      <button type="button" class="btn-danger" id="reset-btn">Reset / Clear State</button>
    </div>
  </header>

  <nav class="nav" role="tablist" aria-label="Living System Atlas sections">
    <button type="button" class="tab" role="tab" data-tab="arch" aria-selected="true">1. Architecture Map</button>
    <button type="button" class="tab" role="tab" data-tab="flows" aria-selected="false">2. Functional Flows &amp; Statecharts</button>
    <button type="button" class="tab" role="tab" data-tab="visuals" aria-selected="false">3. Visual Gallery</button>
    <button type="button" class="tab" role="tab" data-tab="lineage" aria-selected="false">4. Why &amp; Lineage Trail</button>
    <button type="button" class="tab" role="tab" data-tab="health" aria-selected="false">5. 7-Layer Health &amp; 2 AM Readiness</button>
  </nav>

  <section class="metrics" id="summary-metrics"></section>

  <section class="panel" data-panel="arch">
    <div class="card">
      <h2>Live Module Dependency Graph</h2>
      <p class="muted">Extracted automatically from real imports and relative links (zero hand-drawn fiction). Click any module below to inspect files, dependencies, and suppressions.</p>
      <div class="mermaid-box" id="mermaid-container"><pre id="mermaid-fallback"></pre></div>
    </div>
    <div class="split">
      <div class="card">
        <h3>Modules (<span id="mod-count">0</span>)</h3>
        <input type="search" class="search" id="mod-search" placeholder="Filter modules by name or file...">
        <div class="mod-list" id="mod-list"></div>
      </div>
      <div class="card" id="mod-detail">
        <h3>Select a module</h3>
        <p class="muted">Click a module on the left to inspect its boundaries, incoming/outgoing dependencies, and sample files.</p>
      </div>
    </div>
  </section>

  <section class="panel" data-panel="flows" hidden>
    <div class="card">
      <h2>Feature List &amp; Verification Status</h2>
      <div id="feature-list-box"></div>
    </div>
    <div class="split">
      <div class="card">
        <h3>User-POV Feature Maps, Specs &amp; Holdout Scenarios</h3>
        <div id="functional-docs-box"></div>
      </div>
      <div class="card">
        <h3>Formal Models &amp; Statecharts</h3>
        <div id="formal-docs-box"></div>
      </div>
    </div>
  </section>

  <section class="panel" data-panel="visuals" hidden>
    <div class="card">
      <h2>Visual Gallery (UI Captures &amp; Single-HTML Prototypes)</h2>
      <p class="muted">Populated from discovered screenshots (<code>.png/.jpg/.webp</code>) and single-file HTML mockups. Run <code>verify-&lt;app&gt;</code> or pass <code>--screenshots-dir</code> to capture all states (populated, empty, loading, error).</p>
      <div class="gallery" id="visual-gallery"></div>
    </div>
  </section>

  <section class="panel" data-panel="lineage" hidden>
    <div class="split">
      <div class="card">
        <h3>Strategy, Decisions &amp; Audit Trails (PSP · PDR · ADR · TSV)</h3>
        <div id="lineage-docs-box"></div>
      </div>
      <div class="card">
        <h3>Recent Git Commits</h3>
        <div id="commits-box"></div>
      </div>
    </div>
  </section>

  <section class="panel" data-panel="health" hidden>
    <div class="card">
      <h2>7-Layer Deterministic Verification Stack</h2>
      <div id="health-table-box"></div>
    </div>
    <div class="split">
      <div class="card">
        <h3>2 AM Incident Rule — Cognitive-Ownership Checklist</h3>
        <p class="muted">Tick a subsystem only when <strong>you</strong> can explain its data flow, boundaries, failure modes, and rollback path in 60 seconds without opening raw files. Saved in <code>localStorage</code>.</p>
        <p><strong id="ownership-score">0 / 0 modules verified</strong></p>
        <div id="ownership-list"></div>
      </div>
      <div class="card">
        <h3>Lint &amp; Type Suppressions (<span id="supp-count">0</span>)</h3>
        <p class="muted">Agents treat surviving suppressions as permission to copy shortcuts. Shift left with AST codemods and CI bans.</p>
        <div id="suppressions-box"></div>
      </div>
    </div>
  </section>
</main>

<script>
const ATLAS = {payload_json};
const MERMAID_SRC = {mermaid_json};
const STORAGE_KEY = {json.dumps(storage_key)};

const store = {{
  load() {{
    try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}") || {{}}; }}
    catch (_) {{ return {{}}; }}
  }},
  save(obj) {{
    try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(obj)); }} catch (_) {{}}
  }},
  clear() {{
    try {{ localStorage.removeItem(STORAGE_KEY); }} catch (_) {{}}
  }}
}};

let state = store.load();
state.owned = state.owned || {{}};
state.tab = state.tab || "arch";

function esc(s) {{
  return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

// Theme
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

// Tabs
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

// Summary metrics
const T = ATLAS.totals;
document.getElementById("summary-metrics").innerHTML = [
  [T.modules, "Bounded Modules"],
  [T.edges, "Live Import Edges"],
  [T.code_files, "Code Files (" + T.test_files + " tests)"],
  [T.functional_docs, "Specs & Scenarios"],
  [T.lineage_docs, "PSP / ADR / Trails"],
  [T.suppressions, "Lint/Type Suppressions"]
].map(([v, l]) => `<div class="metric"><div class="metric-v">${{esc(v)}}</div><div class="metric-l">${{esc(l)}}</div></div>`).join("");

// Mermaid fallback + optional CDN render
document.getElementById("mermaid-fallback").textContent = MERMAID_SRC;

// Module Explorer
let selectedMod = ATLAS.modules[0] ? ATLAS.modules[0].name : null;
function renderModDetail(name) {{
  const m = ATLAS.modules.find(x => x.name === name);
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
  const filtered = ATLAS.modules.filter(m => !q || m.name.toLowerCase().includes(q) || m.sample_files.some(f => f.toLowerCase().includes(q)));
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

// Functional Flows
const flBox = document.getElementById("feature-list-box");
if (ATLAS.feature_list.length) {{
  flBox.innerHTML = `<table><thead><tr><th>ID</th><th>Description</th><th>Status</th><th>Source</th></tr></thead><tbody>` +
    ATLAS.feature_list.map(i => `<tr><td><code>${{esc(i.id)}}</code></td><td>${{esc(i.description)}}</td><td><span class="pill ${{i.passes ? "strong" : "warn"}}">${{i.passes ? "PASS" : "PENDING"}}</span></td><td><code>${{esc(i.source)}}</code></td></tr>`).join("") +
    `</tbody></table>`;
}} else {{
  flBox.innerHTML = `<p class="muted">No <code>feature_list.json</code> found yet. Create one with <code>spec-prd</code> to track verified vertical slices here.</p>`;
}}

document.getElementById("functional-docs-box").innerHTML = ATLAS.functional_docs.length
  ? `<table><thead><tr><th>Type</th><th>Title</th><th>Path</th></tr></thead><tbody>` +
    ATLAS.functional_docs.map(d => `<tr><td><span class="pill info">${{esc(d.kind)}}</span></td><td>${{esc(d.title)}}</td><td><code>${{esc(d.path)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No <code>verify-*/features/</code>, <code>scenarios/</code>, or <code>docs/specs/</code> files discovered yet.</p>`;

document.getElementById("formal-docs-box").innerHTML = ATLAS.formal_files.length
  ? `<ul>` + ATLAS.formal_files.map(f => `<li><code>${{esc(f)}}</code></li>`).join("") + `</ul>`
  : `<p class="muted">No TLA+, Lean, or statechart models discovered. Use <code>formal-verification</code> for critical state machines.</p>`;

// Visual Gallery
document.getElementById("visual-gallery").innerHTML = ATLAS.visual_assets.length
  ? ATLAS.visual_assets.map(v => v.kind === "image"
      ? `<div class="shot">${{v.data_uri ? `<img src="${{v.data_uri}}" alt="${{esc(v.name)}}">` : `<div style="padding:36px;text-align:center" class="muted">Image (>250KB)</div>`}}<div class="shot-body"><strong>${{esc(v.name)}}</strong><br><code>${{esc(v.path)}}</code></div></div>`
      : `<div class="shot"><div style="padding:28px;text-align:center"><strong>Interactive HTML</strong></div><div class="shot-body"><strong>${{esc(v.name)}}</strong><br><code>${{esc(v.path)}}</code></div></div>`
    ).join("")
  : `<p class="muted">No screenshots or HTML prototypes discovered yet. Run <code>playbooks/prototype.md</code> or pass <code>--screenshots-dir</code>.</p>`;

// Lineage
document.getElementById("lineage-docs-box").innerHTML = ATLAS.lineage_docs.length
  ? `<table><thead><tr><th>Type</th><th>Title</th><th>Path</th></tr></thead><tbody>` +
    ATLAS.lineage_docs.map(d => `<tr><td><span class="pill info">${{esc(d.kind)}}</span></td><td>${{esc(d.title)}}</td><td><code>${{esc(d.path)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No PSP, ADR, PDR, or TSV decision trails found yet. Run <code>product-strategy-philosophy</code> or <code>communicate</code> (<code>TRAIL</code>).</p>`;

document.getElementById("commits-box").innerHTML = ATLAS.recent_commits.length
  ? `<table><thead><tr><th>SHA</th><th>Date</th><th>Summary</th></tr></thead><tbody>` +
    ATLAS.recent_commits.map(c => `<tr><td><code>${{esc(c.sha)}}</code></td><td>${{esc(c.date)}}</td><td>${{esc(c.subject)}}</td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No git commit history available.</p>`;

// 7-Layer Health
document.getElementById("health-table-box").innerHTML = `<table><thead><tr><th>Layer</th><th>Status</th><th>Measured</th><th>Guidance</th></tr></thead><tbody>` +
  ATLAS.layers_health.map(l => `<tr><td><strong>${{esc(l.layer)}}</strong></td><td><span class="pill ${{esc(l.status)}}">${{esc(l.status.toUpperCase())}}</span></td><td><code>${{esc(l.metric)}}</code></td><td class="muted">${{esc(l.detail)}}</td></tr>`).join("") +
  `</tbody></table>`;

// Suppressions
document.getElementById("supp-count").textContent = ATLAS.suppressions.length;
document.getElementById("suppressions-box").innerHTML = ATLAS.suppressions.length
  ? `<table><thead><tr><th>Location</th><th>Token</th><th>Code</th></tr></thead><tbody>` +
    ATLAS.suppressions.slice(0, 30).map(s => `<tr><td><code>${{esc(s.file)}}:${{s.line}}</code></td><td><span class="pill warn">${{esc(s.token)}}</span></td><td><code>${{esc(s.snippet)}}</code></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">Zero lint/type suppressions detected across scanned code files.</p>`;

// 2 AM Ownership Checklist
function renderOwnership() {{
  const mods = ATLAS.modules.slice(0, 20);
  const done = mods.filter(m => state.owned[m.name]).length;
  document.getElementById("ownership-score").textContent = `${{done}} / ${{mods.length}} modules verified for 2 AM readiness`;
  const list = document.getElementById("ownership-list");
  list.innerHTML = mods.map(m => `
    <label class="check-item">
      <input type="checkbox" data-own="${{esc(m.name)}}" ${{state.owned[m.name] ? "checked" : ""}}>
      <span><strong><code>${{esc(m.name)}}</code></strong> — I can explain its data flow, invariants, failure modes, and rollback path in 60s.</span>
    </label>
  `).join("");
  list.querySelectorAll("input[data-own]").forEach(cb => cb.addEventListener("change", () => {{
    state.owned[cb.dataset.own] = cb.checked;
    store.save(state);
    renderOwnership();
  }}));
}}
renderOwnership();

// Export & Reset
document.getElementById("export-btn").addEventListener("click", () => {{
  const blob = new Blob([JSON.stringify({{ repo: ATLAS.repo_name, sha: ATLAS.git_sha, owned: state.owned }}, null, 2)], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = ATLAS.repo_name + "-ownership.json";
  a.click();
}});

document.getElementById("reset-btn").addEventListener("click", () => {{
  store.clear();
  state = {{ owned: {{}}, tab: "arch" }};
  applyTheme(null);
  showTab("arch");
  renderOwnership();
}});
</script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js" defer onload="(function(){{ if (!window.mermaid) return; mermaid.initialize({{ startOnLoad: false, theme: document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'neutral' }}); mermaid.render('atlas-graph-svg', MERMAID_SRC).then(function(r){{ document.getElementById('mermaid-container').innerHTML = r.svg; }}).catch(function(){{}}); }})()"></script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a single-file Living System Atlas HTML dashboard.")
    parser.add_argument("--repo", default=".", help="Path to repository root (default: .)")
    parser.add_argument("--out", default="docs/atlas/index.html", help="Output HTML file path")
    parser.add_argument("--title", default="", help="Custom dashboard title")
    parser.add_argument("--screenshots-dir", default="", help="Optional extra screenshots directory")
    parser.add_argument("--max-modules", type=int, default=32, help="Max module cards/nodes to display")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repo path not found: {repo}", file=sys.stderr)
        return 1

    shots = Path(args.screenshots_dir).resolve() if args.screenshots_dir else None
    data = scan_repo(repo, shots, max(4, args.max_modules))
    title = args.title or f"{data['repo_name']} — Living System Atlas"
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = repo / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_html(data, title), encoding="utf-8")
    print(f"Wrote Living System Atlas ({data['totals']['modules']} modules, {data['totals']['edges']} edges, {data['totals']['suppressions']} suppressions) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
