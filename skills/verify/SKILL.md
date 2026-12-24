---
name: verify
description: >-
  End-to-end verification, testing, and empirical proof skill with five modes:
  CREATE-HARNESS (generate a project-local verify-<app> skill and user-POV
  feature map for any language or platform), MAINTAIN-HARNESS (anti-drift audit
  and live re-verification of an existing verify-<app> skill), TDD (pragmatic
  bug-fix TDD plus property-based and mutation testing), BENCHMARK (7-question
  scientific vetting of any measured speedup, latency, or eval number), and
  HOLDOUT-SCENARIOS (independent behavioral scenario evaluation against the
  running app or Digital Twins outside the implementing agent's context).
---

# Verify (`verify`)

Compilation, typechecks, lint, and self-reports are never proof that software works. Use the matching mode to prove real observable behavior:

| Mode | When to Use |
|---|---|
| **`CREATE-HARNESS`** | Repo has no scripted way for agents to drive the real app and capture proof |
| **`MAINTAIN-HARNESS`** | Existing `verify-<app>` skill or feature map has drifted from the app |
| **`TDD`** | Fixing a bug or hardening critical invariants with behavior-focused tests |
| **`BENCHMARK`** | Vetting any measured speedup, regression, throughput, latency, or eval number |
| **`HOLDOUT-SCENARIOS`** | Evaluating a built feature/slice independently against holdout user stories (`scenarios/`) |

---

## Mode 1: CREATE-HARNESS (Generate Project-Local `verify-<app>`)

Generate a self-contained project-local skill at `.agents/skills/verify-<app>/` (or the repo's configured skill path — see `docs/harness/`) that cold-start agents can run mid-task.

### 1. Interview the Repo, Not the User
Answer from the codebase first; ask the user only what cannot be observed:
- **Surface:** Web UI, CLI/TUI, API/service, desktop, mobile, or library.
- **Run:** Exact documented dev command, ports, env vars, DB migrations, seed data, auth. Fix broken startup first — never write a harness against a broken base.
- **Drive:** Prefer existing harnesses first (Playwright, Cypress, expect/PTY, `curl`, API tests). Otherwise pick a portable recipe: Playwright/CDP for web/Electron, `tmux`/PTY for CLI/TUI, HTTP client for APIs.
- **Observe:** Screenshots, terminal transcripts, HTTP payloads, DB state, logs, exit codes.
- **Isolate:** Can two instances run side by side (ports, data dirs, profiles)? If not, state the refusal rule explicitly so agents never corrupt a shared session.

### 2. Generate `verify-<app>/SKILL.md`
Include valid YAML frontmatter (`name: verify-<app>`) and six grounded sections (zero placeholders):
- **Launch:** Exact startup command from an empty data dir (including migrations & seed data), real usability readiness check (not just port open), and teardown.
- **Doctor:** One read-only health check answering *"is this instance worth driving?"* (process alive, right build/version, port owned by us, auth/seed valid).
- **Drive:** Real selectors/commands from this repo (prefer ARIA roles/labels, `data-testid`, route paths, or CLI flags over fragile coordinates).
- **Evidence:** What artifacts prove behavior and where they are saved. Exercise real user paths (never test-only internal setters), verify side effects (DB rows, files, events) alongside visible output, and verify what any `--dry-run` actually skips.
- **Cleanup:** Tear down only processes/instances you started (never `killall` by generic process name). **Proof artifacts MUST survive cleanup.**
- **Helpers:** Make bundled scripts executable and show exact invocations.

### 3. Seed the User-POV Feature Map
Create `verify-<app>/features/README.md` plus 3–5 core feature files modeled on [`references/feature-map-example/`](references/feature-map-example/). Every feature file uses four H2 headings:
`Sub-features` · `How to get to it (user POV)` · `Driving it with <harness>` · `Gotchas`.
Never weaken a journey when seed data lacks a precondition — report the failure and record it in `Gotchas`.

### 4. Prove the Generated Harness End-to-End
Run it cold once: **Launch → Doctor → Drive 1 mapped feature → Capture evidence → Cleanup → Confirm evidence survived cleanup**. Fix every failure and clean up after failed attempts. If proven in a stand-in environment (container vs. fresh VM), list every unverified setup gap explicitly.

---

## Mode 2: MAINTAIN-HARNESS (Anti-Drift Upkeep)

Keep an existing `verify-<app>` skill honest without editing product code (edit scope is strictly the `verify-<app>` directory).

1. **Locate & check index hygiene:** Confirm `features/README.md` matches actual feature files.
2. **Source wave (parallel read-only):** Fan out read-only subagents (1 per feature file) to trace current source entry points, flag drift, and propose 1 concrete live recipe. Also sweep recent git churn for unmapped user-facing surfaces.
3. **Single live pass (coordinator-owned):** Run Launch → Doctor → drive every affected feature serially (or per-session per Launch rules) → verify proof survives cleanup with zero leaked processes/ports. Mark genuinely unreachable features `verified-unreachable` with exact missing prereqs.
4. **Triage & emit outcome:** Separate doc drift (fix in PR), harness gap (fix or report), and real product bugs (report separately; never fix product code in the upkeep PR). Report outcome: `clean` (no PR), `changed` (1 PR), or `blocked`.

---

## Mode 3: TDD (Pragmatic Bug-Fix & Invariant Testing)

Prefer **no new test over a fragile/implementation-coupled test**.

1. Understand the bug or invariant and find the narrowest existing test file.
2. Write a **behavior-focused** failing test (asserting observables users/callers see — passes the two-mutation test: breaks when behavior breaks, survives internal refactors).
3. Run the test and confirm it fails for the **exact intended reason**.
4. Implement the smallest root-cause fix (`fix-root-causes`).
5. Rerun and report concrete before/after output.
6. **Hardening critical logic (parsers, state machines, auth, billing, concurrency):** Pair unit tests with **property-based testing** (`Hypothesis` for Python, `fast-check` for JS/TS) and periodic **mutation testing** (`mutmut`, `Stryker`) to confirm tests fail when logic is perturbed.
7. If a unit test requires brittle mocking or heavy infra, skip forcing a bad test and prove the fix via a targeted repro script or `verify-<app>` live run.

---

## Mode 4: BENCHMARK (7-Question Scientific Vetting)

Use before reporting or acting on any measured speedup, regression, throughput, latency, or eval result.
- **Pre-register first:** Write the claim sentence, decision threshold, and noise floor before running. Check host load (`uptime`, `nproc`); interleave A/B runs if noisy.
- **1-run ballpark escape hatch:** Valid *only* for rough exploration (never for choosing between options) — must still check Q4 and Q7.

Vet all 7 questions:
1. **Why not double?** Profile one un-reported run (`perf`, `py-spy`, `node --cpu-prof`, `pidstat`, `strace -c`) to name the actual limiter — never guess from reading code. Check whether the load generator is the bottleneck.
2. **Was it tuned?** Confirm production builds, pools, indexes, and flags on *both* sides (never compare a tuned candidate against an untuned default).
3. **Did it break physical/Amdahl limits?** Sanity-check arithmetic against bandwidth, latency floor, and Amdahl's law.
4. **Did it error?** Verify error counts, fast rejections, and retry storms did not disguise themselves as speed.
5. **Does it reproduce?** Run ≥5 alternating A/B trials; report run count, median, and spread (range/IQR). Stop if spread exceeds the claimed effect.
6. **Does it matter?** Express the change as share of end-to-end user/system latency or cost.
7. **Did it even happen?** Rule out dead-code elimination, lazy/unawaited work, warm cache cheating, or skipped payloads.

**Verdict:** Strictly `faster`, `slower`, `no measurable difference`, or `inconclusive` (mandatory `inconclusive` if the limiter is unknown, one side was untuned, or Q4/Q7 went unchecked).

---

## Mode 5: HOLDOUT-SCENARIOS (Independent Behavioral Satisfaction Eval)

Inspired by StrongDM Software Factory scenario testing: prevent agents from gaming self-written tests ("Failure Mode #3: passes weak CI while functionally wrong").

1. **Independence rule:** Run in a fresh verifier subagent or separate session that **did not author the implementation**. Read the holdout scenarios (`scenarios/<slice>.md` or external scenario store) plus the running app / `verify-<app>` harness / Digital Twin endpoints.
2. **Execute real end-to-end trajectories:** Drive every scenario through the real user surface (UI via Playwright/CDP, CLI via PTY, or HTTP API), testing both happy paths and failure/abuse cases. Verify persisted side effects (DB, files, queues, twin state) and PSP taste/latency bars.
3. **Compute empirical satisfaction:**
   - For deterministic scenarios: `passed / total` with exact failing trajectory evidence.
   - For agentic/non-deterministic features: run `k ≥ 3` trajectories per scenario and report **satisfaction rate** (`satisfied_trajectories / total_trajectories`, `pass^k` consistency) plus failure modes.
4. **Gate rule:** Never edit application code or weaken scenarios to force a pass. Return a clean verdict (`VERIFIED` | `FAILED` | `BLOCKED`), per-scenario trajectory receipts (screenshots, logs, command outputs), and exact defect reproductions handed back to the builder.

---

## Bundled References

- [`references/feature-map-example/`](references/feature-map-example/) — Canonical user-POV feature map template (`README.md`, `create-note.md`, `search.md`).
