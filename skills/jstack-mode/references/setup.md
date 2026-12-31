# First-Use Bootstrap & Setup (`jstack-mode` Setup)

Run this procedure automatically whenever the user asks to **install, init, bootstrap, start, set up, or configure `jstack`** (`"install jstack"`, `"init jstack"`, `"bootstrap"`, `"bootstrap jstack"`, `"start jstack"`, `"setup jstack"`) **OR** whenever `jstack` is invoked on a repository missing its mandatory prerequisites (**PSP**, **`verify-<app>` harness + user-POV feature map**, **Context/Code Maps**, **Factory Cockpit**, or bootstrapped **`AGENTS.md`**).

**Hard Prerequisite Rule:** Do not run `jstack` feature, triage, spec, refactor, or factory playbooks on a repository until **both PSP and `verify-<app>` (+ user-POV feature map)** and the bootstrap artifacts below are complete (skip any item that already exists and passes validation; see the Greenfield Exception in Step 3.2 for empty repos with zero runnable code yet).

---

## 0. Audit Workspace State First (Idempotent Checklist)

Inspect the active repository and report a crisp `Present / Missing` status table before acting, then execute every missing mandatory step in order:

| Prerequisite | Required Path(s) | Mandatory? |
|---|---|---|
| **ADE & Model Tiers** | `~/.config/jstack/models.yaml` + `jstack` skills discoverable | Yes (user-level, once) |
| **Product Strategy Philosophy (PSP)** | `docs/psp/INDEX.md` or `PSP.md` | **Yes (blocks `jstack` use)** |
| **Verification Harness & Feature Map** | `verify-<app>/SKILL.md` + `verify-<app>/features/README.md` (+ 3-5 core feature files) | **Yes (blocks `jstack` use)** |
| **Context Map & Code Map** | `docs/system-context.md` + `docs/code-map.md` | **Yes (bootstrap core)** |
| **Factory Cockpit** | `docs/factory-cockpit.html` | **Yes (bootstrap core)** |
| **Repo Map & PR Cockpit CI Gate** | `AGENTS.md` + PR cockpit check in `.github/workflows/` | **Yes (bootstrap core)** |

---

## 1. Detect Active ADE, Skill Install & Available Models

1. Identify the active coding agent / ADE (Antigravity, Claude Code, Cursor, Codex, OpenCode, Gemini CLI, Windsurf) and check [`../../../docs/harness/README.md`](../../../docs/harness/README.md) for its native capability mapping.
2. Verify `jstack` skills are installed and discoverable. If the user asked to `"install jstack"` for a repository, prefer **user-global install** (`mkdir -p ~/.agents && ln -s ~/src/jstack/skills ~/.agents/skills`) or **per-skill symlinks** inside `.agents/skills/` rather than symlinking the entire `.agents/skills` directory to `~/src/jstack/skills`. Keeping `.agents/skills/` as a real project directory lets project-local skills like `.agents/skills/verify-<app>/` live cleanly in git without writing into the `jstack` clone.
3. Enumerate the model identifiers available to subagents in this session. Never write a model ID you have not confirmed exists; `inherit` is always valid.
4. Optionally detect secondary headless CLIs on `PATH` (`claude`, `codex`, `gemini`, `opencode`, `cursor-agent`) or an AI Gateway (`LITELLM_BASE_URL` / `OPENROUTER_API_KEY`) for Tier-2 cross-vendor judges and adversaries.

---

## 2. Choose Reasoning Budget & Capability Tiers

If `~/.config/jstack/models.yaml` already exists and the user did not ask to reconfigure models, skip silently. Otherwise ask the user to pick a starting budget:
- **`large`** — Frontier deep reasoning for design/code/judgment, high-speed frontier for swarm/verify, full 3-seat cross-vendor panels.
- **`medium`** — Standard high reasoning for design/code, fast model for swarm/verify, 2-seat panels.
- **`small`** — Fast/economical defaults across roles, single independent fresh-context reviewer.

