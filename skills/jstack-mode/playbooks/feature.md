# Playbook: Feature

**You own the design, strategy alignment, and proof. Delegate implementation where separation adds rigor. Stay in the lead.**

1. **PSP-First Gate (Automatic when `docs/psp/` or `PSP.md` exists):** Read `docs/psp/INDEX.md` (or `PSP.md`) first. Check that the feature does not violate an Anti-Goal, Anti-Persona, Even-Over trade-off, or UX Smell Test. If it looks like a Level 0 bandaid or crosses a boundary, pause and run `playbooks/product-triage.md` before writing code.
2. **Trace & Architect:** Trace every affected subsystem. Run `../../architect/SKILL.md` (`MICRO` for module boundaries/data shape; `SYSTEM` + ADR for Type 1 decisions). If a vertical-slice spec (`docs/specs/<slug>-prd.md` + `feature_list.json`) does not exist for non-trivial work, draft or confirm acceptance criteria and explicit exclusions first (`spec-prd`).
3. **Throughput Checkpoint (4 required task items — keep `n/a: <reason>` rather than dropping):**
   - **Blocking first steps:** Gates, schemas, or migrations required before fan-out.
   - **Independent workstreams:** Disjoint files/services/layers that parallelize cleanly.
   - **Shared mutable state:** Eliminate sharing first (`separate-before-serializing-shared-state`); serialize only for true invariants.
   - **Smallest safe decomposition:** If one worker is best, state why.
4. **Build (Delegated or Arena):**
   - Delegate code-writing to a fresh `jstack-agent` (configured `frontier-deep` tier) with exact file paths, named domain structure (`model-the-domain`), explicit exclusions, and success criteria.
   - When multiple valid shapes exist (abstraction, error model, interaction), use `../../orchestrate/SKILL.md` (`ARENA` mode) so candidates surface alternatives and a cross-vendor judge guards the pick.
   - For UI work, apply `../../ux-design/SKILL.md` (realistic domain data, all interactive/empty/error/loading states, WCAG 2.2 AA; run `design_audit.py --strict`).
   - Update `feature_list.json` (`passes: true`) **only** after each requirement's verification command exits `0`.
5. **Quality, Security & Live Verification:**
   - Run `../../unslop/SKILL.md` (`CODE` + `UI` + `NO-COMMENTS`).
   - If touching auth, permissions, external input, secrets, infra, AI/MCP, or payments, run `../../security-auditor/SKILL.md` on the diff.
   - Verify on the **real surface** (`verify` harness, `cloud-dev-env` `env-ctl`, or Holdout Scenarios). `"Inconclusive"` or wrong-surface checks are never passes.
6. **Sequence Commits & Interrogate Contested Work:** Rebase into small, independently verifiable commits (`sequence-verifiable-units`). If the design or diff is contested or high-risk, run `../../orchestrate/SKILL.md` (`INTERROGATE` mode).
7. **Run `playbooks/opening-a-pr.md`.**

**Reply:** What you built, PSP/architecture choices and why, throughput checkpoint, verification receipts, and open decisions (use tables for alternatives).
