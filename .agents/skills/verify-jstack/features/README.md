# `jstack` verification map

This directory is the maintained source for verifying the user-facing CLIs and static HTML surfaces of `jshearin01/jstack`. Read this index before running checks, then follow the matching feature file as the exact recipe.

## Baseline preconditions

- Work from the repository root (`git rev-parse --show-toplevel`).
- Allocate isolated directories via `RUN_ID`, `VERIFY_RUN_DIR="/tmp/jstack-verify-${RUN_ID}"`, and `VERIFY_TMP_DIR="/tmp/jstack-scratch-${RUN_ID}"` so concurrent sessions never collide.
- Run `bash .agents/skills/verify-jstack/scripts/doctor.sh` and require `DOCTOR PASS`.
- Keep all read-only runs clean: write temporary comparison outputs to `${VERIFY_TMP_DIR}`, never into tracked files.

## Driving conventions

- Start every recipe from the baseline state unless its preconditions state otherwise.
- Treat every command as literal. Keep flags such as `-B`, `-W error`, and `--strict` intact.
- Redirect temporary diffs or test fixtures into `${VERIFY_TMP_DIR}` and clean up `${VERIFY_TMP_DIR}` when finished.
- Retain all logs and receipts in `${VERIFY_RUN_DIR}` across cleanup.

## Proof and skip reporting

- Capture the executed command, stdout, stderr, and exit code for every check.
- Record the feature ID and `git rev-parse --short HEAD` alongside each proof artifact.
- Negative proofs (such as injecting a broken anchor or lock bypass into a temp fixture) must confirm exit code `1` with exact `file:line` diagnostics, then clean up the temp fixture.
- Report any unmet precondition (for example, missing `bun`) honestly as `verified-unreachable`; never substitute a different command as proof.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph describing the user-visible behavior. It then uses exactly four H2 sections in this order:

1. `Sub-features` lists short IDs with one line per observable behavior.
2. `How to get to it (user POV)` lists every user entry point.
3. `Driving it with verify-jstack` starts with `Preconditions:` and pairs each action with an exact command and observable result.
4. `Gotchas` lists traps that can waste or invalidate a verification run.

## Features

- [Repo validation and pipeline lock audit](./repo-validation.md) covers structural skill/manifest/link/anchor validation, pipeline lock linting, allowlist prose-slop scanning, golden CLI tooling tests (`scripts/test-tooling.mjs`), and behavioral `evals/` dry-run checks.
- [Code map and unified Factory Cockpit](./codemap-and-cockpit.md) covers grounded fact collection, deterministic code map freshness, `build_cockpit.py --check`, strict UI/CSS/JS audits, and headless browser smoke verification (`scripts/smoke-html-surfaces.mjs`).
- [Tiered Gate 0 bootstrap CLI (`init-repo`)](./bootstrap-cli.md) covers zero-dep `lite` / `full` repository scaffolding, `--dry-run` previews, idempotency, and conflict-free PR note validation.
- [Formal verification statechart CLI (`@jstack/statechart`)](./formal-verification-cli.md) covers the 400+ deterministic TypeScript unit, corpus, Mermaid, and Pele 1.9.0 tests under `skills/formal-verification/scripts/`.
- [PR watcher CLI (`watch-pr`)](./watch-pr-cli.md) covers TypeScript typechecking, unit tests, and CLI invocation checks for the `watch-pr` automation tool.
