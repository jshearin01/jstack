---
name: verify-jstack
description: >-
  Project-local cold-start verification skill for jshearin01/jstack. Runs
  environment doctor checks, drives repository validation, pipeline lock
  audits, code map generation, Factory Cockpit and Visual Explainer UI/CSS
  audits, and watch-pr CLI tests, and stores durable proof artifacts that
  survive scratch cleanup.
---

# Verify `jstack` (`verify-jstack`)

Cold-start verification guide for `jshearin01/jstack`. Read [`features/README.md`](features/README.md) first, then follow the matching feature file for exact commands and observable proof.

## Launch

`jstack` is a zero-server CLI and static-HTML toolkit, so launching a verification session allocates an isolated run ID, a durable proof directory, and a disposable scratch directory:

```bash
export RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)-$$"
export VERIFY_RUN_DIR="/tmp/jstack-verify-${RUN_ID}"
export VERIFY_TMP_DIR="/tmp/jstack-scratch-${RUN_ID}"
mkdir -p "${VERIFY_RUN_DIR}" "${VERIFY_TMP_DIR}"
```

Two sessions can run side by side safely because each run writes only to its own `RUN_ID` directory and never mutates tracked files during read-only checks.

## Doctor

Run the bundled read-only health check before driving any feature:

```bash
bash .agents/skills/verify-jstack/scripts/doctor.sh
```

Doctor checks:
1. Repository root contains `PSP.md`, `AGENTS.md`, `scripts/validate-jstack.mjs`, `scripts/audit-pipeline-locks.mjs`, `scripts/init-repo.mjs`, `skills/system-atlas/scripts/gather_facts.py`, `skills/system-atlas/scripts/build_cockpit.py`, and `docs/factory-cockpit.html`.
2. Required runtimes are installed: `node` (v22+), `python3` (3.10+), and `git`.
3. Optional runtime `bun` is checked and reported so `watch-pr` tests are either driven or explicitly reported as unmet-precondition.
4. Current git branch, `HEAD` commit SHA, and dirty file count are printed so proof artifacts tie back to an exact revision.

## Drive

Select the matching user-POV recipe under [`features/`](features/README.md):

1. [`features/repo-validation.md`](features/repo-validation.md) for `validate-jstack.mjs`, `audit-pipeline-locks.mjs`, `scripts/test-tooling.mjs`, `evals/run-evals.mjs --mode dry-run`, and repo-wide `text-scanner.js` (with `.unslop-allowlist`).
2. [`features/codemap-and-cockpit.md`](features/codemap-and-cockpit.md) for `gather_facts.py`, `build_cockpit.py --check`, `scripts/smoke-html-surfaces.mjs`, and unified `docs/factory-cockpit.html` strict UI/CSS/JS audits.
3. [`features/bootstrap-cli.md`](features/bootstrap-cli.md) for `scripts/init-repo.mjs` Tiered Gate 0 (`lite` / `full` / `--dry-run` / `--self-test`) scaffolding and conflict-free PR notes.
4. [`features/formal-verification-cli.md`](features/formal-verification-cli.md) for `skills/formal-verification/scripts` (`@jstack/statechart`) 400+ deterministic TypeScript tests.
5. [`features/watch-pr-cli.md`](features/watch-pr-cli.md) for `skills/jstack-mode/scripts/watch-pr` TypeScript typechecking, unit tests, and `--help` smoke checks.

## Evidence

Save every verification receipt under `${VERIFY_RUN_DIR}/<feature-id>/`:
- Capture the exact command, stdout, stderr, and exit code into a `.log` file using `tee`.
- Record `git rev-parse --short HEAD` alongside outputs so artifacts match the tested commit.
- For code map freshness checks, write the generated file to `${VERIFY_TMP_DIR}/code-map.check.md` and save `diff -u` output under `${VERIFY_RUN_DIR}/codemap-and-cockpit/codemap.diff`.
- Never mark a skipped feature as verified through a different command; report unmet preconditions explicitly.

## Cleanup

Delete only the disposable scratch directory created by this session. Never remove `${VERIFY_RUN_DIR}` and never kill unrelated background processes:

```bash
rm -rf "${VERIFY_TMP_DIR}"
test -d "${VERIFY_RUN_DIR}" && ls -la "${VERIFY_RUN_DIR}"
```

Confirm after cleanup that proof files remain intact inside `${VERIFY_RUN_DIR}` and `git status --short` shows zero unintended scratch files in the working tree.

## Helpers

- [`scripts/doctor.sh`](scripts/doctor.sh) — Read-only runtime and repository readiness check (`bash .agents/skills/verify-jstack/scripts/doctor.sh`).
