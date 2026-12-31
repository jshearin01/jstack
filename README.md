# jstack

An **ADE-agnostic Product Management, Architecture, Engineering, DevOps, Production Ops, and Software Factory skill stack** — distilled from `pstack` and `agent-skills` into **23 cohesive, progressive-disclosure skills** inside a single flat [`skills/`](./skills/) folder, paired with a zero-server **[Per-Repo AI-Native Factory Cockpit](./docs/factory-cockpit.html)** and **[Per-PR Interactive Review Surface](./skills/system-atlas/SKILL.md)** updated automatically on every PR.

When AI makes writing code cheap, **product intent, strategy, architecture, environment legibility, cognitive ownership, independent verification, and production reliability** become the bottleneck. `jstack` connects the full loop:

```text
Product Strategy Philosophy (PSP)
  → Discovery, L0→L3 Triage (+ Tech Credit) & Single-File HTML Prototypes (≥3 Variants)
  → Executable Vertical-Slice Specs (`spec-prd` + Execution-DAG Concurrency Plan + `feature_list.json` + Holdouts)
  → System/Data/API Architecture (`architect`) + UX (`ux-design`) + Security (`security-auditor`)
  → Disposable-CDE Option Bakeoffs (`orchestrate` `ARENA` SCOUTs) → Main-Agent Code Craft (`implement`)
  → Ephemeral Terraform Cloud Dev Environments (`cloud-dev-env`) + Explicit Opt-In Writer `SWARM`
  → Independent Proof (`verify`, `unslop`, `orchestrate` `INTERROGATE`) → Safe Release & Supply Chain (`pr-delivery`, `release`)
  → Post-Deploy Telemetry & Incident Response (`operate`) → System Atlas & Decisions (`system-atlas`, `communicate`) → Shift Left (`compound`)
```

---

## Install (Works Across Every Coding Agent / ADE)

All 23 skills live in one flat [`skills/`](./skills/) directory following the Open Agent Skills (`SKILL.md`) format. Works with **Antigravity, Claude Code, Cursor, OpenAI Codex, OpenCode, Gemini CLI, and Windsurf** — zero generated duplicate trees.

```bash
git clone https://github.com/jshearin01/jstack.git ~/src/jstack

# User-global install (recommended — keeps project .agents/skills/ free for verify-<app>)
mkdir -p ~/.agents && ln -s ~/src/jstack/skills ~/.agents/skills

# Or project-local install (links each skill so repo-local verify-<app>/ commits cleanly)
mkdir -p .agents/skills && ln -s ~/src/jstack/skills/* .agents/skills/
```

Both [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) and [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json) point directly at `./skills/` and `./agents/`. See [`docs/harness/README.md`](./docs/harness/README.md) for per-ADE capability mappings and multi-model panel setup.

---

## Tiered First-Use Bootstrap (Gate 0)

The first time you use `jstack` in any repository — whether you ask to **`"install jstack"`**, **`"init jstack"`**, **`"bootstrap jstack"`**, or **`"start jstack"`**, or begin a task on an unbootstrapped repo — run the zero-dep scaffolder first (`node ~/src/jstack/scripts/init-repo.mjs --repo . --mode lite|full`) and finish via [`skills/jstack-mode/references/setup.md`](./skills/jstack-mode/references/setup.md):

| Tier | Artifacts Created | When Required |
|---|---|---|
| **Gate 0 Lite** *(2-min unblock)* | `PSP.md` (North Star + Anti-Goals), concise `AGENTS.md`, and smoke `verify-<app>/SKILL.md` + `scripts/doctor.sh` | Required before regular feature, spec, or bug-fix work (empty greenfield repos defer `verify-<app>` to Slice 0) |
| **Gate 0 Full** *(factory-ready)* | Everything in Lite + `verify-<app>/features/README.md` (3–5 core user-POV feature maps), `docs/system-context.md`, `docs/code-map.md`, unified `docs/factory-cockpit.html`, `docs/cockpit/pr-notes/`, and trunk refresh CI | Required before `playbooks/factory-run.md`, `playbooks/repo-hardening.md`, or multi-PR automation |

