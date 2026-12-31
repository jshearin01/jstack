# Code map and Factory Cockpit

Code map generation and Factory Cockpit audits produce grounded repository facts, keep `docs/code-map.md` synchronized with the filesystem, and verify that `docs/factory-cockpit.html` meets strict accessibility, CSS, and inline JavaScript standards.

## Sub-features

- `facts-repo` collects repository counts, dependencies, and module graphs as JSON without writing `__pycache__`.
- `facts-pr` collects pull request diff facts against a base ref without mutating git state.
- `codemap-freshness` proves `docs/code-map.md` matches the exact output of `gather_facts.py --mode codemap`.
- `cockpit-audits` verifies `docs/factory-cockpit.html` passes strict UI/accessibility grading and reports zero CSS anti-slop issues.

## How to get to it (user POV)

- Run `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap --out docs/code-map.md` to refresh the code map.
- Open `docs/factory-cockpit.html` directly in a browser via `file://` to inspect factory status, architecture layers, checks, and Suggested Next Check plan modals.
- Run `design_audit.py --strict` and `css-audit.js` against `docs/factory-cockpit.html` before opening a PR.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` and `${VERIFY_TMP_DIR}` exist.
- `docs/code-map.md` and `docs/factory-cockpit.html` are present in the repository.

- **Smoke-test repo and PR fact collectors.** Execute `mkdir -p "${VERIFY_RUN_DIR}/codemap-and-cockpit"`, `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode repo > "${VERIFY_TMP_DIR}/facts-repo.json"`, and `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode pr --base HEAD > "${VERIFY_TMP_DIR}/facts-pr.json"`. Both exit `0` with valid non-empty JSON and zero Python warnings.
- **Verify code map freshness.** Execute `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap > "${VERIFY_TMP_DIR}/code-map.check.md"` and `diff -u docs/code-map.md "${VERIFY_TMP_DIR}/code-map.check.md" | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/codemap.diff"`. Exit code is `0` and the diff is empty.
- **Run Factory Cockpit UI audit.** Execute `python3 -B skills/ux-design/scripts/design_audit.py docs/factory-cockpit.html --strict | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/design-audit.log"`. Exit code is `0` with zero strict errors.
- **Run Factory Cockpit CSS audit.** Execute `node skills/unslop/scripts/css-audit.js docs/factory-cockpit.html | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/css-audit.log"`. Exit code is `0` with zero issues reported.

## Gotchas

- Always pass `-B` to `python3` so Python does not leave `__pycache__` directories in the working tree.
- Never hand-edit `docs/code-map.md`; regenerate it with `--mode codemap --out docs/code-map.md` after adding or removing files.
- `docs/factory-cockpit.html` forbids em-dash characters (`U+2014`) and requires `localStorage`, `Reset / Clear`, `role="dialog"`, `openCheckModal`, and `Copy Agent Prompt`; `validate-jstack.mjs` enforces these mechanically.
