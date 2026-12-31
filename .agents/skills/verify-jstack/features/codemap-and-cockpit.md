# Code map and unified Factory Cockpit

Code map generation and unified Factory Cockpit audits produce grounded repository facts, keep `docs/code-map.md` synchronized with the filesystem, verify embedded cockpit JSON via `build_cockpit.py --check`, and check that `docs/factory-cockpit.html` meets strict accessibility, CSS, and inline JavaScript standards.

## Sub-features

- `facts-repo` collects repository counts, dependencies, and module graphs as JSON without writing `__pycache__`.
- `facts-pr` collects pull request diff facts against a base ref without mutating git state.
- `codemap-freshness` proves `docs/code-map.md` matches the exact output of `gather_facts.py --mode codemap`.
- `cockpit-json-sync` proves embedded `<script id="jstack-cockpit-data" type="application/json">` inside `docs/factory-cockpit.html` matches live repo counts and `docs/cockpit/pr-notes/*.json`.
- `cockpit-audits` verifies the unified Variant B `docs/factory-cockpit.html` (live cockpit + visual explainer) passes strict UI/accessibility grading and reports zero CSS anti-slop issues.

## How to get to it (user POV)

- Run `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap --out docs/code-map.md` to refresh the code map.
- Run `python3 -B -W error skills/system-atlas/scripts/build_cockpit.py --repo .` to refresh the embedded live counts and PR notes JSON in `docs/factory-cockpit.html`.
- Open `docs/factory-cockpit.html` directly in a browser via `file://` to inspect all 6 tabs (Factory Status, Architecture + Sequences, Factory Loop + DAG + Lifecycles, Checks & Lints, Skills & Ops + Constellation, Prototypes).
- Run `design_audit.py --strict` and `css-audit.js` against `docs/factory-cockpit.html` before opening a PR.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` and `${VERIFY_TMP_DIR}` exist.
- `docs/code-map.md`, `docs/factory-cockpit.html`, and `docs/cockpit/pr-notes/` are present in the repository.

- **Smoke-test repo and PR fact collectors.** Execute `mkdir -p "${VERIFY_RUN_DIR}/codemap-and-cockpit"`, `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode repo > "${VERIFY_TMP_DIR}/facts-repo.json"`, and `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode pr --base HEAD > "${VERIFY_TMP_DIR}/facts-pr.json"`. Both exit `0` with valid non-empty JSON and zero Python warnings.
- **Verify code map freshness.** Execute `python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap > "${VERIFY_TMP_DIR}/code-map.check.md"` and `diff -u docs/code-map.md "${VERIFY_TMP_DIR}/code-map.check.md" | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/codemap.diff"`. Exit code is `0` and the diff is empty.
- **Verify embedded cockpit JSON sync.** Execute `python3 -B -W error skills/system-atlas/scripts/build_cockpit.py --repo . --check | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/build-cockpit.log"`. Exit code is `0` with `PASS: docs/factory-cockpit.html synced`.
- **Run Factory Cockpit UI audit.** Execute `python3 -B skills/ux-design/scripts/design_audit.py docs/factory-cockpit.html --strict | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/design-audit.log"`. Exit code is `0` with zero strict errors.
- **Run Factory Cockpit CSS audit.** Execute `node skills/unslop/scripts/css-audit.js docs/factory-cockpit.html | tee "${VERIFY_RUN_DIR}/codemap-and-cockpit/css-audit.log"`. Exit code is `0` with zero issues reported.

## Gotchas

- Always pass `-B` to `python3` so Python does not leave `__pycache__` directories in the working tree.
- Never hand-edit `docs/code-map.md` or the `<script id="jstack-cockpit-data">` block; regenerate them with `gather_facts.py --mode codemap --out docs/code-map.md` and `build_cockpit.py --repo .`.
- `docs/factory-cockpit.html` forbids em-dash characters (`U+2014`) and separate `docs/jstack-visual-explainer.html` files; `validate-jstack.mjs` enforces both mechanically.