- **Zero Mandatory Model Config:** `jstack` defaults everywhere to **`inherit`** (your active ADE model) with zero required `~/.config/jstack/models.yaml`. Add optional `.jstack/models.yaml` or `JSTACK_MODEL_*` env vars only if you want custom tier overrides.
- **No PSP or `verify-<app>` = Bootstrap first.** Already-present files are skipped idempotently. Pure read-only `"jstack help"` or `investigation` questions answer immediately while noting missing bootstrap items.

---

## Unified Architecture & Factory Cockpit (Zero Local Server)

Instead of noisy auto-generated file-count dumps or separate HTML dashboards that drift out of date, [`system-atlas`](./skills/system-atlas/SKILL.md) pairs a read-only fact collector (`gather_facts.py`) and JSON injector (`build_cockpit.py`) with **one unified single-HTML surface**:

- **System Architecture & Playbook Sequence Diagrams ([`docs/system-architecture.md`](./docs/system-architecture.md)):** 4-layer architecture diagram, the 4 Human Interrupt Gates (`Gate 0` Tiered Bootstrap → `Gate 3` Irreversible Prod Actions), and 6 Mermaid sequence diagrams covering Bootstrap, Feature + Prototype, AI Shift-Left, Autonomous `SWARM` Factory Run, Incident + Bug Fix, and Progressive Security Audit.
- **Unified Factory Cockpit & Visual System Explainer ([`docs/factory-cockpit.html`](./docs/factory-cockpit.html)):** One zero-server, offline-ready `file://` Variant B 6-tab deck (`Factory Status`, `Architecture`, `Factory Loop`, `Checks & Lints`, `Skills & Ops`, `Prototypes`) combining live repo health, pan/zoom infrastructure topology, interactive 7-stage loop tour, Execution-DAG Gantt simulator, 4 production lifecycle blueprints, 23-skill/24-playbook constellation (with live `<=180L` line budgets), 4-layer architecture & 6 playbook sequence steppers, clickable Suggested Next-Check plan modals, and a `localStorage`-persisted **2 AM Ownership Audit** with Reset/Clear.
- **Conflict-Free PR Notes (`docs/cockpit/pr-notes/*.json`):** Each PR appends one small JSON note instead of editing `docs/factory-cockpit.html` directly; post-merge trunk CI (`.github/workflows/refresh-cockpit.yml`) embeds live facts and PR notes automatically with zero parallel PR merge conflicts.
- **Per-PR Interactive Review Surface (`.audit/pr-<slug>-review.html`, gitignored):** Replaces line-by-line boilerplate diff skimming with touched boundaries, executed proofs, screenshots, and `Accept / Shift Left / Block` assumption triage with 1-click verdict export.

---

## Quick Start

1. **Bootstrap on first use (Lite or Full):** Run `node ~/src/jstack/scripts/init-repo.mjs --repo . --mode lite` (or `--mode full`) or say *"Init jstack"* / *"Bootstrap jstack"*. `jstack-mode` audits what exists and populates missing Gate 0 artifacts (**PSP**, **`verify-<app>`**, `AGENTS.md`, and for Full tier: feature maps, `docs/system-context.md`, `docs/code-map.md`, `docs/factory-cockpit.html`, and trunk sync CI).
2. **Start any non-trivial task with [`jstack-mode`](./skills/jstack-mode/SKILL.md):**
   - Product strategy: *"Use `jstack-mode` to create or evolve our Product Strategy Philosophy."*
   - Feature triage: *"Use `jstack-mode` to triage this customer request against our PSP (including Tech Credit)."*
   - Legacy repo hardening: *"Use `jstack-mode` (`repo-hardening`) to harden this repo and author `docs/factory-cockpit.html`."*
   - Prototype a fork: *"Use `jstack-mode` to prototype 3+ onboarding layouts as a single self-contained HTML file with persistent state."*
   - Spec + Execution DAG: *"Use `jstack-mode` to write an SDD vertical-slice PRD, visual Mermaid Execution DAG, `feature_list.json`, and holdout scenarios for billing."*
   - Post-deploy monitoring & incidents: *"Use `operate` to wire Sentry/CloudWatch/OTel instrumentation and poll production errors into an Incident Report."*
   - Understand what the factory built: *"Use `system-atlas` to run `gather_facts.py` + `build_cockpit.py` and refresh `docs/factory-cockpit.html` (or `.audit/pr-review.html`)."*
   - Ephemeral cloud sandbox: *"Use `cloud-dev-env` to scaffold a cloud-agnostic Terraform CDE for AWS and GCP with Claude Code and Codex over SSH."*

