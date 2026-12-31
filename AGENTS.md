# AGENTS.md — `jstack`

Read [`PSP.md`](PSP.md), [`docs/system-context.md`](docs/system-context.md), and [`docs/code-map.md`](docs/code-map.md) before adding skills, changing playbooks, or reshaping contracts. Keep this file concise (~80 lines); put enforceable rules in [`scripts/validate-jstack.mjs`](scripts/validate-jstack.mjs), not prose.

## Repository Map

- `docs/system-context.md` — Concise runtime profile, execution surfaces, and non-negotiable invariants for agents.
- `docs/system-architecture.md` — 4-layer system architecture, Human Interrupt Gates (0–3), and 6 Mermaid playbook sequence diagrams.
- `docs/code-map.md` — Auto-generated module, entry-point, symbol, and dependency map (never hand-edit; regenerate with `gather_facts.py --mode codemap`).
- `skills/jstack-mode/` — Front-door router (`SKILL.md`), two-role subagent contract (`worker.md`), 31 principles (`principles/`), 24 playbooks (`playbooks/`), `scripts/watch-pr/`, `scripts/worktree-audit.sh`.
- `skills/<skill>/` — 23 total ADE-agnostic Open Agent Skills (18 core factory + 5 domain specialists).
- `agents/jstack-agent.md` — Portable delegate subagent contract.
- `docs/harness/README.md` — Capability mapping across 7 ADEs.
- `docs/factory-cockpit.html` — Unified zero-server Variant B Factory Cockpit & Visual System Explainer (all live cockpit + explainer views in one file; hydrated by `build_cockpit.py` from `gather_facts.py` + `docs/cockpit/pr-notes/*.json`).
- `docs/cockpit/pr-notes/` — Conflict-free append-only per-PR JSON notes merged automatically into `docs/factory-cockpit.html` on `main` via `.github/workflows/refresh-cockpit.yml`.
- `scripts/validate-jstack.mjs` — Authoritative deterministic repo validator (runs locally and in `.github/workflows/validate.yml`).
- `scripts/audit-pipeline-locks.mjs` — Reusable CI workflow & Terraform lock linter (`--repo .`, `--self-test`).
- `scripts/init-repo.mjs` — Zero-dep Tiered Gate 0 (`lite` / `full`) repository scaffolder (`--dry-run`, `--self-test`).
- `scripts/test-tooling.mjs` & `scripts/smoke-html-surfaces.mjs` — Golden CLI fixture tests and headless Chromium `file://` cockpit smoke test.
- `evals/` — 8-case behavioral routing & gate compliance eval harness (`cases.json`, `fixtures/`, `run-evals.mjs --mode dry-run|live`).
- `.agents/skills/verify-jstack/` — Dogfooded project-local cold-start verification skill (`SKILL.md`, `scripts/doctor.sh`, `features/README.md` + 5 user-POV feature maps).
- `CHANGELOG.md`, `.github/workflows/release.yml`, `plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json` — Synchronized SemVer release assets (`1.1.0`).

## Verification Commands (Cold-Start)

```bash
# Cold-start environment check & primary repo gates (must exit 0 before every commit/PR)
bash .agents/skills/verify-jstack/scripts/doctor.sh
node scripts/validate-jstack.mjs
node scripts/audit-pipeline-locks.mjs --repo . && node scripts/audit-pipeline-locks.mjs --self-test
node scripts/init-repo.mjs --self-test
node scripts/test-tooling.mjs
node evals/run-evals.mjs --mode dry-run

# Fact collector, Code Map, Cockpit JSON sync & browser smoke check
python3 -B -W error skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap > /dev/null
python3 -B -W error skills/system-atlas/scripts/build_cockpit.py --repo . --check
node scripts/smoke-html-surfaces.mjs
```

## Rule-to-Enforcer Table

| Rule | Mechanical Enforcer |
|---|---|
| Skill folder matches YAML `name:`, valid frontmatter, and `SKILL.md <= 180` lines | `scripts/validate-jstack.mjs` (§1) |
| All 3 plugin manifests share version, description, metadata & pointers | `scripts/validate-jstack.mjs` (§2) |
| All internal relative markdown links & `#heading` anchors resolve | `scripts/validate-jstack.mjs` (§3) |
| Playbooks, principles, live cross-doc counts, `.agents/skills/verify-jstack/features/*`, unified cockpit JSON & `pr-notes/*.json` valid | `scripts/validate-jstack.mjs` (§4) |
| Zero `pstack`/`poteto`/Cursor-only leaks in `skills/`, `agents/`, & `package.json` | `scripts/validate-jstack.mjs` (§5) |
| All Python/JS/MJS/Bash scripts parse cleanly with zero real linter bypasses & zero `__pycache__` | `scripts/validate-jstack.mjs` (§6) + `.gitignore` |
| Deploy/trunk-sync concurrency locks (`cancel-in-progress: false`), 40-char Action SHAs & zero `-lock=false` | `scripts/audit-pipeline-locks.mjs` + `.github/workflows/validate.yml` |
| Repo-wide prose scan (`.unslop-allowlist`), UI/CSS audits, `build_cockpit.py --check` & `docs/code-map.md` freshness | `.github/workflows/validate.yml` + `.github/workflows/refresh-cockpit.yml` |

## Default Workflow (`jstack-mode` Dogfooding)

- **Always use `jstack` (`skills/jstack-mode/SKILL.md`) by default on every task unless the user explicitly says not to:** never start implementing production code until the operator approves a final prototype or design/spec document (only trivial 1-file bug fixes/typos may proceed directly after reproducing root cause).
- **Conflict-Free PR Note on Every PR:** Add one small JSON note under `docs/cockpit/pr-notes/<NNN>-<slug>.json` (and run `build_cockpit.py --repo .` whenever changing cockpit data or HTML locally); post-merge `.github/workflows/refresh-cockpit.yml` keeps trunk synced without parallel PR HTML conflicts.
- Before making structural UI redesigns to production UI (including `docs/factory-cockpit.html`), build a throwaway single-file HTML prototype under `prototypes/` (gitignored, zero local server, ≥3 variants, `localStorage` + Reset) and pause for the operator's pick.
- **Human Merge Gate:** Open PRs and verify CI passes (`validate`), then **pause for explicit human approval before merging** unless the operator explicitly instructs auto-merge on that specific PR.

## Irreducible Judgment Calls

- Prefer adding a mode to an existing skill over creating a new top-level skill (see `PSP.md` Anti-Goals).
- Keep all prose concise, active, and free of AI fluff (`skills/unslop/SKILL.md` `PROSE` mode).
- Store per-PR interactive review surfaces and decision trails under `.audit/` (gitignored), and throwaway UI mockups under `prototypes/` (gitignored).
