# First-Use Bootstrap & Setup (`jstack-mode` Setup)

Run this procedure whenever the user asks to **install, init, bootstrap, start, set up, or configure `jstack`** (`"install jstack"`, `"init jstack"`, `"bootstrap"`, `"start jstack"`, `"setup jstack"`) **OR** whenever `jstack` is invoked on a repository missing its **Gate 0 Lite** prerequisites (**PSP**, **`AGENTS.md`**, and smoke **`verify-<app>`**).

---

## 0. Tiered Gate 0: Lite vs. Full Factory (Pick the Right Tier)

Start with **Gate 0 Lite (~2 minutes)** so any repo can adopt `jstack` immediately without ceremony. Upgrade to **Gate 0 Full** before running autonomous `factory-run` workflows or multi-PR swarms.

| Tier | Required Artifacts | Blocks What? |
|---|---|---|
| **Gate 0 Lite (Minimum Mandatory)** | `PSP.md` (or `docs/psp/INDEX.md`), `AGENTS.md`, `.agents/skills/verify-<app>/` (`SKILL.md`, `doctor.sh`, 1-2 smoke feature maps) | Blocks regular `jstack` feature, triage, spec, and refactor playbooks (empty greenfield repos defer `verify-<app>` to Slice 0) |
| **Gate 0 Full (Full Factory)** | Everything in Lite + 3-5 feature maps, `docs/system-context.md`, `docs/code-map.md`, `docs/cockpit/pr-notes/`, unified `docs/factory-cockpit.html`, and trunk refresh CI | Required before autonomous `factory-run` and recommended for mature multi-PR repos |

---

## 1. Run the Deterministic Scaffolder First (`<1s`, Zero Boilerplate Tokens)

Never hand-type starter boilerplate when a deterministic script generates it cleanly and idempotently (existing files are skipped unless `--force` is passed):

```bash
# Minimum mandatory Gate 0 Lite (~2 min total after confirming PSP)
node <path-to-jstack>/scripts/init-repo.mjs --repo . --mode lite

# Or full factory bootstrap (adds context map, code map, pr-notes, starter cockpit, trunk CI)
node <path-to-jstack>/scripts/init-repo.mjs --repo . --mode full
```

Pass `--dry-run` first to preview files before writing.

Verify `jstack` skills are discoverable in the active ADE (`Antigravity`, `Claude Code`, `Cursor`, `Codex`, `OpenCode`, `Gemini CLI`, `Windsurf`; see [`../../../docs/harness/README.md`](../../../docs/harness/README.md)). Prefer **user-global install** (`mkdir -p ~/.agents && ln -s ~/src/jstack/skills ~/.agents/skills`) or per-skill symlinks inside `.agents/skills/` so project-local skills like `.agents/skills/verify-<app>/` live cleanly in git.

---

## 2. Complete the High-Judgment Steps (Never Auto-Generated)

### 2.1 Product Strategy Philosophy (`PSP.md` or `docs/psp/INDEX.md`) — Mandatory (Lite & Full)
- Run [`../../product-strategy-philosophy/SKILL.md`](../../product-strategy-philosophy/SKILL.md) (`CREATE` mode) to replace starter `TODO`s with real North Star, Target Users & Anti-Personas, Anti-Goals, Even-Over trade-offs, and Executable Taste bars.
- Pause for operator confirmation on the PSP before moving to feature work.

### 2.2 App Verification Harness & User-POV Feature Map (`verify-<app>/`) — Mandatory (Lite & Full)
- Run [`../../verify/SKILL.md`](../../verify/SKILL.md) (`CREATE-HARNESS` mode) to refine `verify-<app>/SKILL.md`, `scripts/doctor.sh`, and user-POV feature maps (`1-2` smoke recipes for **Lite**, `3-5` core feature maps for **Full**, modeled on [`../../verify/references/feature-map-example/`](../../verify/references/feature-map-example/)).
- Prove cold-start end-to-end (`Launch -> Doctor -> Drive 1 mapped feature -> Capture evidence -> Cleanup -> Confirm evidence survived`).
- **Greenfield / Empty Repo Exception:** If the repo has zero runnable code yet, finish `PSP.md` + `AGENTS.md` now and mark `verify-<app>` as a mandatory deliverable of **Slice 0 (first runnable scaffold)**.