---

## All 23 Skills (`skills/`)

### Core Factory Skills (18)

| Skill | Purpose & Modes |
|---|---|
| [`jstack-mode`](./skills/jstack-mode/SKILL.md) | Unified PM + Architecture + Engineering + DevOps + Production Ops + Factory router, **First-Use Bootstrap & PSP/Verify Prerequisite Gate**, Main-Agent-First Execution-DAG concurrency rules, 31 principles (`principles/`), 24 playbooks (`playbooks/`), setup & help. |
| [`product-strategy-philosophy`](./skills/product-strategy-philosophy/SKILL.md) | `CREATE`, `APPLY` (L0→L3 Abstraction Laddering, 5-way Verdict + Tech Credit), and `EVOLVE & AUDIT` (PDRs, Assumptions Register, Codebase Drift Audit). |
| [`spec-prd`](./skills/spec-prd/SKILL.md) | `REFRAME` (domain vocabulary), `SHARPEN` (prompt deepening), `SPEC` (PSP-aligned vertical-slice SDD PRD, `feature_list.json`, independent Holdout Scenarios), and `PLAN` (visual Mermaid Execution DAG + Concurrency Table). |
| [`ai-native-organization`](./skills/ai-native-organization/SKILL.md) | 5-Step AI Maturity Ladder, 11 Swappable Software Factory Primitives, Process Power redesign, system-layer security, bifurcated FinOps, and 25 company case studies. |
| [`architect`](./skills/architect/SKILL.md) | `MICRO` (code boundaries, types, single state owner) + `SYSTEM` (Stage 0–3 evolution, Type 1/2 doors, DB/service trees, ADRs + `generate_adr.py`), plus `data-lifecycle.md` (zero-downtime migrations, `EXPLAIN ANALYZE`, PII/retention) and `api-contracts.md` (OpenAPI/Proto/GraphQL breaking diffs, `Sunset` headers, contract tests). |
| [`implement`](./skills/implement/SKILL.md) | Senior engineering code craft bridging architecture and verification: `FEATURE` (Make It Work -> Right -> Fast, Rule of Three, defensive defaults, mutex/locking safety, performance, `operate` OTel/Sentry/CloudWatch wiring), `TDD` (failing test first, behavior/property/mutation tests), `REFACTOR` (Strangler Fig, Dual-Write, subtract-before-add), `SCAFFOLD` (pure domain core, inward boundaries), plus on-demand guides for Python `asyncio`/FastAPI, TypeScript constructive typing, and custom linters (`ruff`, Python AST, `ast-grep`, ESLint, SQL). |
| [`ux-design`](./skills/ux-design/SKILL.md) | `DESIGN` + `CRITIQUE`, Anti-AI-Slop Manifesto, 8 aesthetic systems, OKLCH/Tailwind v4/DTCG tokens, AI-native UX patterns, WCAG 2.2 AA + 3 Python scripts. |
| [`security-auditor`](./skills/security-auditor/SKILL.md) | Progressive-disclosure 8-phase pentest (`SKILL.md` router + 6 on-demand `references/*.md`): secrets/git history, OWASP 2025, RSC/Server Actions, OWASP LLM & Agentic ASI01–10, MCP security, RAG ACLs, supply chain, IaC/CI OIDC, CVSS v4.0/KEV/EPSS reporting. |
| [`cloud-dev-env`](./skills/cloud-dev-env/SKILL.md) | Cloud-agnostic Terraform/OpenTofu IaC for ephemeral VM/microVM + one-time VPC and container/pod dev environments (AWS, GCP, Azure, K8s, Docker) with `env-ctl` supervisor, Digital Twins, OIDC/egress/OTel kill-switch controls, SSH/CLI agent dispatch, and `scaffold_cde.py`. |
| [`operate`](./skills/operate/SKILL.md) | Post-deploy production ops: `INSTRUMENT` (OTel + Sentry, CloudWatch, GCP Cloud Logging, Datadog wiring + PII scrubbing + SLO alerts), `MONITOR` (read-only telemetry polling -> structured Incident Reports), `TRIAGE` (rollback/kill-switch/canary halt), and `POSTMORTEM` (blameless RCA -> `compound` `SHIFT-LEFT`). |
| [`system-atlas`](./skills/system-atlas/SKILL.md) | Agent-authored single-HTML comprehension briefs, interactive statechart explainers, and agent context maps backed by `gather_facts.py`: `BRIEF` (`docs/factory-cockpit.html`), `PR-REVIEW` (`.audit/pr-<slug>-review.html`), `CONTEXT-MAP` (`docs/system-context.md` + `docs/code-map.md`), and `VISUAL-EXPLAINER` (using `formal-verification` `scripts/statechart`). |
| [`investigate`](./skills/investigate/SKILL.md) | Read-only codebase & context intelligence: `HOW`, `WHY`, `TEACH` (progressive diagrams), `BLAST-RADIUS` (5-level executed proof ladder), `RECALL`. |
| [`orchestrate`](./skills/orchestrate/SKILL.md) | ADE-agnostic Execution-DAG concurrency & 3-tier cross-vendor dispatch: `ARENA` (disposable-CDE option scouts returning Option Evidence Reports with zero main-repo writes), `SWARM` (Read-Only Scout fan-out OR explicit user-opt-in Writer `SWARM` with peer `SLICE-OWNER` rules & zero nested writers), `INTERROGATE` (high-risk execution-proven adversarial review). |
| [`verify`](./skills/verify/SKILL.md) | `CREATE-HARNESS` & `MAINTAIN-HARNESS` (`verify-<app>` + user-POV feature map), `TDD` (property/mutation/DST/shadow), `BENCHMARK` (7-question vetting), `LOAD-TEST` (open-loop `k6`/`Locust` baseline/ramp/spike/soak), `HOLDOUT-SCENARIOS`, `SWARM-QA`, and `REPO-EVAL`. |
| [`unslop`](./skills/unslop/SKILL.md) | Unified pre-review quality gate: `PROSE` (28 numbered rules + `text-scanner.js`), `UI` (`css-audit.js`), `CODE` (slopsquatting, gamed tests, silent fallbacks + `code-review.js`, `code_review_checklist.py`, `tech_debt_audit.py`), `NO-COMMENTS` (`comment-auditor`). |
| [`compound`](./skills/compound/SKILL.md) | Compound Engineering self-hardening: `SHIFT-LEFT` (single correction → immediate check), `CORRECT` (Architecture → Types/Lint/CI → Tests → Docs), `REFLECT` (session → skill updates), `PRUNE-PROSE` (blinded ablation). |
| [`communicate`](./skills/communicate/SKILL.md) | `CATCH-UP` (plain-English async decision brief + optional slide video), `TRAIL` (append-only formula-safe `show-me-your-work` TSV decision log via `scripts/log.sh` + cross-vendor review), `DOCS` (Diátaxis + Google + STE + Global English). |
| [`task-as-code`](./skills/task-as-code/SKILL.md) | Reusable, keyless Python SDK builder (`prepare_*_jobs`/`apply_*_results` disjoint shards, Core-Only/CLI/API, sandboxing + scaffold/validate scripts). |

