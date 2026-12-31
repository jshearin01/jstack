---
name: system-atlas
description: >-
  Defeat cognitive debt for humans and give coding agents fast, grounded
  system context across four modes: BRIEF (per-repo Architecture & AI-Native
  Factory Brief at docs/factory-cockpit.html), PR-REVIEW (gitignored per-PR
  interactive review surface at .audit/pr-<slug>-review.html), CONTEXT-MAP
  (human-owned docs/system-context.md + deterministic docs/code-map.md), and
  VISUAL-EXPLAINER (interactive step-through PR/subsystem visual explainer
  using formal-verification scripts/statechart + inline/Pele SVGs included on
  every PR that generates or updates a Factory Cockpit).
---

# System Atlas, Context Maps & Visual Explainers (`system-atlas`)

> **Separate "reading every line of boilerplate" from "owning the mental model."** Never generate shallow folder-count HTML dumps or maintain hand-written file lists that drift out of date. Run [`scripts/gather_facts.py`](scripts/gather_facts.py) for grounded numbers and module maps, pair with concise production facts in `docs/system-context.md`, and author sharp single-HTML briefs and interactive statechart explainers for humans.

HTML outputs (`BRIEF`, `PR-REVIEW`, and `VISUAL-EXPLAINER`) follow [`references/html-design-system.md`](references/html-design-system.md): **single self-contained `.html` file**, opens directly via `file://` with **zero local server**, CDNs allowed (with clean offline fallback), and `localStorage` persistence with a visible **Reset / Clear State** button.

| Mode | Output Artifact | When to Run | Commit to Git? |
|---|---|---|---|
| **`BRIEF`** | `docs/factory-cockpit.html` + `docs/cockpit/pr-notes/*.json` | Repo bootstrap (`Gate 0 Full`), `playbooks/repo-hardening.md`, structural UI changes; regular PRs append 1 conflict-free `docs/cockpit/pr-notes/<slug>.json` baked automatically on trunk by `build_cockpit.py` | Yes (HTML template + append-only JSON notes) |
| **`PR-REVIEW`** | `.audit/pr-<slug>-review.html` | Before opening/merging any non-trivial PR (`playbooks/opening-a-pr.md`, `playbooks/factory-run.md`) to review boundaries, proofs, screenshots, interactive statecharts, and unresolved assumptions | No (gitignored under `.audit/`) |
| **`CONTEXT-MAP`** | `docs/system-context.md` + `docs/code-map.md` | Repo bootstrap (`setup.md`, `repo-hardening.md`) and whenever production scale, worker/replica counts, invariants, or module boundaries change | Yes (keep `system-context.md` human-curated ~60-80 lines; auto-generate `code-map.md`) |
| **`VISUAL-EXPLAINER`** | Unified inside `docs/factory-cockpit.html` or `.audit/explainer-<slug>.html` | Built into the unified Factory Cockpit (single zero-server HTML with zero dual-doc drift) or standalone for complex diff/statechart walkthroughs via `formal-verification` (`scripts/statechart`) | Only inside `docs/factory-cockpit.html`; standalone files stay gitignored under `.audit/` |

---

## Mode 1: BRIEF (Target-Repo Factory Cockpit + Conflict-Free PR Notes)

> **Target-Repo-Only Invariant (Non-Negotiable):** Every diagram, runtime layer, sequence flow, statechart, metric, and module inside `docs/factory-cockpit.html` MUST describe **the target repository's own software system**. **NEVER** copy `jstack`'s own 4-layer skill control plane, 7-stage factory loop, 6 `jstack` playbook sequences, Execution-DAG Gantt simulator, or 23-skill constellation into a consumer repository's cockpit (those views belong exclusively inside `jshearin01/jstack` itself because `jstack` *is* the product in that repo).

1. **For regular PRs (conflict-free fast path):**
   - Append one small JSON note under `docs/cockpit/pr-notes/<NNN>-<slug>.json` (`pr`, `title`, `date`, `strategy`, `changed`, `checks`, `sandbox`, `skills`).
   - Run `python3 -B <path-to-jstack>/skills/system-atlas/scripts/build_cockpit.py --repo .` locally when you want the embedded JSON refreshed immediately, or let post-merge trunk CI (`.github/workflows/refresh-cockpit.yml`) refresh `docs/code-map.md` and `docs/factory-cockpit.html` automatically with zero parallel PR HTML merge conflicts.
