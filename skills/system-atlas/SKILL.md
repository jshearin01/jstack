---
name: system-atlas
description: >-
  Generate and continuously update per-repo, zero-server interactive HTML
  comprehension dashboards directly from live code, git history, lint configs,
  specs, and `.jstack/factory-metrics.json`: COCKPIT (per-repo AI-Native
  Factory Cockpit at docs/factory-cockpit.html updated on every PR showing team
  L1-L5 AI-native maturity, the 8-stage jstack factory loop, recent PR/commit
  updates, live AST/import architecture map, active linters and suppressions,
  visual/functional reality, and 2 AM ownership + Shift-Left/Tech-Credit/Repo-Eval
  trackers) and PR-REVIEW (per-PR interactive review surface at
  .audit/pr-<slug>-review.html replacing line-by-line diff review).
---

# System Atlas & Per-Repo Factory Cockpit (`system-atlas`)

> **Separate "reading every line of boilerplate" from "owning the mental model."** Keep every engineer and stakeholder continuously informed of how well the team is operating as an AI-native software factory, what recently shipped, how the architecture and lints look right now, and how it all ties together with `jstack`.

`system-atlas` turns any repository into a self-updating, **zero-server single-HTML dashboard** (`file://`, CDNs allowed for Mermaid rendering with offline fallback, `localStorage` persistence + **Export `factory-metrics.json`** + **Reset / Clear State**).

| Mode | Output Artifact | When to Run | Generator / Template |
|---|---|---|---|
| **`COCKPIT`** | `docs/factory-cockpit.html` + `.jstack/factory-metrics.json` | Repo bootstrap, `playbooks/repo-hardening.md`, and **refreshed automatically on every PR** (`playbooks/opening-a-pr.md` & `playbooks/factory-run.md`) | [`scripts/generate_cockpit.py`](scripts/generate_cockpit.py) + [`assets/factory-metrics.template.json`](assets/factory-metrics.template.json) |
| **`PR-REVIEW`** | `.audit/pr-<slug>-review.html` (gitignored) | Before opening/merging any non-trivial PR to review architecture delta, lint suppressions, proofs, screenshots, and unresolved assumptions visually | [`scripts/generate_pr_review.py`](scripts/generate_pr_review.py) |

---

## Mode 1: COCKPIT (Per-Repo AI-Native Factory Cockpit — Updated Every PR)

### 1. Initialize Once Per Repo (if `.jstack/factory-metrics.json` does not exist)
Copy [`assets/factory-metrics.template.json`](assets/factory-metrics.template.json) to `.jstack/factory-metrics.json` and fill in `project_name` and `team_name`.

### 2. Update Metrics & Regenerate on Every PR
Before opening a PR (or at the end of a `factory-run.md` / `repo-hardening.md` cycle):
1. Append the PR summary to `recent_prs` in `.jstack/factory-metrics.json` (plus any new `shift_left_log` check, `tech_credit` deferral, or `repo_evals` score earned on this branch).
2. Regenerate the single-file dashboard directly from live repo truth:
   ```bash
   python3 scripts/generate_cockpit.py \
     --repo . \
     --out docs/factory-cockpit.html
   ```
   Optional flags:
   - `--metrics <path>` — custom path to `factory-metrics.json` (default: `.jstack/factory-metrics.json`).
   - `--screenshots-dir <path>` — extra Playwright UI screenshot directory to embed in Tab 4.
   - `--max-modules <N>` — cap graphed module nodes (default `32`).

### What the 5 Tabs Show at a Glance
1. **Factory Score & `jstack` Loop:** Live **L1–L5 AI-Native Factory Maturity** score computed from real repo artifacts + all **8 stages of the `jstack` loop** (`PSP → Triage/Prototypes → Specs & Holdouts → Architecture & Lints → Ephemeral CDE → Deterministic Verification → Visual PR/Cockpit Loop → Shift-Left Compounding`) marked `ACTIVE`, `PARTIAL`, or `MISSING` with a 1-click **Copy Next Prompt** button to close every gap, plus the **7-Layer Deterministic Verification Stack** scorecard.
2. **Recent Updates & PRs:** Recent PR highlights (with holdout pass rates and `.audit/pr-*-review.html` links), recent git commits, and PSP/ADR/PDR/TSV decision trails.
3. **Architecture & Lints:** Real AST/import dependency graph (Mermaid CDN + offline fallback), interactive bounded-module explorer, detected linter/typecheck/CI configs, and every surviving lint/type suppression (`file:line`) ready to shift left.
4. **Visual & Functional Reality:** `feature_list.json` vertical-slice pass status, `verify-*/features/` user-POV maps, `scenarios/` holdout specs, `*.tla`/`*.lean` statecharts, and Visual Gallery (Playwright screenshots + single-HTML prototypes).
5. **Team Habits & 2 AM Ownership:** Interactive **2 AM Incident Readiness Checklist** per subsystem (`localStorage`), plus live-editable **Shift-Left Log**, **Tech Credit Ledger**, and **Repo Eval Leaderboard** seeded from `.jstack/factory-metrics.json` with **Export `factory-metrics.json`** and **Reset / Clear State**.

---

## Mode 2: PR-REVIEW (Per-PR Interactive Review Surface)

Replace line-by-line boilerplate diff skimming with a focused review surface for any non-trivial PR:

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

Open `.audit/pr-review.html` directly via `file://`, inspect touched module boundaries, new code-file suppressions, screenshots, and executed proofs, triage each assumption with **`Accept` / `Shift Left` / `Block`** (`localStorage` + Reset/Clear), and click **Copy Review Verdict** to paste back into GitHub or your agent.

---

## Bundled Scripts & Templates

| Path | Purpose |
|---|---|
| [`scripts/generate_cockpit.py`](scripts/generate_cockpit.py) | Zero-dependency Python 3 generator building the per-repo `docs/factory-cockpit.html` dashboard |
| [`scripts/generate_pr_review.py`](scripts/generate_pr_review.py) | Zero-dependency Python 3 generator building the per-PR `.audit/pr-<slug>-review.html` review surface |
| [`assets/factory-metrics.template.json`](assets/factory-metrics.template.json) | Seed template copied to `.jstack/factory-metrics.json` in each repo and updated on every PR |