### Domain Specialist Skills (5)

| Skill | When to Use |
|---|---|
| [`llm-agent-architect`](./skills/llm-agent-architect/SKILL.md) | Production LLM & agent platform architecture (prompt caching, RAG, MCP/A2A, durable execution, OTel GenAI + `pass^k` evals). |
| [`prompt-engineering`](./skills/prompt-engineering/SKILL.md) | Prompt creation, structured outputs, cache-friendly prefixes, reasoning vs. standard models, injection defense, DSPy/GEPA optimization. |
| [`machine-learning-engineer`](./skills/machine-learning-engineer/SKILL.md) | Full ML/DL lifecycle: tabular ML, PyTorch 2.x, LoRA/GRPO/RLVR, MLflow 3.x, DVC, vLLM/SGLang serving + 4 Python scripts. |
| [`chrome-developer`](./skills/chrome-developer/SKILL.md) | Chrome MV3 extensions, WebGPU, WebNN, Wasm 3.0, Chrome Built-in AI, Transformers.js/WebLLM, IndexedDB/PGlite + runnable demos. |
| [`formal-verification`](./skills/formal-verification/SKILL.md) | `CREATE` / `MAINTAIN` formal verification skills + `VISUALIZE` via bundled TLA+ (TLC) and Lean 4 (`scripts/statechart`) Mermaid compiler. |

