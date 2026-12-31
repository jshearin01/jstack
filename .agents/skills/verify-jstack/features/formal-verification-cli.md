# Formal verification statechart CLI (`@jstack/statechart`)

The bundled formal-verification TypeScript toolchain under `skills/formal-verification/scripts/` compiles TLA+ and Lean 4 state machines into verified Mermaid charts and Pele 1.9.0 SVGs, backed by 400+ deterministic unit, property, and corpus tests.

## Sub-features

- `statechart-unit-tests` runs the offline Node 22 native TypeScript test suite (`npm test`), verifying IR passes, TLC output parsing, Mermaid syntax, Pele 1.9.0 SVG rendering, and CLI error handling (gracefully skipping live TLC/Lean solver tests when external binaries are absent).
- `package-hygiene` confirms `skills/formal-verification/scripts/package.json` uses `@jstack/statechart` with zero vendor leaks.

## How to get to it (user POV)

- Run `cd skills/formal-verification/scripts && npm install --no-package-lock && npm test` to execute the test suite locally.
- Invoke `skills/formal-verification/scripts/statechart` against a `.tla` or `.lean` model when visualizing state machines via `formal-verification` `VISUALIZE` mode.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` and `${VERIFY_TMP_DIR}` exist.
- Node.js 22+ and `npm` are available on `PATH`.

- **Install dev dependency (`fast-check`) without modifying git state.** Execute `mkdir -p "${VERIFY_RUN_DIR}/formal-verification"` and `(cd skills/formal-verification/scripts && npm install --no-package-lock) | tee "${VERIFY_RUN_DIR}/formal-verification/install.log"`. Exit code is `0` and `git status --short` stays clean (`node_modules/` is gitignored).
- **Run the formal-verification test suite.** Execute `(cd skills/formal-verification/scripts && npm test) | tee "${VERIFY_RUN_DIR}/formal-verification/test.log"`. Exit code is `0` with `fail 0` (400+ passing tests; tests needing `TLA2TOOLS` or `lean` report `# SKIP`).

## Gotchas

- Always pass `--no-package-lock` when running `npm install` inside `skills/formal-verification/scripts/` so an untracked `package-lock.json` is not left behind.
- `test/render.test.ts` caches `pele@1.9.0` and `mermaid@11.16.0` under `$HOME/.cache/statechart`; if offline without that cache, report `render.test.ts` honestly as `verified-unreachable`.
