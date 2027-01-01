#!/usr/bin/env python3
"""Deterministic trunk cockpit data builder and injector for system-atlas.

Reads live repo metrics via gather_facts.py and conflict-free append-only PR
notes under docs/cockpit/pr-notes/*.json, then injects the JSON payload into
<script id="jstack-cockpit-data" type="application/json"> inside
docs/factory-cockpit.html (single zero-server file:// surface).

Target application repos receive universal software metrics (modules, internal
edges, files, CI workflows, bypasses, PR notes) with zero jstack-meta fields.
Only the jstack meta-repo itself (detected via skills/jstack-mode/SKILL.md)
adds skill, playbook, and principle counts.

Zero external dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gather_facts

DATA_TAG_RE = re.compile(
    r'(<script\s+id="jstack-cockpit-data"\s+type="application/json">)([\s\S]*?)(</script>)'
)
PYPROJECT_VER_RE = re.compile(r'^\s*version\s*=\s*["\']([^"\']+)["\']', re.M)


def is_jstack_meta_repo(repo: Path) -> bool:
    return (repo / "skills" / "jstack-mode" / "SKILL.md").is_file()


def count_skill_lines(repo: Path) -> dict[str, int]:
    skills_dir = repo / "skills"
    out: dict[str, int] = {}
    if not skills_dir.is_dir():
        return out
    for child in sorted(skills_dir.iterdir()):
        skill_md = child / "SKILL.md"
        if child.is_dir() and skill_md.is_file():
            text = skill_md.read_text(encoding="utf-8", errors="ignore")
            out[child.name] = len(text.splitlines())
    return out


def count_playbooks(repo: Path) -> list[str]:
    pb_dir = repo / "skills" / "jstack-mode" / "playbooks"
    if not pb_dir.is_dir():
        return []
    return sorted(p.name for p in pb_dir.iterdir() if p.is_file() and p.suffix == ".md")


def count_principles(repo: Path) -> int:
    pr_dir = repo / "skills" / "jstack-mode" / "principles"
    if not pr_dir.is_dir():
        return 0
    total = 0
    for p in sorted(pr_dir.iterdir()):
        if p.is_file() and p.suffix == ".md":
            txt = p.read_text(encoding="utf-8", errors="ignore")
            total += len(re.findall(r"^\d+\.\s+\*\*[^*]+\*\*", txt, re.M))
    return total


def read_repo_version(repo: Path) -> str:
    for rel in ("plugin.json", "package.json"):
        manifest = repo / rel
        if manifest.is_file():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                if isinstance(data.get("version"), str) and data["version"].strip():
                    return data["version"].strip()
            except Exception:
                pass
    pyproject = repo / "pyproject.toml"
    if pyproject.is_file():
        m = PYPROJECT_VER_RE.search(pyproject.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1).strip()
    return "0.0.0"


def load_pr_notes(notes_dir: Path, repo: Path) -> list[dict[str, Any]]:
    if not notes_dir.is_dir():
        return []
    notes: list[dict[str, Any]] = []
    for p in sorted(notes_dir.glob("*.json"), reverse=True):
        raw = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError(f"PR note must be a JSON object: {p}")
        raw_copy = dict(raw)
        raw_copy["file"] = p.relative_to(repo).as_posix()
        notes.append(raw_copy)
    return notes


def build_payload(repo: Path, notes_dir: Path) -> dict[str, Any]:
    facts = gather_facts.gather_repo_facts(repo, max_modules=40, skip_ephemeral=True)
    pr_notes = load_pr_notes(notes_dir, repo)

    real_bypasses = facts.get("suppressions", [])
    proof_marker = "@" + "ts-expect-error"
    intentional_count = 0
    for ts_file in repo.rglob("*.compile.ts"):
        if "node_modules" in ts_file.parts or ".git" in ts_file.parts:
            continue
        txt = ts_file.read_text(encoding="utf-8", errors="ignore")
        intentional_count += txt.lower().count(proof_marker)

    code_by_ext = facts.get("code_by_ext", {})
    code_files_count = sum(v for v in code_by_ext.values() if isinstance(v, int)) if isinstance(code_by_ext, dict) else 0
    modules = facts.get("modules", [])
    internal_edges = facts.get("internal_edges", [])
    circular_deps = facts.get("circular_dependencies", [])
    external_deps = facts.get("external_dependencies", [])
    ci_workflows = facts.get("ci_workflows", [])

    meta = is_jstack_meta_repo(repo)
    counts: dict[str, int] = {
        "totalFiles": facts.get("total_files", 0),
        "codeFiles": code_files_count,
        "modules": len(modules),
        "circularDeps": len(circular_deps),
        "externalDeps": len(external_deps),
        "ciWorkflows": len(ci_workflows),
        "realBypasses": len(real_bypasses),
        "intentionalProofs": intentional_count,
        "prNotes": len(pr_notes),
    }

    payload: dict[str, Any] = {
        "repo": repo.name,
        "repoKind": "jstack-meta" if meta else "application",
        "version": read_repo_version(repo),
        "counts": counts,
        "modules": [
            {
                "name": m.get("name", ""),
                "files": m.get("files", 0),
                "codeFiles": m.get("code_files", 0),
                "loc": m.get("loc", 0),
                "entryFiles": m.get("entry_files", [])[:4],
                "keySymbols": m.get("key_symbols", [])[:6],
            }
            for m in modules[:25]
        ],
        "internalEdges": internal_edges[:40],
        "ciWorkflows": ci_workflows,
        "prNotes": pr_notes,
    }

    if meta:
        skill_lines = count_skill_lines(repo)
        playbooks = count_playbooks(repo)
        principles = count_principles(repo)
        counts["skills"] = len(skill_lines)
        counts["playbooks"] = len(playbooks)
        counts["principles"] = principles
        payload["skillLines"] = skill_lines
        payload["playbooks"] = playbooks

    return payload


def inject_payload(html: str, payload: dict[str, Any]) -> str:
    serialized = json.dumps(payload, indent=2, ensure_ascii=False)
    serialized = serialized.replace("</", "<\\/")
    if not DATA_TAG_RE.search(html):
        raise ValueError('Target HTML is missing <script id="jstack-cockpit-data" type="application/json">...</script>')
    return DATA_TAG_RE.sub(lambda m: f"{m.group(1)}\n{serialized}\n{m.group(3)}", html, count=1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Embed deterministic repo facts and append-only PR notes into docs/factory-cockpit.html."
    )
    parser.add_argument("--repo", default=".", help="Repository root (default: .)")
    parser.add_argument("--cockpit", default="docs/factory-cockpit.html", help="Cockpit HTML path relative to repo")
    parser.add_argument("--notes-dir", default="docs/cockpit/pr-notes", help="Append-only PR notes dir relative to repo")
    parser.add_argument("--check", action="store_true", help="Exit 1 if embedded JSON is out of sync without writing")
    parser.add_argument("--print-json", action="store_true", help="Print generated JSON payload to stdout")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    cockpit_path = (repo / args.cockpit).resolve()
    notes_dir = (repo / args.notes_dir).resolve()

    payload = build_payload(repo, notes_dir)
    if args.print_json:
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
        return 0

    if not cockpit_path.is_file():
        print(f"Error: cockpit HTML not found: {cockpit_path}", file=sys.stderr)
        return 1

    original = cockpit_path.read_text(encoding="utf-8")
    updated = inject_payload(original, payload)
    counts = payload["counts"]

    if args.check:
        if original != updated:
            print(
                f"FAIL: {cockpit_path.relative_to(repo)} embedded cockpit JSON is stale. "
                f"Run: python3 -B skills/system-atlas/scripts/build_cockpit.py --repo .",
                file=sys.stderr,
            )
            return 1
        if payload["repoKind"] == "jstack-meta":
            summary = (
                f"{counts['skills']} skills, {counts['playbooks']} playbooks, "
                f"{counts['principles']} principles, {counts['prNotes']} PR notes"
            )
        else:
            summary = (
                f"{counts['modules']} modules, {counts['codeFiles']} code files, "
                f"{counts['realBypasses']} real bypasses, {counts['prNotes']} PR notes"
            )
        print(f"PASS: {cockpit_path.relative_to(repo)} synced ({summary}).")
        return 0

    if original != updated:
        gather_facts.write_text_atomic(cockpit_path, updated)
        print(f"UPDATED: {cockpit_path.relative_to(repo)} ({counts['prNotes']} PR notes embedded).")
    else:
        print(f"UNCHANGED: {cockpit_path.relative_to(repo)} already in sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
