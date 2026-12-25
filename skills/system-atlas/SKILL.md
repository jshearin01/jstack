---
name: system-atlas
description: >-
  Defeat cognitive debt in AI-built codebases by authoring crisp, editorial-grade
  single-file HTML comprehension briefs grounded in real code, linters, specs,
  and git history (never shallow file-count dumps or empty tables): BRIEF
  (per-repo Architecture & AI-Native Factory Brief at docs/factory-cockpit.html
  showing how the system actually works, real recent PR takeaways, active lints
  and suppressions, honest factory posture, and 2 AM ownership checklists) and
  PR-REVIEW (gitignored per-PR interactive review surface at
  .audit/pr-<slug>-review.html showing touched boundaries, executed proofs,
  visual captures, and Accept/Shift-Left/Block assumption triage).
---

# System Atlas & Editorial Factory Briefs (`system-atlas`)

> **Separate "reading every line of boilerplate" from "owning the mental model."** Never generate shallow folder-count HTML dumps or empty placeholder tables. Read the real code, run [`scripts/gather_facts.py`](scripts/gather_facts.py) for grounded numbers, and author a sharp, human-readable single-HTML brief that a staff engineer actually wants to open.

Both outputs follow [`references/html-design-system.md`](references/html-design-system.md): **single self-contained `.html` file**, opens directly via `file://` with **zero local server**, CDNs allowed (with clean offline fallback), and `localStorage` persistence with a visible **Reset / Clear State** button.

| Mode | Output Artifact | When to Run | Commit to Git? |
|---|---|---|---|
| **`BRIEF`** | `docs/factory-cockpit.html` | Repo onboarding, `playbooks/repo-hardening.md`, and **after meaningful architectural, functional, or guardrail PRs** (skip tiny refactors/typos so diffs stay clean) | Yes (updated only on meaningful changes) |
| **`PR-REVIEW`** | `.audit/pr-<slug>-review.html` | Before opening/merging any non-trivial PR (`playbooks/opening-a-pr.md`, `playbooks/factory-run.md`) to review boundaries, proofs, screenshots, and unresolved assumptions visually | No (gitignored under `.audit/`) |

---

## Mode 1: BRIEF (Agent-Authored Per-Repo Architecture & Factory Brief)

1. **Gather grounded facts first (never guess counts or suppressions):**
   ```bash
   python3 scripts/gather_facts.py --repo . --mode repo
   ```
2. **Read the real system before writing HTML:**
   - Read the entry points, core modules, data/schema models, CI/linter configs, `docs/psp/` (if present), `docs/adr/`, `verify-*/`, and the last 5–10 meaningful commits/PRs.
   - Understand *how* the system works end-to-end, *why* its key boundaries exist, what actually changed recently for users, and what mechanical checks protect it today.
3. **Author or update `docs/factory-cockpit.html`** following [`references/html-design-system.md`](references/html-design-system.md):
   - **Omit empty sections completely:** Never emit placeholder panels like *"No screenshots found"* or *"No formal specs yet."* Every tab and card must carry real signal for *this* repository.
   - **Tab 1 — Separated Systems Architecture Diagrams (Anti-Lumping Rule):**
     - **NEVER lump distinct subsystems or architectures into generic stacked boxes** (e.g., *"Backend Services"* or *"Build & Proof"*). Separate distinct architectural planes into dedicated, focused systems diagrams (with a plane switcher or clear per-plane sections) where **every individual subsystem, internal pipeline, store, and script/service** is drawn as its own box with explicit inputs, outputs, and arrows so the reader can see *what does what where*.
     - Pair with **Key Architectural Trade-offs** (*why* each plane is shaped this way).
   - **Tab 2 — Granular Dependencies & Coupling Breakdown:**
     - **Interactive Subsystem Dependency Graph (SVG / Mermaid):** Render individual subsystems—never lumped groups—filterable by architectural plane. Clicking any node highlights its exact upstream callers and downstream dependencies and opens its inspector card.
     - **Granular Subsystem Inspector:** Shows plain-English responsibility, exact **internal sub-modules / bundled scripts** (from `gather_facts.py`'s `scripts` & `file_edges`), **Depends On (outgoing)**, **Used By (incoming)**, inputs/outputs, and fan-in/fan-out coupling.
     - **File/Playbook-to-Module Routing Matrix & External Dependencies:** Concrete caller-to-target routing table + parsed external manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `*.tf` providers) and circular dependency audit.
   - **Tab 3 — Recent Updates & Why:** Plain-English digest of recent milestones/PRs (*what changed for users/engineers, what was shifted left, what was intentionally cut*) — never a raw `git log` table.
   - **Tab 4 — Guardrails, Lints & AI-Native Factory Posture:** What mechanical checks run today (linters, strict types, CI gates, validators, holdouts), exact surviving lint/type suppressions from `gather_facts.py` (`file:line`), honest **Known Gaps & Next Shift-Left Moves**, and how this repo ties into the `jstack` loop. Never invent fake formulaic percentages.
   - **Tab 5 — Visual/Functional Reality & 2 AM Ownership:** Real UI captures/prototypes or core user workflows (when present) + an interactive **2 AM Cognitive-Ownership Checklist** (saved in `localStorage` with **Reset / Clear State** and light/dark theme toggle) covering the real subsystems an engineer must be able to explain in 60 seconds during an incident.
4. **Verify the HTML:** Confirm zero inline JavaScript syntax errors (`node` `vm.Script` check or headless browser open) and filter all prose through `unslop` (`PROSE` mode).

---

## Mode 2: PR-REVIEW (Per-PR Interactive Review Surface)

1. **Gather grounded PR diff facts:**
   ```bash
   python3 scripts/gather_facts.py --repo . --mode pr --base main
   ```
2. **Author `.audit/pr-<slug>-review.html`** (gitignored) following [`references/html-design-system.md`](references/html-design-system.md):
   - **Blast-Radius Safety Fact:** The one load-bearing fact this change is safe because of (from `investigate` `BLAST-RADIUS` — executed proof, never assertions).
   - **Architecture & Boundary Delta:** Crisp flow/table showing *only* the boundaries, schemas, APIs, or state transitions touched, plus loud warnings if `gather_facts.py` caught any newly added code suppressions.
   - **Functional Proof & Visual Captures:** Embedded Playwright screenshots (`populated`/`empty`/`loading`/`error`) or executed verification/holdout transcripts.
   - **Interactive Assumption Triage:** Every `Unresolved Assumption` rendered with **`Accept`**, **`Shift Left`**, and **`Block`** buttons + optional notes persisted in `localStorage`, a **Reset / Clear State** button, and a **1-click Copy Review Verdict** button exporting crisp Markdown back to GitHub or the coding agent.

---

## Bundled Resources

| Path | Purpose |
|---|---|
| [`scripts/gather_facts.py`](scripts/gather_facts.py) | Read-only Python 3 fact collector (`--mode repo` / `--mode pr`) outputting grounded JSON truth |
| [`references/html-design-system.md`](references/html-design-system.md) | Editorial precision HTML/CSS craft bar, interactivity rules, and anti-boilerplate checklist |
