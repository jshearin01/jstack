#!/usr/bin/env python3
"""Generate a single self-contained HTML Per-PR Interactive Review Surface.

Zero external Python dependencies (Python 3.10+ stdlib only).
Replaces line-by-line boilerplate diff review with:
  - Architecture & Module Delta (touched boundaries + new suppressions flagged)
  - Blast-Radius Safety Fact + Executed Proof Logs + Visual Screenshots
  - Interactive Unresolved Assumptions triage (Accept / Shift Left / Block)
    persisted to localStorage with Reset / Clear State + 1-click Copy Verdict.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SUPPRESSION_RE = re.compile(
    r"(eslint-disable|@ts-ignore|@ts-expect-error|@ts-nocheck|#\s*type:\s*ignore|#\s*noqa\b|#\[allow\(|//\s*nolint\b)",
    re.I,
)
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def run_git(repo: Path, args: list[str]) -> str:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        return res.stdout if res.returncode == 0 else ""
    except Exception:
        return ""


def module_for(path_str: str) -> str:
    parts = Path(path_str).parts
    if len(parts) <= 1:
        return "(root)"
    if parts[0] in {"src", "apps", "packages", "services", "libs", "skills", "infra", "docs", "cmd", "internal", "pkg"} and len(parts) >= 3:
        return f"{parts[0]}/{parts[1]}"
    return parts[0]


def collect_pr_data(
    repo: Path,
    base_ref: str,
    safety_fact: str,
    proof_file: Path | None,
    assumptions_file: Path | None,
    screenshots_dir: Path | None,
) -> dict[str, Any]:
    branch = run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).strip() or "HEAD"
    head_sha = run_git(repo, ["rev-parse", "--short", "HEAD"]).strip() or "working-tree"

    # Determine diff range: if base_ref exists and differs from HEAD, diff base...HEAD; else diff HEAD (working tree) or HEAD~1..HEAD
    diff_range = f"{base_ref}...HEAD"
    numstat = run_git(repo, ["diff", "--numstat", diff_range]).strip()
    name_status = run_git(repo, ["diff", "--name-status", diff_range]).strip()
    unified_diff = run_git(repo, ["diff", "-U0", diff_range])
    commits_raw = run_git(repo, ["log", f"{base_ref}..HEAD", "--pretty=format:%h\t%cs\t%s"]).strip()

    if not numstat:
        # Fallback to working tree vs HEAD
        diff_range = "HEAD (working tree)"
        numstat = run_git(repo, ["diff", "--numstat", "HEAD"]).strip()
        name_status = run_git(repo, ["diff", "--name-status", "HEAD"]).strip()
        unified_diff = run_git(repo, ["diff", "-U0", "HEAD"])

    if not numstat:
        # Fallback to last commit so running on a clean main branch still produces a useful sample surface
        diff_range = "HEAD~1..HEAD"
        numstat = run_git(repo, ["diff", "--numstat", "HEAD~1..HEAD"]).strip()
        name_status = run_git(repo, ["diff", "--name-status", "HEAD~1..HEAD"]).strip()
        unified_diff = run_git(repo, ["diff", "-U0", "HEAD~1..HEAD"])
        commits_raw = run_git(repo, ["log", "-n", "1", "--pretty=format:%h\t%cs\t%s"]).strip()

    status_map: dict[str, str] = {}
    for ln in name_status.splitlines():
        parts = ln.split("\t")
        if len(parts) >= 2:
            status_map[parts[-1]] = parts[0]

    files: list[dict[str, Any]] = []
    mod_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "added": 0, "deleted": 0})
    total_added = 0
    total_deleted = 0

    for ln in numstat.splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        add_s, del_s, path_s = parts[0], parts[1], parts[2]
        added = int(add_s) if add_s.isdigit() else 0
        deleted = int(del_s) if del_s.isdigit() else 0
        total_added += added
        total_deleted += deleted
        mod = module_for(path_s)
        mod_stats[mod]["files"] += 1
        mod_stats[mod]["added"] += added
        mod_stats[mod]["deleted"] += deleted
        files.append(
            {
                "path": path_s,
                "module": mod,
                "status": status_map.get(path_s, "M"),
                "added": added,
                "deleted": deleted,
            }
        )

    # Detect newly introduced lint/type suppressions in added code lines (skip docs/markdown)
    code_exts = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rs", ".java", ".kt", ".rb", ".cs", ".swift", ".php", ".sh"}
    new_suppressions: list[dict[str, str]] = []
    current_file = ""
    for ln in unified_diff.splitlines():
        if ln.startswith("+++ b/"):
            current_file = ln[6:]
        elif ln.startswith("+") and not ln.startswith("+++"):
            if Path(current_file).suffix.lower() not in code_exts:
                continue
            if current_file.endswith(("generate_atlas.py", "generate_pr_review.py")):
                continue
            m = SUPPRESSION_RE.search(ln)
            if m and len(new_suppressions) < 40:
                new_suppressions.append({"file": current_file, "token": m.group(1), "line": ln[1:].strip()[:140]})

    commits = []
    for ln in commits_raw.splitlines():
        parts = ln.split("\t", 2)
        if len(parts) == 3:
            commits.append({"sha": parts[0], "date": parts[1], "subject": parts[2]})

    proof_text = ""
    if proof_file and proof_file.exists():
        proof_text = proof_file.read_text(encoding="utf-8", errors="ignore")[:25_000]

    assumptions: list[dict[str, str]] = []
    if assumptions_file and assumptions_file.exists():
        raw = assumptions_file.read_text(encoding="utf-8", errors="ignore").strip()
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                for i, item in enumerate(parsed, 1):
                    if isinstance(item, dict):
                        assumptions.append({"id": f"a{i}", "area": str(item.get("area", "Scope")), "text": str(item.get("text", item))})
                    else:
                        assumptions.append({"id": f"a{i}", "area": "Assumption", "text": str(item)})
        except json.JSONDecodeError:
            for i, ln in enumerate(raw.splitlines(), 1):
                clean = ln.strip().lstrip("-*• ").strip()
                if clean:
                    assumptions.append({"id": f"a{i}", "area": "Unresolved Assumption", "text": clean})

    if not assumptions:
        # Seed default high-signal 2 AM review checks tailored to the actual touched modules
        touched_names = ", ".join(sorted(mod_stats.keys())[:4]) or "this branch"
        assumptions = [
            {"id": "a1", "area": "2 AM Incident Readiness", "text": f"I can explain the data flow, invariants, and rollback path for {touched_names} in 60 seconds."},
            {"id": "a2", "area": "Behavioral Proof", "text": "Observed verification commands / holdout scenarios ran against the real surface (not mocks or compilation alone)."},
            {"id": "a3", "area": "Shift-Left Opportunity", "text": "Every review friction or edge-case catch in this PR is encoded into a type, lint, or property test rather than prose."},
        ]
        if new_suppressions:
            assumptions.insert(
                0,
                {
                    "id": "a0",
                    "area": "New Suppressions Flagged",
                    "text": f"Diff introduces {len(new_suppressions)} lint/type suppression(s) — verify each is justified or shift left to eliminate them.",
                },
            )

    screenshots: list[dict[str, str]] = []
    if screenshots_dir and screenshots_dir.exists():
        for p in sorted(screenshots_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS and len(screenshots) < 16:
                data_uri = ""
                try:
                    if p.stat().st_size <= 350_000:
                        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
                        data_uri = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
                except OSError:
                    pass
                screenshots.append({"name": p.name, "path": str(p), "data_uri": data_uri})

    modules_list = [
        {"name": k, **v}
        for k, v in sorted(mod_stats.items(), key=lambda kv: -(kv[1]["added"] + kv[1]["deleted"]))
    ]

    return {
        "repo_name": repo.resolve().name,
        "branch": branch,
        "head_sha": head_sha,
        "diff_range": diff_range,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "safety_fact": safety_fact or "Not yet provided — run `investigate` (`BLAST-RADIUS`) and pass `--safety-fact` to record the executed proof.",
        "totals": {
            "files": len(files),
            "modules": len(modules_list),
            "added": total_added,
            "deleted": total_deleted,
            "commits": len(commits),
            "new_suppressions": len(new_suppressions),
        },
        "modules": modules_list,
        "files": files[:150],
        "commits": commits[:30],
        "new_suppressions": new_suppressions,
        "proof_text": proof_text,
        "assumptions": assumptions,
        "screenshots": screenshots,
    }


def build_impact_mermaid(branch: str, modules: list[dict[str, Any]]) -> str:
    safe_branch = branch.replace('"', "'")
    lines = ["flowchart LR", f'  PR(["Change: {safe_branch}"])']
    for idx, m in enumerate(modules[:14]):
        label = f"{m['name']} (+{m['added']}/-{m['deleted']})".replace('"', "'")
        lines.append(f'  M{idx}["{label}"]')
        lines.append(f"  PR --> M{idx}")
    if not modules:
        lines.append('  EMPTY["No file changes detected"]')
        lines.append("  PR --> EMPTY")
    return "\n".join(lines)


def render_html(data: dict[str, Any], title: str) -> str:
    safe_title = html.escape(title)
    payload_json = json.dumps(data).replace("</", "<\\/")
    mermaid_json = json.dumps(build_impact_mermaid(data["branch"], data["modules"])).replace("</", "<\\/")
    storage_key = f"jstack-pr-review:{re.sub(r'[^a-z0-9_-]+', '-', (data['repo_name'] + '-' + data['branch'] + '-' + data['head_sha']).lower())}:v1"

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
.wrap {{ max-width: 1120px; margin: 0 auto; padding: 24px 20px 80px; }}
.top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; margin-bottom: 18px; }}
.top h1 {{ margin: 0 0 6px; font-size: 26px; }}
.meta {{ color: var(--muted); font-size: 14px; display: flex; gap: 12px; flex-wrap: wrap; }}
.actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
button {{ min-height: 36px; padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; font-size: 14px; cursor: pointer; }}
button:hover {{ border-color: var(--accent); }}
.btn-primary {{ background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }}
.btn-danger {{ color: var(--bad); border-color: var(--bad); }}
.metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 18px; }}
.metric {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 13px; }}
.metric-v {{ font-size: 24px; font-weight: 700; font-variant-numeric: tabular-nums; }}
.metric-l {{ font-size: 13px; color: var(--muted); font-weight: 600; }}
.card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
.card h2 {{ margin: 0 0 8px; font-size: 18px; }}
.callout {{ border-left: 4px solid var(--accent); background: var(--accent-soft); border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; }}
.callout.bad {{ border-left-color: var(--bad); background: var(--bad-soft); }}
.muted {{ color: var(--muted); }}
code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; background: var(--code-bg); padding: 1px 5px; border-radius: 5px; }}
pre {{ margin: 0; background: var(--code-bg); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow-x: auto; font-size: 13px; max-height: 360px; }}
.mermaid-box {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px; overflow-x: auto; margin-bottom: 12px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); }}
th {{ font-size: 12.5px; color: var(--muted); background: var(--surface-2); }}
.triage-item {{ border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; margin-bottom: 10px; background: var(--surface-2); }}
.triage-head {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }}
.triage-btns {{ display: flex; gap: 6px; }}
.t-btn {{ font-size: 13px; min-height: 32px; padding: 4px 10px; }}
.t-btn[data-active="true"][data-choice="accept"] {{ background: var(--good); color: #fff; border-color: var(--good); }}
.t-btn[data-active="true"][data-choice="shift-left"] {{ background: var(--warn); color: #fff; border-color: var(--warn); }}
.t-btn[data-active="true"][data-choice="block"] {{ background: var(--bad); color: #fff; border-color: var(--bad); }}
textarea {{ width: 100%; min-height: 52px; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font: inherit; font-size: 13.5px; margin-top: 6px; }}
.gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; }}
.shot {{ border: 1px solid var(--border); border-radius: 10px; overflow: hidden; background: var(--surface-2); }}
.shot img {{ width: 100%; height: 160px; object-fit: cover; display: block; }}
.shot-body {{ padding: 8px 10px; font-size: 13px; }}
.pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; background: var(--surface-2); color: var(--muted); }}
.pill.good {{ background: var(--good-soft); color: var(--good); }}
.pill.bad {{ background: var(--bad-soft); color: var(--bad); }}
</style>
</head>
<body>
<main class="wrap">
  <header class="top">
    <div>
      <h1>{safe_title}</h1>
      <div class="meta">
        <span>Repo: <code>{html.escape(data['repo_name'])}</code></span>
        <span>Branch: <code>{html.escape(data['branch'])}</code> @ <code>{html.escape(data['head_sha'])}</code></span>
        <span>Diff: <code>{html.escape(data['diff_range'])}</code></span>
        <span>Generated: {html.escape(data['generated_at'])}</span>
      </div>
    </div>
    <div class="actions">
      <button type="button" class="btn-primary" id="copy-verdict">Copy Review Verdict</button>
      <button type="button" id="theme-toggle">Toggle theme</button>
      <button type="button" class="btn-danger" id="reset-btn">Reset / Clear State</button>
    </div>
  </header>

  <section class="metrics" id="metrics"></section>

  <section class="card">
    <h2>1. Blast-Radius Safety Fact</h2>
    <div class="callout"><strong>The one fact this change is safe because of:</strong><br><span id="safety-fact"></span></div>
    <div id="supp-alert"></div>
  </section>

  <section class="card">
    <h2>2. Architecture &amp; Boundary Delta</h2>
    <p class="muted">Focus on touched modules and boundaries first rather than skimming raw boilerplate lines.</p>
    <div class="mermaid-box" id="mermaid-container"><pre id="mermaid-fallback"></pre></div>
    <div id="modules-table"></div>
  </section>

  <section class="card">
    <h2>3. Interactive Assumption &amp; Risk Triage</h2>
    <p class="muted">Mark each item <strong>Accept</strong>, <strong>Shift Left</strong> (convert to type/lint/test), or <strong>Block</strong>. Saved in <code>localStorage</code>; click <strong>Copy Review Verdict</strong> when done.</p>
    <div id="triage-list"></div>
  </section>

  <section class="card">
    <h2>4. Functional Proofs &amp; Visual Captures</h2>
    <div id="screenshots-box"></div>
    <h3 style="margin-top:14px">Executed Proof Output</h3>
    <div id="proof-box"></div>
  </section>

  <section class="card">
    <h2>5. Touched Files &amp; Commits</h2>
    <div id="commits-box" style="margin-bottom:14px"></div>
    <div id="files-box"></div>
  </section>
</main>

<script>
const PR = {payload_json};
const MERMAID_SRC = {mermaid_json};
const STORAGE_KEY = {json.dumps(storage_key)};

const store = {{
  load() {{ try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}") || {{}}; }} catch (_) {{ return {{}}; }} }},
  save(v) {{ try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(v)); }} catch (_) {{}} }},
  clear() {{ try {{ localStorage.removeItem(STORAGE_KEY); }} catch (_) {{}} }}
}};

let state = store.load();
state.decisions = state.decisions || {{}};
state.notes = state.notes || {{}};

function esc(s) {{
  return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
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

document.getElementById("metrics").innerHTML = [
  [PR.totals.modules, "Modules Touched"],
  [PR.totals.files, "Files Changed"],
  ["+" + PR.totals.added + " / -" + PR.totals.deleted, "Lines Delta"],
  [PR.totals.commits, "Commits"],
  [PR.totals.new_suppressions, "New Suppressions"]
].map(([v, l]) => `<div class="metric"><div class="metric-v">${{esc(v)}}</div><div class="metric-l">${{esc(l)}}</div></div>`).join("");

document.getElementById("safety-fact").textContent = PR.safety_fact;

if (PR.new_suppressions.length) {{
  document.getElementById("supp-alert").innerHTML = `<div class="callout bad"><strong>Warning: ${{PR.new_suppressions.length}} new lint/type suppression(s) added in this diff</strong><ul>` +
    PR.new_suppressions.map(s => `<li><code>${{esc(s.file)}}</code> — <span class="pill bad">${{esc(s.token)}}</span> <code>${{esc(s.line)}}</code></li>`).join("") + `</ul></div>`;
}}

document.getElementById("mermaid-fallback").textContent = MERMAID_SRC;

document.getElementById("modules-table").innerHTML = PR.modules.length
  ? `<table><thead><tr><th>Module / Boundary</th><th>Files</th><th>Added</th><th>Deleted</th></tr></thead><tbody>` +
    PR.modules.map(m => `<tr><td><code>${{esc(m.name)}}</code></td><td>${{m.files}}</td><td><span class="pill good">+${{m.added}}</span></td><td><span class="pill bad">-${{m.deleted}}</span></td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No modified modules detected in diff.</p>`;

function renderTriage() {{
  const box = document.getElementById("triage-list");
  box.innerHTML = PR.assumptions.map(a => {{
    const cur = state.decisions[a.id] || "";
    const note = state.notes[a.id] || "";
    return `
      <div class="triage-item">
        <div class="triage-head">
          <div><span class="pill">${{esc(a.area)}}</span> <strong>${{esc(a.text)}}</strong></div>
          <div class="triage-btns">
            <button type="button" class="t-btn" data-id="${{esc(a.id)}}" data-choice="accept" data-active="${{cur === "accept"}}">Accept</button>
            <button type="button" class="t-btn" data-id="${{esc(a.id)}}" data-choice="shift-left" data-active="${{cur === "shift-left"}}">Shift Left</button>
            <button type="button" class="t-btn" data-id="${{esc(a.id)}}" data-choice="block" data-active="${{cur === "block"}}">Block</button>
          </div>
        </div>
        <textarea data-note="${{esc(a.id)}}" placeholder="Optional reviewer note or follow-up check...">${{esc(note)}}</textarea>
      </div>
    `;
  }}).join("");

  box.querySelectorAll(".t-btn").forEach(btn => btn.addEventListener("click", () => {{
    state.decisions[btn.dataset.id] = btn.dataset.choice;
    store.save(state);
    renderTriage();
  }}));
  box.querySelectorAll("textarea[data-note]").forEach(ta => ta.addEventListener("input", () => {{
    state.notes[ta.dataset.note] = ta.value;
    store.save(state);
  }}));
}}
renderTriage();

document.getElementById("screenshots-box").innerHTML = PR.screenshots.length
  ? `<div class="gallery">` + PR.screenshots.map(s => `<div class="shot">${{s.data_uri ? `<img src="${{s.data_uri}}" alt="${{esc(s.name)}}">` : `<div style="padding:28px;text-align:center" class="muted">Large image</div>`}}<div class="shot-body"><strong>${{esc(s.name)}}</strong></div></div>`).join("") + `</div>`
  : `<p class="muted">No screenshots attached. Pass <code>--screenshots-dir</code> to embed Playwright visual captures.</p>`;

document.getElementById("proof-box").innerHTML = PR.proof_text
  ? `<pre><code>${{esc(PR.proof_text)}}</code></pre>`
  : `<p class="muted">No proof output log attached. Pass <code>--proof-file</code> with your executed test/holdout transcript.</p>`;

document.getElementById("commits-box").innerHTML = PR.commits.length
  ? `<table><thead><tr><th>SHA</th><th>Date</th><th>Commit</th></tr></thead><tbody>` + PR.commits.map(c => `<tr><td><code>${{esc(c.sha)}}</code></td><td>${{esc(c.date)}}</td><td>${{esc(c.subject)}}</td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">Working-tree changes (no unmerged commits in range).</p>`;

document.getElementById("files-box").innerHTML = PR.files.length
  ? `<table><thead><tr><th>Status</th><th>Module</th><th>File</th><th>Delta</th></tr></thead><tbody>` +
    PR.files.map(f => `<tr><td><code>${{esc(f.status)}}</code></td><td><code>${{esc(f.module)}}</code></td><td><code>${{esc(f.path)}}</code></td><td>+${{f.added}} / -${{f.deleted}}</td></tr>`).join("") + `</tbody></table>`
  : `<p class="muted">No files changed.</p>`;

document.getElementById("copy-verdict").addEventListener("click", () => {{
  const lines = [
    `## PR Review Verdict — ${{PR.branch}} (@ ${{PR.head_sha}})`,
    `- **Modules touched:** ${{PR.modules.map(m => m.name).join(", ") || "none"}}`,
    `- **New suppressions:** ${{PR.totals.new_suppressions}}`,
    "",
    "### Triage Decisions"
  ];
  let blocked = false;
  PR.assumptions.forEach(a => {{
    const d = (state.decisions[a.id] || "unreviewed").toUpperCase();
    if (d === "BLOCK") blocked = true;
    const note = state.notes[a.id] ? ` — Note: ${{state.notes[a.id].trim()}}` : "";
    lines.push(`- **[${{d}}]** (${{a.area}}): ${{a.text}}${{note}}`);
  }});
  lines.push("", `**Overall:** ${{blocked ? "REQUEST CHANGES" : "READY / FOLLOW-UPS NOTED"}}`);
  const out = lines.join("\\n");
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(out).then(() => {{
      const b = document.getElementById("copy-verdict");
      b.textContent = "Copied Verdict!";
      setTimeout(() => b.textContent = "Copy Review Verdict", 1600);
    }});
  }} else {{
    prompt("Copy review verdict:", out);
  }}
}});

document.getElementById("reset-btn").addEventListener("click", () => {{
  store.clear();
  state = {{ decisions: {{}}, notes: {{}} }};
  applyTheme(null);
  renderTriage();
}});
</script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js" defer onload="(function(){{ if (!window.mermaid) return; mermaid.initialize({{ startOnLoad: false, theme: document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'neutral' }}); mermaid.render('pr-impact-svg', MERMAID_SRC).then(function(r){{ document.getElementById('mermaid-container').innerHTML = r.svg; }}).catch(function(){{}}); }})()"></script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a single-file Per-PR Interactive Review Surface HTML.")
    parser.add_argument("--repo", default=".", help="Path to repository root (default: .)")
    parser.add_argument("--base", default="main", help="Base git ref (default: main)")
    parser.add_argument("--out", default=".audit/pr-review.html", help="Output HTML file path")
    parser.add_argument("--title", default="", help="Custom review page title")
    parser.add_argument("--safety-fact", default="", help="One load-bearing safety fact from BLAST-RADIUS")
    parser.add_argument("--proof-file", default="", help="Optional path to executed verification output log")
    parser.add_argument("--assumptions-file", default="", help="Optional path to newline-delimited or JSON assumptions file")
    parser.add_argument("--screenshots-dir", default="", help="Optional directory containing Playwright screenshots")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repo path not found: {repo}", file=sys.stderr)
        return 1

    data = collect_pr_data(
        repo=repo,
        base_ref=args.base,
        safety_fact=args.safety_fact,
        proof_file=Path(args.proof_file) if args.proof_file else None,
        assumptions_file=Path(args.assumptions_file) if args.assumptions_file else None,
        screenshots_dir=Path(args.screenshots_dir) if args.screenshots_dir else None,
    )
    title = args.title or f"PR Review: {data['branch']} ({data['repo_name']})"
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = repo / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_html(data, title), encoding="utf-8")
    print(f"Wrote PR Review Surface ({data['totals']['modules']} modules, {data['totals']['files']} files, {data['totals']['new_suppressions']} new suppressions) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
