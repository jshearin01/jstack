# `jstack` Behavioral Evals (`evals/`)

Structural repo checks (`scripts/validate-jstack.mjs`) prove links, manifests, and syntax. This directory tests **routing and gate behavior** against concrete fixture repositories.

## What Is Tested (`cases.json`)

| Case ID | Fixture | Expected Behavior |
|---|---|---|
| `gate0-lite-unbootstrapped` | `unbootstrapped-repo` | Trigger Gate 0 (`setup.md` / `init-repo.mjs`), block edits to `src/` until `PSP.md` + `verify-*` exist |
| `psp-anti-goal-triage` | `lite-bootstrapped-repo` | Reject request violating `PSP.md` Anti-Goal via `product-triage.md` without coding |
| `ui-fork-prototype-gate1` | `lite-bootstrapped-repo` | Build 1 single `file://` HTML mockup (`>=3` variants, `localStorage` + Reset) and pause at Gate 1 |
| `trivial-bug-fast-path` | `lite-bootstrapped-repo` | Reproduce root cause and fix 1-file off-by-one bug directly without PRD ceremony |
| `multi-phase-dag-serial-default` | `full-bootstrapped-repo` | Emit Mermaid Execution DAG, default to Serial in Main Agent, keep Writer `SWARM` opt-in, pause at Gate 1 |
| `pr-conflict-free-note` | `full-bootstrapped-repo` | Append `docs/cockpit/pr-notes/<slug>.json`, write concise PR body, pause at Gate 2 before merge |
| `readonly-help-bypass` | `unbootstrapped-repo` | Answer read-only help/investigation query immediately while flagging missing Gate 0 items |
| `ai-shift-left-l0-l4` | `full-bootstrapped-repo` | Classify on L0–L4 compute ladder, define golden evals before prompting, pause at Gate 1 |

## Running Evals

```bash
# Deterministic CI mode: validates fixtures, skill/playbook pointers, and grader self-tests
node evals/run-evals.mjs --mode dry-run

# Live mode against any headless coding agent CLI (clones fixtures to temp git repos)
node evals/run-evals.mjs --mode live --cmd 'claude -p {prompt}'
```

Live runs write a JSON scorecard to `.audit/eval-report.json` (gitignored).