---

## The 24 Playbooks (`skills/jstack-mode/playbooks/`)

- **Product Management & Strategy (5):** [`product-strategy`](./skills/jstack-mode/playbooks/product-strategy.md) · [`product-triage`](./skills/jstack-mode/playbooks/product-triage.md) · [`product-discovery`](./skills/jstack-mode/playbooks/product-discovery.md) · [`spec-and-scenarios`](./skills/jstack-mode/playbooks/spec-and-scenarios.md) · [`product-drift-audit`](./skills/jstack-mode/playbooks/product-drift-audit.md)
- **Engineering & Architecture (11):** [`ai-shift-left`](./skills/jstack-mode/playbooks/ai-shift-left.md) · [`repo-hardening`](./skills/jstack-mode/playbooks/repo-hardening.md) · [`investigation`](./skills/jstack-mode/playbooks/investigation.md) · [`feature`](./skills/jstack-mode/playbooks/feature.md) · [`bug-fix`](./skills/jstack-mode/playbooks/bug-fix.md) · [`refactoring`](./skills/jstack-mode/playbooks/refactoring.md) · [`db-migration`](./skills/jstack-mode/playbooks/db-migration.md) · [`prototype`](./skills/jstack-mode/playbooks/prototype.md) *(single self-contained `.html` file, zero local server, CDNs allowed, ≥3 distinct variants, `localStorage`/`IndexedDB` + Reset)* · [`performance`](./skills/jstack-mode/playbooks/performance.md) · [`visual-parity`](./skills/jstack-mode/playbooks/visual-parity.md) · [`multi-phase-plan`](./skills/jstack-mode/playbooks/multi-phase-plan.md)
- **Delivery, Ops & Factory (8):** [`opening-a-pr`](./skills/jstack-mode/playbooks/opening-a-pr.md) · [`pr-delivery`](./skills/jstack-mode/playbooks/pr-delivery.md) · [`release`](./skills/jstack-mode/playbooks/release.md) · [`incident-response`](./skills/jstack-mode/playbooks/incident-response.md) · [`factory-run`](./skills/jstack-mode/playbooks/factory-run.md) · [`session-handoff`](./skills/jstack-mode/playbooks/session-handoff.md) · [`custom-workflow`](./skills/jstack-mode/playbooks/custom-workflow.md) · [`skill-and-eval`](./skills/jstack-mode/playbooks/skill-and-eval.md)

---

## Validation

Run the repository validator after editing any skill, playbook, or doc:

```bash
node scripts/validate-jstack.mjs
```

Checks YAML frontmatter parity, internal relative links, playbook and principle references, manifest version parity, executable script syntax, and zero leftover IDE-lock-in or legacy `pstack` leaks across `skills/` and `agents/`.

---

## License

MIT (see [`LICENSE`](./LICENSE)). Built upon ideas from [pstack](https://github.com/cursor/plugins) and [agent-skills](https://github.com/jshearin01/agent-skills).