Map each abstract capability tier to the active ADE's real model IDs (or `inherit`):

```yaml
# ~/.config/jstack/models.yaml
# Portable jstack capability-tier configuration (read by jstack-mode & orchestrate)
budget: large
tiers:
  frontier-deep: inherit        # Architecture, specs, complex code, bug root-cause, judgment
  frontier-fast: inherit        # Routine edits, swarm workers, verification, exploration
  cross-vendor-panel:           # Used by orchestrate (ARENA & INTERROGATE)
    - inherit
  cross-vendor-judge: inherit   # Distinct vendor from coordinator when available
cli_bridges:                    # Optional Tier-2 headless CLIs for single-vendor ADEs
  claude: false
  codex: false
  gemini: false
  opencode: false
transcript_dir: auto            # Override only if your ADE stores session logs elsewhere
```

Write `~/.config/jstack/models.yaml` idempotently (and mirror a short summary into the active ADE's native user rules file only if the ADE supports auto-loaded user rules — see `docs/harness/`). Never pollute a project's `AGENTS.md` with personal model choices.

---

## 3. Mandatory Repo Bootstrap (Must Complete Before Using `jstack`)

Execute every missing item below in order. **Never skip Step 3.1 (PSP) or Step 3.2 (`verify-<app>` + Feature Map) silently** — if either is missing, complete it before proceeding to any regular `jstack` playbook:

### 3.1 Product Strategy Philosophy (`docs/psp/` or `PSP.md`) — Mandatory
- If neither `docs/psp/INDEX.md` nor `PSP.md` exists, immediately run [`../../product-strategy-philosophy/SKILL.md`](../../product-strategy-philosophy/SKILL.md) (`CREATE` mode) to define the repo's North Star, Target Users & Anti-Personas, Anti-Goals, Even-Over trade-offs, and Executable Taste bars.
- Pause for operator confirmation on the PSP before moving on to feature work.

### 3.2 App Verification Harness & User-POV Feature Map (`verify-<app>/`) — Mandatory
- Check for an existing `verify-*/SKILL.md` paired with `verify-*/features/README.md` (in `.agents/skills/verify-<app>/`, `.claude/skills/verify-<app>/`, `.cursor/skills/verify-<app>/`, or the repo's configured skill directory).
- If missing, immediately run [`../../verify/SKILL.md`](../../verify/SKILL.md) (`CREATE-HARNESS` mode) to:
  1. Inspect the codebase for startup, driving surface, observation artifacts, and isolation.
  2. Generate `verify-<app>/SKILL.md` (Launch, Doctor, Drive, Evidence, Cleanup, Helpers).
  3. Create the **User-POV Feature Map** (`verify-<app>/features/README.md` + 3-5 core feature files modeled on [`../../verify/references/feature-map-example/`](../../verify/references/feature-map-example/)).
  4. Prove the harness cold-start end-to-end (`Launch -> Doctor -> Drive 1 mapped feature -> Capture evidence -> Cleanup -> Confirm evidence survived`).
- **Greenfield / Empty Repo Exception:** If the repository currently has zero runnable application, CLI, API, or script code to drive yet, complete Steps 3.1, 3.3, and 3.4 now, record `verify-<app>` + user-POV feature map as a mandatory deliverable of **Slice 0 (first runnable scaffold)** in `docs/system-context.md` and `AGENTS.md`, and block any subsequent `jstack` feature or `factory-run` until `verify-<app>` + feature map exist and pass cold-start.

### 3.3 Agent Context Map, Code Map & Factory Cockpit (`system-atlas`) — Mandatory
- Run [`../../system-atlas/SKILL.md`](../../system-atlas/SKILL.md) (`CONTEXT-MAP`, `BRIEF`, and `VISUAL-EXPLAINER` modes):
  1. Author concise, human-owned `docs/system-context.md` (~60-80 lines: stage, load, runtime topology, worker/replica counts, invariants — honest about CLI/library/non-server repos).
  2. Generate deterministic `docs/code-map.md`:
     ```bash
     python3 -B <path-to-jstack>/skills/system-atlas/scripts/gather_facts.py --repo . --mode codemap --out docs/code-map.md
     ```
  3. Gather repo facts (`gather_facts.py --repo . --mode repo`) and author zero-server `docs/factory-cockpit.html` (inline SVG architecture, `localStorage` + Reset/Clear, zero em-dashes, passing `design_audit.py --strict` and `css-audit.js`).

### 3.4 Concise `AGENTS.md` (~80 Lines) & PR Cockpit CI Gate — Mandatory
- Create or update root `AGENTS.md` containing the repo map, cold-start verification commands, pointers to `PSP.md`/`docs/psp/`, `docs/system-context.md`, `docs/code-map.md`, `docs/factory-cockpit.html`, and `verify-<app>/`, plus all directives in Section 4 below.
- Wire the drop-in GitHub Actions PR cockpit gate from Section 4 into `.github/workflows/` (when the repo uses GitHub Actions, or the equivalent CI check for the repo's forge).

---

## 4. Required Directives in Every Bootstrapped `AGENTS.md`

Whenever bootstrapping a repository's `AGENTS.md`, always include these three non-negotiable directives (and wire the matching CI check into `.github/workflows/`):

```markdown
## Default Operating Mode (`jstack`)
- **Always use `jstack` (`jstack-mode`) by default on every task in this repository unless the user explicitly says not to.**
- **Enforce First-Use Bootstrap Prerequisites (PSP + `verify-<app>` + Feature Map + Cockpit):** Keep `docs/psp/` (or `PSP.md`), `verify-<app>/SKILL.md` + `verify-<app>/features/README.md`, `docs/system-context.md`, `docs/code-map.md`, and `docs/factory-cockpit.html` present and up to date; if PSP or `verify-<app>` is missing, run `jstack-mode` bootstrap (`references/setup.md`) before starting feature or delivery work.
- **Enforce `docs/factory-cockpit.html` on every PR:** Every pull request MUST update `docs/factory-cockpit.html` (`system-atlas` `BRIEF` + `VISUAL-EXPLAINER`) before opening/merging; CI fails any PR that does not modify `docs/factory-cockpit.html`.
```

Drop-in GitHub Actions PR gate (add to the repo's PR validation workflow):

```yaml
      - name: Enforce docs/factory-cockpit.html update on every PR
        if: github.event_name == 'pull_request'
        run: |
          git diff --name-only "origin/${{ github.base_ref }}...HEAD" | grep -qx "docs/factory-cockpit.html" || {
            echo "::error::Every PR must update docs/factory-cockpit.html (system-atlas BRIEF + VISUAL-EXPLAINER)."
            exit 1
          }
```

---

## 5. Optional Factory Extensions (Ask Once Only When Relevant)

After all mandatory Section 3 items are complete, offer only extensions that fit this repo (never block bootstrap on them):

1. **Ephemeral Cloud Dev Environment (`infra/cde/`):**
   *"Want to scaffold a cloud-agnostic Terraform/OpenTofu CDE using `cloud-dev-env` so agents can boot and verify the full stack remotely?"*
2. **Formal Verification (only for concurrency/state-machine/protocol repos):**
   *"Want to formally verify a critical invariant using `formal-verification`?"*

---

## 6. Bootstrap Exit Gate (Before Using `jstack`)

Before handing off to the user's requested playbook (or finishing a standalone `"install/init/bootstrap/start jstack"` run), confirm and report exact file paths + verification status for:
1. `~/.config/jstack/models.yaml`
2. `docs/psp/INDEX.md` or `PSP.md` (operator-approved)
3. `verify-<app>/SKILL.md` + `verify-<app>/features/README.md` (cold-start proven, or explicitly deferred to Slice 0 for a greenfield empty repo)
4. `docs/system-context.md`, `docs/code-map.md`, and `docs/factory-cockpit.html`
5. `AGENTS.md` + PR cockpit CI gate

