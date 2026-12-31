# Tiered Gate 0 bootstrap CLI (`init-repo`)

The zero-dependency Gate 0 bootstrapper (`scripts/init-repo.mjs`) scaffolds missing `jstack` prerequisites (`lite` or `full` tier) in any target repository without overwriting existing files, and exposes a built-in `--self-test` proving idempotency and starter workflow generation.

## Sub-features

- `init-self-test` runs isolated temp-directory tests covering `--dry-run`, `lite` mode + idempotency + `doctor.sh`, and `full` mode with `code-map.md`, PR notes, starter cockpit, and trunk sync workflow.
- `init-lite-mode` creates `PSP.md`, `AGENTS.md`, and smoke `.agents/skills/verify-<app>/` (`SKILL.md` + `scripts/doctor.sh`) in under one second.
- `init-full-mode` adds feature map scaffolds, `docs/system-context.md`, `docs/code-map.md`, `docs/cockpit/pr-notes/001-bootstrap.json`, starter `docs/factory-cockpit.html`, and `.github/workflows/refresh-cockpit.yml`.
- `init-dry-run` prints planned file paths without creating or mutating any files on disk.

## How to get to it (user POV)

- Run `node scripts/init-repo.mjs --repo /path/to/repo --mode lite` (or `--mode full`) when onboarding a new or legacy repository to `jstack`.
- Pass `--dry-run` first to preview files before writing, or `--force` to overwrite existing scaffolds.
- Run `node scripts/init-repo.mjs --self-test` in CI or locally to verify the scaffolder end to end.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` and `${VERIFY_TMP_DIR}` exist.

- **Run the built-in self-test.** Execute `mkdir -p "${VERIFY_RUN_DIR}/bootstrap-cli"` and `node scripts/init-repo.mjs --self-test | tee "${VERIFY_RUN_DIR}/bootstrap-cli/self-test.log"`. Exit code is `0` with `PASS: init-repo.mjs self-test passed`.
- **Verify dry-run leaves target directory untouched.** Execute `mkdir -p "${VERIFY_TMP_DIR}/empty-repo"` and `node scripts/init-repo.mjs --repo "${VERIFY_TMP_DIR}/empty-repo" --mode full --dry-run | tee "${VERIFY_RUN_DIR}/bootstrap-cli/dry-run.log" && test -z "$(ls -A "${VERIFY_TMP_DIR}/empty-repo")"`. Exit code is `0` and the directory stays empty.
- **Verify real lite scaffold + doctor execution.** Execute `node scripts/init-repo.mjs --repo "${VERIFY_TMP_DIR}/empty-repo" --mode lite --name demo-app` and `bash "${VERIFY_TMP_DIR}/empty-repo/.agents/skills/verify-demo-app/scripts/doctor.sh" | tee "${VERIFY_RUN_DIR}/bootstrap-cli/doctor-demo.log"`. Exit code is `0` with `DOCTOR PASS`.

## Gotchas

- Never run `scripts/init-repo.mjs --repo . --force` against the `jstack` repository itself; always test mutations inside `${VERIFY_TMP_DIR}`.
- `init-repo.mjs` skips existing files unless `--force` is passed so repeat runs remain safe and idempotent.
