---
name: system-atlas
description: >-
  Eliminate cognitive debt in AI-built codebases by generating two single-file,
  zero-server interactive HTML comprehension surfaces directly from real repo
  truth: ATLAS (Living System Atlas at docs/atlas/index.html showing real
  AST/import architecture maps, functional flows and statecharts, visual UI
  galleries, PSP/PRD/ADR/TSV decision lineage, and a 7-layer verification health
  scorecard with Cognitive-Ownership checklists) and PR-REVIEW (Per-PR
  interactive review surface at .audit/pr-<slug>-review.html replacing
  line-by-line boilerplate diff review with architecture deltas, live proofs,
  visual captures, and Accept/Shift-Left/Block assumption triage).
---

# System Atlas & Review Surfaces (`system-atlas`)

> **Separate "reading every line of boilerplate" from "owning the mental model."** Never merge a subsystem no human can explain during a 2 AM incident.

When coding agents write most of the code, hand-maintained markdown architecture docs drift and line-by-line GitHub diff review stops scaling. `system-atlas` generates **single self-contained `.html` comprehension surfaces** straight from live code, git diffs, specs, tests, and screenshots — openable directly in any browser (`file://`) with **zero local server**, CDNs allowed, and `localStorage` state persistence + **Reset / Clear State** controls.

| Mode | Output Artifact | When to Use | Bundled Generator |
|---|---|---|---|
| **`ATLAS`** | `docs/atlas/index.html` (or custom path) | Onboarding, after major milestones, during `playbooks/repo-hardening.md`, or at the end of `playbooks/factory-run.md` | [`scripts/generate_atlas.py`](scripts/generate_atlas.py) |
| **`PR-REVIEW`** | `.audit/pr-<slug>-review.html` (gitignored) | Non-trivial PRs (`playbooks/opening-a-pr.md`) to review architecture delta, proofs, screenshots, and unresolved assumptions visually | [`scripts/generate_pr_review.py`](scripts/generate_pr_review.py) |

---

## Mode 1: ATLAS (Living System Atlas)

Generate a 5-tab interactive dashboard directly from real repository truth (zero hand-drawn fiction):

1. **Run the generator script:**
   ```bash
   python3 scripts/generate_atlas.py \
     --repo . \
     --out docs/atlas/index.html \
     --title "<Project Name> — Living System Atlas"
   ```
   Optional flags:
   - `--screenshots-dir <path>` — additional directory of Playwright screenshots / UI captures to include in the Visual Gallery.
   - `--max-modules <N>` — cap graphed module nodes (default `32`, sorted by file count and coupling).
2. **Enrich with behavioral truth (when gaps appear):**
   - If the **Architecture Map** shows tangled cross-boundary imports, flag them for `architect` (`MICRO`) or `compound` (`CORRECT` import-boundary lint).
   - If **Functional Flows** is empty, run `verify` (`CREATE-HARNESS`) to create `verify-<app>/features/` and `scenarios/`.
   - If **Visual Gallery** has no captures for a UI app, capture desktop/mobile screenshots of `populated`, `empty`, `loading`, and `error` states during `verify-<app>` and rerun `generate_atlas.py`.
   - If **7-Layer Health** flags lint/type suppressions (`@ts-ignore`, `eslint-disable`, `# type: ignore`, `noqa`) or bloated `AGENTS.md`, route straight to `playbooks/repo-hardening.md` or `compound` (`PRUNE-PROSE`).
3. **Apply the 2 AM Incident Rule:**
   - Open `docs/atlas/index.html` in a browser (`file://`).
   - Use Tab 5's **Cognitive-Ownership Checklist** (saved in `localStorage` with Reset/Clear) to tick off each subsystem only after you can explain its data flow, boundaries, failure modes, and rollback path in 60 seconds. For any opaque module, run `investigate` (`TEACH` mode) to walk it progressively.

### What the 5 Tabs Show
1. **Architecture Map:** Real module/package dependency graph extracted from imports/links across Python, JS/TS, Go, Rust, and Markdown; click any module to inspect its files, incoming/outgoing edges, and lint suppressions.
2. **Functional Flows & Statecharts:** Discovered `verify-*/features/` user-POV maps, `scenarios/` holdout specs, `feature_list.json` pass rates, and `*.tla` / `*.lean` formal specs.
3. **Visual Gallery:** Discovered UI screenshots, Playwright captures, and single-HTML prototypes (`prototypes/*.html`).
4. **Why & Lineage Trail:** Linked index of `docs/psp/`, `docs/adr/`, `docs/specs/`, `decisions.tsv` / `.audit/*.tsv` trails, and recent git history.
5. **7-Layer Verification Health:** Concrete scorecard across Codebase Shape, Static Analysis (exact suppression count + `file:line`), Behavioral Tests, Formal Methods, Runtime/CDE Sandbox, Feedback Loops, and `AGENTS.md` prose budget — plus your interactive **2 AM Cognitive-Ownership Checklist**.

---

## Mode 2: PR-REVIEW (Per-PR Interactive Review Surface)

Replace line-by-line boilerplate diff skimming with a focused review surface for any non-trivial PR:

1. **Run the generator script against the PR branch:**
   ```bash
   python3 scripts/generate_pr_review.py \
     --repo . \
     --base main \
     --out .audit/pr-review.html \
     --title "PR Review: <short title>" \
     --safety-fact "One load-bearing fact this change is safe because of (from investigate BLAST-RADIUS)" \
     --proof-file .audit/verification.log \
     --assumptions-file .audit/assumptions.txt \
     --screenshots-dir .audit/screenshots
   ```
   *(All enrichment flags `--safety-fact`, `--proof-file`, `--assumptions-file`, `--screenshots-dir` are optional; the script automatically extracts the git diff, touched modules, commit list, newly added lint/type suppressions, and any `Unresolved Assumptions` found in PR/spec metadata.)*
2. **Review visually & export verdict:**
   - Open `.audit/pr-review.html` directly in your browser (`file://`).
   - Inspect **Architecture Delta** (which modules/boundaries changed + new suppressions highlighted red), **Functional Proof & Screenshots**, and **Unresolved Assumptions**.
   - Triage each assumption or risk card with **`Accept`**, **`Shift Left`** (convert into lint/type/test via `compound` `SHIFT-LEFT`), or **`Block`** + optional notes (persisted to `localStorage` with a **Reset / Clear State** button).
   - Click **Copy Review Verdict** to copy a structured Markdown review summary ready for GitHub or your coding agent.

---

## Bundled Scripts

| Script | Purpose |
|---|---|
| [`scripts/generate_atlas.py`](scripts/generate_atlas.py) | Zero-dependency Python 3 generator producing a single self-contained `docs/atlas/index.html` Living System Atlas |
| [`scripts/generate_pr_review.py`](scripts/generate_pr_review.py) | Zero-dependency Python 3 generator producing a single self-contained `.audit/pr-<slug>-review.html` interactive PR review surface |