2. **When authoring or structurally updating `docs/factory-cockpit.html`:**
   - Run `python3 -B <path-to-jstack>/skills/system-atlas/scripts/gather_facts.py --repo . --mode repo` and read **the target repo's** `docs/system-context.md`, `docs/code-map.md`, `PSP.md` (`docs/psp/`), `verify-<app>/`, entry points, schemas/APIs, CI configs, and recent PR notes.
   - Follow [`references/html-design-system.md`](references/html-design-system.md) and [`references/visual-explainer.md`](references/visual-explainer.md):
     - **Plain English + Interactive `?` Tooltips (Zero Em-Dashes):** Attach hover + mobile-tap `?` tooltips to every metric and concept; avoid em-dashes in UI copy.
     - **Unified Target-Repo 6-Tab Deck + Embedded Live Data (`<script id="jstack-cockpit-data" type="application/json">`):** Slim 30-second health pulse bar + collapsible Latest-PR Command Deck above an always-visible tab bar describing **this repository**:
       1. **`Factory Status`:** Target repo's live metrics (`totalFiles`, `codeFiles`, `modules`, `circularDeps`, `realBypasses`, `prNotes`), target repo's `PSP.md` alignment, Latest PR summary, and PR Notes Ledger.
       2. **`Architecture` (`id="dep-explorer"`):** Sub-pills for **Live Runtime Topology** (this app's actual deployment layers, services, DBs, queues, external APIs + PR delta highlights) and **System Layers & Key End-to-End Sequences** (2–6 concrete request/data/auth/worker flows of *this application*).
       3. **`Flows & State`:** This app's core state machines (compiled via `formal-verification` `scripts/statechart` or extracted from real code transitions) and real data/API/release lifecycles (omit any view that does not apply to this repo).
       4. **`Checks & Lints`:** This repo's CI workflows, test suites, linters, `verify-<app>` feature maps, real linter bypass audit, and interactive Suggested Next Checks with accessible `role="dialog"` plan modals (`localStorage` + Reset).
       5. **`Modules & Infra`:** This repo's interactive module/dependency map (hydrated from `data.modules` & `data.internalEdges`), repo/`infra/cde/` tree, and active specs/tasks.
       6. **`Prototypes`:** Toggleable `<iframe srcdoc>` preview + Download HTML archive for this repo's single-HTML prototypes (omit cleanly when none exist yet).
     - **Omit fabricated data completely:** Map the target repository's actual runtimes honestly.
3. **Verify the HTML:** Confirm `build_cockpit.py --repo . --check` passes, zero inline JavaScript syntax errors, zero em-dashes, zero leaked `jstack` meta-architecture copy in non-`jstack` repos, `design_audit.py --strict` passes, `css-audit.js` reports 0 issues, and desktop (`1280px`) + mobile (`390px`) layouts render cleanly.

---

## Mode 2: PR-REVIEW (Per-PR Interactive Review Surface)

1. **Gather grounded PR diff facts:**
   ```bash
   python3 -B scripts/gather_facts.py --repo . --mode pr --base main
   ```
2. **Author `.audit/pr-<slug>-review.html`** (gitignored) following [`references/html-design-system.md`](references/html-design-system.md) and [`references/visual-explainer.md`](references/visual-explainer.md):
   - **Blast-Radius Safety Fact:** The one load-bearing fact this change is safe because of (from `investigate` `BLAST-RADIUS`: executed proof, never assertions).
   - **Interactive Visual Explainer & Statechart Delta:** Step-through clickable SVG/Mermaid statechart showing touched boundaries, states, guard conditions, and Before/After PR differences (compiled via `formal-verification` `scripts/statechart` whenever `.tla`/`.lean` specs exist, or extracted from real code transitions), plus loud warnings if `gather_facts.py` caught any newly added code suppressions.
   - **Functional Proof & Visual Captures:** Embedded Playwright screenshots (`populated`/`empty`/`loading`/`error`) or executed verification/holdout transcripts.
   - **Interactive Assumption Triage:** Every `Unresolved Assumption` rendered with **`Accept`**, **`Shift Left`**, and **`Block`** buttons + optional notes persisted in `localStorage`, a **Reset / Clear State** button, and a **1-click Copy Review Verdict** button exporting crisp Markdown back to GitHub or the coding agent.

---

## Mode 3: CONTEXT-MAP (Agent Production Context + Auto-Generated Code Map)

Coding agents should not guess user load, production replica counts, or spend 15 grep calls locating entry points. Split agent context into two small, complementary files linked from `AGENTS.md`:

1. **Create or update `docs/system-context.md` (human-owned, ~60-80 lines)** starting from [`templates/system-context-template.md`](templates/system-context-template.md):
   - Capture only facts source code alone cannot reveal: Architecture Stage (0-3), current DAU/MAU, avg/peak RPS, primary DB size, latency and infra budgets, deployed runtime topology with **exact replica/worker counts**, and state/table ownership invariants.
   - Keep it honest: if the repository is a CLI, library, or docs/skills repo with no hosted server, state that explicitly instead of inventing fake traffic.
2. **Regenerate `docs/code-map.md` deterministically (never hand-edit):**
   ```bash
   python3 -B skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap --out docs/code-map.md
   ```
   - Extracts module inventory, entry files, scripts, top exported symbols/HTTP routes, internal `depends_on` / `used_by` edges, external manifests, factory surfaces, and active linter bypasses with zero volatile timestamps so diffs stay clean.
3. **Optional: Add reusable read-only prod telemetry scripts (for live hosted systems):**
   - For repos with production observability (Cloud Monitoring, Prometheus, Datadog, PostHog, BigQuery, or Postgres read replicas), scaffold a reusable read-only CLI script using [`../task-as-code/SKILL.md`](../task-as-code/SKILL.md) and register its commands in Section 4 of `docs/system-context.md`.
   - Enforce three guardrails: **strictly read-only & aggregate-only** (zero PII), **keyless with graceful offline fallback**, and **on-demand stdout by default**.
4. **Link both from `AGENTS.md`** so every agent reads `docs/system-context.md` and `docs/code-map.md` before grepping or editing code.

---

## Mode 4: VISUAL-EXPLAINER (Interactive PR & Statechart Walkthrough)

Built directly into the unified `docs/factory-cockpit.html` (no separate drifting explainer HTML file) and available standalone under `.audit/explainer-<slug>.html` for complex diffs. Follow [`references/visual-explainer.md`](references/visual-explainer.md):

1. **Use `formal-verification` (`scripts/statechart`) when formal models exist:** Compile touched `.tla` or `.lean` files via [`../formal-verification/SKILL.md`](../formal-verification/SKILL.md) (`VISUALIZE` mode) and render clean light/dark SVGs via [`../formal-verification/references/render.md`](../formal-verification/references/render.md).
2. **Extract real code statecharts when no formal model exists:** Map actual states, transitions, guards, error paths, and exact `file:line` references from the diff into a clickable inline `<svg>` with **Before PR / After PR** diff highlights and **Step 1 -> N** progressive walkthrough controls.
3. **Embed or stage cleanly:** Embed inside `docs/factory-cockpit.html` / `.audit/pr-<slug>-review.html` (or save standalone to `.audit/explainer-<slug>.html`, gitignored) with `localStorage` persistence, **Reset / Clear State**, zero em-dashes, and desktop + mobile responsiveness.

---

## Bundled Resources

| Path | Purpose |
|---|---|
| [`scripts/gather_facts.py`](scripts/gather_facts.py) | Read-only Python 3 fact collector (`--mode repo`, `--mode pr`, and `--mode codemap --out docs/code-map.md`) |
| [`scripts/build_cockpit.py`](scripts/build_cockpit.py) | Deterministic JSON builder/injector merging live repo counts + `docs/cockpit/pr-notes/*.json` into `docs/factory-cockpit.html` (`--check` in CI) |
| [`templates/system-context-template.md`](templates/system-context-template.md) | Concise ~60-line template for `docs/system-context.md` |
| [`references/html-design-system.md`](references/html-design-system.md) | Editorial precision HTML/CSS craft bar, Variant B 6-tab spec, and anti-boilerplate checklist |
| [`references/visual-explainer.md`](references/visual-explainer.md) | Interactive PR Visual Explainer & `formal-verification` `scripts/statechart` integration blueprint |
