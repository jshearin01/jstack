# Product Strategy Philosophy: Operating Workflows (CREATE, APPLY, EVOLVE)

Detailed mode workflows extracted from `../SKILL.md`.

## Mode 1: CREATE Workflow

Follow [discovery-and-interview.md](discovery-and-interview.md) in sequence:

1. **Context & Structure Alignment**
   - Determine target location (inside an existing product repo like `docs/psp/`, or a dedicated PSP repository) and format:
     - **Modular Directory (Default):** `INDEX.md`, `01-north-star.md` through `07-assumptions-register.md`, plus `decisions/PDR-000-template.md` and initial PDRs.
     - **Single-File (`PSP.md`):** For early-stage or tightly scoped products, preserving all pillars, a Quick-Ref header, and a Precedents table.
   - Identify product domain (B2B SaaS, Dev Tools/Infra, Consumer/High-Craft, AI-Native, or Hybrid) to select adaptive interview probes.
2. **Evidence-First Discovery (Before Asking What Already Exists)**
   - Inspect available workspace files (codebase, README, docs, architecture, issue backlogs).
   - Ingest any user-provided feedback (support tickets, interview notes, feature request lists, PRDs).
   - Optionally research competitors and category norms to clarify deliberate differentiation vs. table stakes.
   - Present a crisp **Discovery Brief** summarizing what you observed, what looks contradictory, and where the biggest gaps are.
3. **Phased Sparring Interview (6 Focused Rounds)**
   - Never dump all questions at once. Conduct focused phases (see [discovery-and-interview.md](discovery-and-interview.md)), synthesizing after each round and pushing back on platitudes or dodged trade-offs:
     1. North Star, Working Backwards & Moment of Magic
     2. Deep User Dossier (Personas, Anti-Personas, JTBD, Workarounds, Pains, Aspirations)
     3. Anti-Goals, Guardrails & Temptation Traps
     4. Even-Over Trade-Offs & Root-Cause Philosophy
     5. Concrete Taste, Interaction Bars & Smell Tests
     6. Decision Precedents (Real Past Yes/No/Reframe Calls) & Triage Rules
4. **Draft the PSP Artifacts**
   - Generate files from [../assets/modular-psp-templates.md](../assets/modular-psp-templates.md) (or [../assets/single-file-psp-template.md](../assets/single-file-psp-template.md)).
   - Populate epistemic tags (`[Validated]`, `[Conviction / Bet]`, `[Hypothesis]`) and the Assumptions Register.
   - Seed 3-5 real Product Decision Records (`decisions/PDR-001-...`) from the user's actual history.
5. **Mandatory 4-Stage Validation & Calibration**
   - Execute every stage in [audit-and-validation.md](audit-and-validation.md):
     1. **Platitude & Contradiction Audit**
     2. **Precedent Calibration (PDR Check)**
     3. **Trap Feature Stress-Test** (3-5 realistic, tempting borderline asks)
     4. **Cold-Read Agent/APM Handoff Simulation**
   - Patch every ambiguity exposed during stress-testing before finalizing.

---

## Mode 2: APPLY Workflow (Triage, Elevation & Ideation)

Follow [triage-and-ideation.md](triage-and-ideation.md) whenever evaluating a request, reviewing a design/PR, or brainstorming roadmap items:

1. **Load Context Selectively:** Read `INDEX.md` (or `PSP.md`) first, then load only the PSP files relevant to the task (typically Anti-Goals, Users/JTBD, Principles/Trade-offs, Taste, and related PDRs).
2. **Ladder Up the Problem:** Deconstruct the request from Level 0 (Ask) to Level 3 (Systemic Resolution) using Opportunity-before-Solution discipline.
3. **Run Boundary & Taste Checks:** Check Anti-Goals, Anti-Personas, Even-Over trade-offs, existing PDR precedents, and UX Smell Tests.
4. **Issue a Crisp 5-Way Verdict** (using [../assets/triage-report-template.md](../assets/triage-report-template.md)):
   - `REJECT (Anti-Goal)`
   - `REFRAME (Bandaid -> Root Cause)`
   - `DEFER (Aligned, Not Now)`
   - `ACCEPT & SHAPE (Aligned + Constraints)`
   - `NEEDS DISCOVERY (Unvalidated Assumption)`
5. **Deliver Actionable Engineering/Design Guidance:** Include higher-leverage alternatives, concrete Taste/Interaction guardrails, explicit Out-of-Scope boundaries, and whether this decision should be immortalized as a new PDR.

---

## Mode 3: EVOLVE & AUDIT Workflow

Follow [audit-and-validation.md](audit-and-validation.md) when maintaining an existing PSP:

- **Record a New PDR:** Whenever a non-obvious In/Out/Reframe call is made, append a `PDR-NNN` so future agents inherit the precedent.
- **Update Epistemic Tags:** Promote `[Hypothesis]` -> `[Validated]` (or mark `[Invalidated]` and trigger strategic review of dependent sections).
- **Quarterly / Milestone Drift Audit:** Compare the PSP against recent commits, shipped features, open issues, and customer complaints to surface silent scope creep, bandaid accumulation, or outdated convictions.
