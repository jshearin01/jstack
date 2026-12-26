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
   - **Plain English + Interactive `?` Tooltips (Zero Jargon, Zero Em-Dashes):** Never use cryptic internal buzzwords without plain labels (use *Automated Checks*, *Hidden E2E Checks*, *Linter Bypasses*, *Review-to-Lint Rate*, *Cloud Test Sandboxes*, *Planned Task Specs*). Attach hover + mobile-tap `?` tooltips to every metric and concept, and avoid em-dashes (`—`) in UI copy.
   - **V3 PR Command Deck + Equal-Flex 5-Tab Bar:** Pin a slim 30-second health bar at the top plus a collapsible Latest-PR Command Deck above an always-visible 5-tab bar (desktop + mobile, zero hidden horizontal scrolling):
     1. **`Factory Status`:** 4 SVG trend sparklines across recent PRs, Product Strategy (`PSP.md`) alignment check, Latest PR summary, and PR-by-PR history table.
     2. **`Architecture` (`id="dep-explorer"`):** Pinned Big-Picture System Topology minimap + 100%-width pan/zoom inline `<svg>` stage showing **real infrastructure shapes and protocols** (Browser SPA chrome, Cloud Run / App Container boxes, Pub/Sub / Queue stadiums, Database / Storage cylinders, External HTTPS dashed boundaries, or honest CLI/ADE equivalents for non-server repos) with PR change highlights and automatic vertical mobile layout (`<= 640px`).
     3. **`Checks & Lints`:** Recently added automated checks, past bugs converted into permanent lints/tests, and an interactive triage queue for suggested next checks to automate (`localStorage` + Reset).
     4. **`Infra & Tasks`:** Cloud Test Sandbox (`infra/cde/` or repo automation) file tree, Planned Task Specs outline, and active repo skills/playbooks usage.
     5. **`Prototypes`:** Hybrid preview embedding the latest single-HTML prototype in a toggleable `<iframe srcdoc>` plus Download HTML links for recent mockups.
   - **Omit fabricated data completely:** Never invent fake Cloud Run services, synthetic readiness scores, or empty placeholder boxes. Map the repository's actual runtimes honestly.
4. **Verify the HTML:** Confirm zero inline JavaScript syntax errors (`node` `vm.Script` check), zero em-dashes in rendered UI copy, pass `design_audit.py --strict` and `css-audit.js`, and test both desktop (`1280px`) and mobile (`390px`) layouts.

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
