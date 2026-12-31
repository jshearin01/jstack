# PR watcher CLI (`watch-pr`)

The `watch-pr` CLI polls GitHub pull request checks and review state via the `gh` CLI so agents can wait for CI results without burning tokens in manual polling loops.

## Sub-features

- `watch-pr-deps` installs pinned Bun dependencies cleanly with `--frozen-lockfile`.
- `watch-pr-typecheck` verifies strict TypeScript compilation across `watch-pr` source and compile-time type tests.
- `watch-pr-tests` executes the Bun unit test suite covering argument parsing, state transitions, and exit behavior.
- `watch-pr-cli-help` confirms the CLI entrypoint prints usage and exits cleanly with zero network calls.

## How to get to it (user POV)

- Run `bun run typecheck` and `bun test watch-pr` inside `skills/jstack-mode/scripts`.
- Invoke `bun skills/jstack-mode/scripts/watch-pr/cli.ts --help` to view CLI options before watching a live pull request.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` reports `OK   runtime:bun` (if `bun` is missing, report `watch-pr-cli` as `verified-unreachable`).
- `${VERIFY_RUN_DIR}` exists.
- `skills/jstack-mode/scripts/package.json` and `skills/jstack-mode/scripts/bun.lock` are present.

- **Install frozen dependencies.** Execute `mkdir -p "${VERIFY_RUN_DIR}/watch-pr-cli"` and `(cd skills/jstack-mode/scripts && bun install --frozen-lockfile) | tee "${VERIFY_RUN_DIR}/watch-pr-cli/install.log"`. Exit code is `0` and lockfile stays unmodified.
- **Run TypeScript typecheck.** Execute `(cd skills/jstack-mode/scripts && bun run typecheck) | tee "${VERIFY_RUN_DIR}/watch-pr-cli/typecheck.log"`. Exit code is `0` with zero compiler errors.
- **Run unit test suite.** Execute `(cd skills/jstack-mode/scripts && bun test watch-pr) | tee "${VERIFY_RUN_DIR}/watch-pr-cli/test.log"`. Exit code is `0` and all unit tests pass.
- **Verify CLI `--help` output.** Execute `bun skills/jstack-mode/scripts/watch-pr/cli.ts --help | tee "${VERIFY_RUN_DIR}/watch-pr-cli/help.log"`. Exit code is `0` and stdout shows `watch-pr` usage flags without calling GitHub APIs.

## Gotchas

- Never run `bun install` without `--frozen-lockfile` during verification or it can dirty `bun.lock`.
- Running `watch-pr` without `--help` queries the live GitHub API through `gh`; stick to unit tests and `--help` during offline or hermetic verification.
- Keep `skills/jstack-mode/scripts/node_modules/` gitignored; confirm `git status --short` stays clean after installing dependencies.
