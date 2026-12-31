# Repo validation and pipeline lock audit

Repo validation checks every skill frontmatter, plugin manifest, internal Markdown link and `#heading` anchor, playbook index, syntax gate, and CI workflow lock rule before a commit or pull request lands.

## Sub-features

- `validate-structure` confirms all 23 skills, 3 manifests, Markdown links, `#heading` anchors, gate assertions, and script syntax pass cleanly.
- `audit-locks` checks `.github/workflows/*.yml` and `infra/**/*.tf` for deploy concurrency locks, 40-char Action SHAs, and banned `-lock=false` flags.
- `audit-locks-self-test` proves the pipeline lock linter accepts clean fixtures and rejects every violation class with `file:line` output.
- `scan-prose` runs the AI-slop text scanner across modified Markdown documentation to prevent high-density fluff from shipping.

## How to get to it (user POV)

- Run `node scripts/validate-jstack.mjs` from the repository root before committing or opening a PR.
- Run `node scripts/audit-pipeline-locks.mjs --repo .` and `node scripts/audit-pipeline-locks.mjs --self-test` locally or inside CI.
- Run `node skills/unslop/scripts/text-scanner.js <file.md> [more-files...]` on changed Markdown docs.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` and `${VERIFY_TMP_DIR}` exist.
- Working tree has no stray scratch files under `docs/` or `skills/`.

- **Run structural validator.** Execute `mkdir -p "${VERIFY_RUN_DIR}/repo-validation"` and `node scripts/validate-jstack.mjs | tee "${VERIFY_RUN_DIR}/repo-validation/validate.log"`. Exit code is `0` and stdout starts with `PASS:` reporting skills, manifests, markdown files, anchors, and scripts.
- **Run pipeline lock audit.** Execute `node scripts/audit-pipeline-locks.mjs --repo . | tee "${VERIFY_RUN_DIR}/repo-validation/locks.log"`. Exit code is `0` and stdout reports `0 lock or supply-chain violations`.
- **Run lock linter negative proofs.** Execute `node scripts/audit-pipeline-locks.mjs --self-test | tee "${VERIFY_RUN_DIR}/repo-validation/locks-selftest.log"`. Exit code is `0` and stdout prints `SELF-TEST PASS:` confirming both clean and broken fixtures.
- **Run prose scanner.** Execute `node skills/unslop/scripts/text-scanner.js README.md docs/system-architecture.md | tee "${VERIFY_RUN_DIR}/repo-validation/prose.log"`. Exit code is `0` and both files report `Low` or `Medium` density.

## Gotchas

- Never pass `skills/unslop/references/text-slop.md` to `text-scanner.js` as a pass gate; that file intentionally catalogs banned phrases and scores `Severe`.
- Run `validate-jstack.mjs` from any working directory, but keep temp test files out of `docs/` and `skills/` after negative tests so git status stays clean.
- Adding a new playbook, principle, or feature map file requires indexing it in `skills/jstack-mode/SKILL.md` or `.agents/skills/verify-jstack/features/README.md` or validation fails.