### 2.3 Full Factory Upgrade (`system-atlas` + Conflict-Free PR Notes) — Full Mode Only
When upgrading from Lite to Full (or running `--mode full`):
1. Refine `docs/system-context.md` (~60-80 lines: stage, load, runtime topology, invariants; be honest about CLI/library/non-server repos).
2. Regenerate `docs/code-map.md` deterministically:
   ```bash
   python3 -B <path-to-jstack>/skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap --out docs/code-map.md
   ```
3. Author/refresh unified `docs/factory-cockpit.html` (`system-atlas` `BRIEF` + `VISUAL-EXPLAINER`) describing **this target repository's own architecture, request/domain sequences, state machines, checks, and modules** (never copy `jstack`'s own 4-layer skill control plane, 7-stage loop, or 23-skill constellation into a consumer repo), backed by append-only `docs/cockpit/pr-notes/*.json` and `skills/system-atlas/scripts/build_cockpit.py`.

---

## 3. Required Directives in Every Bootstrapped `AGENTS.md`

Ensure root `AGENTS.md` includes:

```markdown
## Default Operating Mode (`jstack`)
- **Always use `jstack` (`jstack-mode`) by default on every task in this repository unless the user explicitly says not to.**
- **Gate 0 (Bootstrap):** Keep `PSP.md` (or `docs/psp/`), `AGENTS.md`, and `.agents/skills/verify-<app>/` passing cold-start checks; upgrade to Full Factory mode (`init-repo.mjs --mode full`) for context/code maps and unified cockpit.
- **Conflict-Free PR Notes (Full Mode):** Non-trivial PRs append one tiny JSON file under `docs/cockpit/pr-notes/<slug>.json`; serialized post-merge trunk CI (`cancel-in-progress: false`) refreshes `docs/factory-cockpit.html` and `docs/code-map.md` without PR merge conflicts.
```

---

## 4. Optional Model Tier Overrides (Zero Mandatory Config)

`jstack` defaults everywhere to **`inherit`** (zero mandatory `~/.config/jstack/models.yaml` file required, making remote sandboxes and ephemeral VMs zero-config). Only if you want explicit per-tier overrides, set optional environment variables or add a gitignored/repo-local `.jstack/models.yaml`:

```bash
# Optional environment overrides (all default to inherit)
export JSTACK_MODEL_DEEP=inherit
export JSTACK_MODEL_FAST=inherit
export JSTACK_MODEL_JUDGE=inherit
```

Optional `.jstack/models.yaml` schema:
```yaml
tiers:
  frontier-deep: inherit
  frontier-fast: inherit
  cross-vendor-panel: [inherit]
  cross-vendor-judge: inherit
```

---

## 5. Optional Factory Extensions (Ask Once Only When Relevant)

1. **Ephemeral Cloud Dev Environment (`infra/cde/`):** Scaffold cloud-agnostic OpenTofu/Terraform sandboxes via `cloud-dev-env`.
2. **Formal Verification:** Verify critical concurrency/protocol invariants via `formal-verification`.

---

## 6. Bootstrap Exit Gate

Report exact file paths + verification status for:
1. `PSP.md` or `docs/psp/INDEX.md` (operator-approved)
2. `.agents/skills/verify-<app>/SKILL.md` + `scripts/doctor.sh` + `features/README.md` (cold-start proven, or deferred to Slice 0 for empty greenfield repos)
3. `AGENTS.md` (default-on `jstack` directive + cold-start verify command)
4. *(Full mode only)* `docs/system-context.md`, `docs/code-map.md`, `docs/cockpit/pr-notes/`, unified `docs/factory-cockpit.html`, and trunk refresh workflow
