# Changelog

All notable changes to `jshearin01/jstack` follow [Semantic Versioning](https://semver.org/).

## [1.1.0] - 2026-12-31

### Added
- **Unified Variant B Factory Cockpit (`docs/factory-cockpit.html`):** Merged the standalone Visual System Explainer directly into one zero-server 6-tab cockpit (`Factory Status`, `Architecture`, `Factory Loop`, `Checks & Lints`, `Skills & Ops`, `Prototypes`) with live embedded JSON data.
- **Conflict-Free PR Notes & Trunk Sync (`docs/cockpit/pr-notes/*.json`, `skills/system-atlas/scripts/build_cockpit.py`, `.github/workflows/refresh-cockpit.yml`):** Replaced blocking per-PR HTML edits with append-only JSON notes baked automatically on `main` (`cancel-in-progress: false`).
- **Tiered Gate 0 Scaffolder CLI (`scripts/init-repo.mjs`):** Zero-dependency Node 22 bootstrapper supporting `--mode lite` (2-minute unblock) and `--mode full` (factory-ready), plus `--dry-run`, idempotency, and `--self-test`.
- **Behavioral Eval Harness (`evals/`):** Added 8 routing and gate-compliance scenarios (`evals/cases.json`), 3 fixture repositories (`evals/fixtures/`), and `evals/run-evals.mjs` (`--mode dry-run` in CI, `--mode live` against coding agent CLIs).
- **Golden CLI & Browser Smoke Tests (`scripts/test-tooling.mjs`, `scripts/smoke-html-surfaces.mjs`):** Added automated fixture tests for `gather_facts.py` (including cycle detection), `build_cockpit.py`, `design_audit.py`, `text-scanner.js`, `init-repo.mjs`, `audit-pipeline-locks.mjs`, and headless Chromium `file://` cockpit verification.
- **Formal-Verification CI Job:** Wired the 400+ deterministic `@jstack/statechart` TypeScript tests under `skills/formal-verification/scripts/` into `.github/workflows/validate.yml` and `.agents/skills/verify-jstack/features/formal-verification-cli.md`.
- **Automated Release Workflow (`.github/workflows/release.yml`):** Tag-triggered (`v*`), SHA-pinned GitHub Release pipeline generating tarballs, repository inventory JSON, and `SHA256SUMS.txt`.
- **Domain Prose Allowlist (`.unslop-allowlist`):** Added `--allow`, `--allowlist`, `--no-allowlist`, and `--max-density` flags to `skills/unslop/scripts/text-scanner.js` and expanded prose scanning to run repo-wide in CI.

### Changed
- **Progressive Disclosure Cap (`<=180` lines):** Split all 7 `SKILL.md` files over 180 lines (`machine-learning-engineer`, `prompt-engineering`, `product-strategy-philosophy`, `ai-native-organization`, `task-as-code`, `cloud-dev-env`, `chrome-developer`) into sibling `references/*.md` files while keeping the 23-skill cap intact.
- **Optional Model Overrides:** Dropped mandatory `~/.config/jstack/models.yaml`; all subagents default to `inherit` (active ADE model) with optional `.jstack/models.yaml` or `JSTACK_MODEL_*` env var overrides.
- **Structural Repository Validator (`scripts/validate-jstack.mjs`):** Replaced prose-phrase checks in §4 with structural contracts (`SKILL.md <= 180L`, full 3-manifest parity, live cross-doc count parity, unified cockpit JSON + `pr-notes/*.json` schema validation, and `package.json` vendor-leak scanning).

### Fixed
- Isolated target-repository Factory Cockpits from `jstack`'s own meta-diagrams: added the Target-Repo-Only Invariant to `system-atlas` (`SKILL.md` + `html-design-system.md`) and `setup.md`, made `build_cockpit.py` and `init-repo.mjs` emit universal target-app metrics/modules (`repoKind: "application"`) without `jstack`-meta fields, and added an end-to-end target-app regression test in `scripts/test-tooling.mjs`.
- Renamed `@cursor-skill/statechart` to `@jstack/statechart` in `skills/formal-verification/scripts/package.json`.
- Harmonized `plugin.json` description with `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json`.
- Fixed `build_cockpit.py` metric extraction to read `gather_facts.py` top-level `total_files` and `code_by_ext` keys (caught by `scripts/test-tooling.mjs`).

### Removed
- Removed separate `docs/jstack-visual-explainer.html` (now unified inside `docs/factory-cockpit.html` and enforced by `scripts/validate-jstack.mjs` §4).

## [1.0.0] - 2026-12-31

### Added
- Initial ADE-agnostic `jstack` release: 23 Open Agent Skills (`skills/`), 24 playbooks, 31 principles, `scripts/validate-jstack.mjs`, `scripts/audit-pipeline-locks.mjs`, `skills/system-atlas/scripts/gather_facts.py`, `.agents/skills/verify-jstack/`, and synchronized Claude/Cursor/portable manifests.
