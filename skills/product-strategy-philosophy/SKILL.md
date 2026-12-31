---
name: product-strategy-philosophy
description: >-
  Full-lifecycle Product Strategy Philosophy (PSP) skill. Use when the user wants
  to create a deeply opinionated Product Strategy Philosophy document or
  repository (North Star, Anti-Goals, Users/JTBD, Even-Over Trade-offs,
  Concrete Taste & Interaction Standards, Triage Rubric, Assumptions Register,
  and Product Decision Records), evolve or audit an existing PSP for platitudes,
  contradictions, or drift, OR apply an existing PSP to triage customer feature
  requests, elevate symptoms to root causes (avoiding bandaids), make In/Out
  decisions, shape designs, or brainstorm aligned roadmap features. Designed so
  coding agents, engineers, and APMs can consume the PSP autonomously.
---

# Product Strategy Philosophy (PSP)

Build, maintain, and apply a **Product Strategy Philosophy (PSP)**: a decision-grade source of truth aligning founders, PMs, engineers, and coding agents on **what the product exists to do, what it refuses to be, how it must feel, and how to turn raw requests into systemic solutions rather than bandaids**.

Operational quality test: **given a tempting, ambiguous customer request, can an engineer, APM, or coding agent read the PSP and make the right In/Out/Reframe call and design trade-off without guessing?**

## Operating Modes (Router)

| Mode | Goal | References & Templates to Load |
|---|---|---|
| **1. `CREATE`** | Author a new modular PSP (`docs/psp/`) or compact single-file `PSP.md` from scratch | [operating-workflows.md](references/operating-workflows.md), [discovery-and-interview.md](references/discovery-and-interview.md), [frameworks-and-taste.md](references/frameworks-and-taste.md), [audit-and-validation.md](references/audit-and-validation.md), [modular-psp-templates.md](assets/modular-psp-templates.md) or [single-file-psp-template.md](assets/single-file-psp-template.md) |
| **2. `APPLY`** | Triage a feature ask, PR/RFC, or brainstorm aligned roadmap features (L0 -> L3, 5-way Verdict) | Target repo `INDEX.md`/`PSP.md`, [operating-workflows.md](references/operating-workflows.md), [triage-and-ideation.md](references/triage-and-ideation.md), [triage-report-template.md](assets/triage-report-template.md) |
| **3. `EVOLVE & AUDIT`** | Record PDRs, update epistemic tags, or audit shipped reality for drift and platitudes | [operating-workflows.md](references/operating-workflows.md), [audit-and-validation.md](references/audit-and-validation.md) |

## Five Non-Negotiable Principles (All Modes)

1. **Act as a Rigorous Sparring Partner:** Reject platitudes using the **Opposite Test** (if no sane company would endorse the opposite, e.g. *"intuitive, reliable"*, kill it) and express priorities as **`[X] even over [Y]`** trade-offs between two good things.
2. **Move Up Levels (Solutions, Not Bandaids):** Run **Abstraction Laddering** on every request before ruling:
   - **L0 (Ask):** Literal solution requested (*"Add CSV export"*).
   - **L1 (Friction):** Workflow pain triggering the ask.
   - **L2 (Core Job):** Underlying functional/emotional/social Job-to-be-Done.
   - **L3 (Systemic Resolution):** Either the systemic capability that removes the whole class of pain, or the Anti-Goal ruling it out.
3. **Epistemic Honesty:** Never present guesses as research. Tag every major claim `[Validated]` (observed evidence), `[Conviction / Bet]` (deliberate binding taste without proof yet), or `[Hypothesis]` (requires discovery), and log unvalidated items in the **Assumptions Register** with falsification signals.
4. **Make Taste Executable:** Replace adjectives (*"delightful"*, *"premium"*) with **"This, Not That"** pairs, Reference/Anti-Reference products, quantified craft bars (latency, step ceilings, empty/error states), and explicit UX Smell Tests that trigger a design stop.
5. **Optimize for Agent & Human Consumability:** Keep `INDEX.md` (or single-file `PSP.md`) concise with a `"Read This File When..."` routing table and link it from `AGENTS.md` so coding agents consult it automatically.

## 5-Way Triage Verdict (`APPLY` Mode)

Every triage decision issues exactly one verdict using [assets/triage-report-template.md](assets/triage-report-template.md):
- `REJECT (Anti-Goal)`
- `REFRAME (Bandaid -> Root Cause)`
- `DEFER (Aligned, Not Now)`
- `ACCEPT & SHAPE (Aligned + Constraints)`
- `NEEDS DISCOVERY (Unvalidated Assumption)`

## Bundled References & Templates (Load on Demand)

- [references/operating-workflows.md](references/operating-workflows.md): Step-by-step summaries for Modes 1 (`CREATE`), 2 (`APPLY`), and 3 (`EVOLVE & AUDIT`).
- [references/discovery-and-interview.md](references/discovery-and-interview.md): Evidence-first discovery checklist, 6-phase sparring interview guide, anti-platitude tactics, and domain probes.
- [references/frameworks-and-taste.md](references/frameworks-and-taste.md): Working Backwards, JTBD & Switching Forces, Even-Over Trade-offs, Abstraction Laddering, Opportunity Solution Trees, and Executable Taste.
- [references/triage-and-ideation.md](references/triage-and-ideation.md): Operational playbook for 5-way verdicts, bandaid detection, roadmap brainstorming, and coding-agent escalation rules.
- [references/audit-and-validation.md](references/audit-and-validation.md): 4-stage validation gate for new PSPs plus Mode 3 PDR governance and codebase drift audits.
- [assets/modular-psp-templates.md](assets/modular-psp-templates.md): Templates for modular `docs/psp/` (`INDEX.md`, `01`-`07`, `PDR-000-template.md`, `AGENTS.md` pointer).
- [assets/single-file-psp-template.md](assets/single-file-psp-template.md): Compact single-file `PSP.md` template.
- [assets/triage-report-template.md](assets/triage-report-template.md): Structured decision memo for triage and root-cause elevation.
