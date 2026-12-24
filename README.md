# jstack

An **ADE-agnostic Product Management, Architecture, Engineering, DevOps, and Software Factory skill stack** — distilled from `pstack` and `agent-skills` into **21 cohesive, progressive-disclosure skills** inside a single flat [`skills/`](./skills/) folder, paired with a zero-server **[Per-Repo AI-Native Factory Cockpit](./docs/factory-cockpit.html)** and **[Per-PR Interactive Review Surface](./skills/system-atlas/SKILL.md)** updated automatically on every PR.

When AI makes writing code cheap, **product intent, strategy, architecture, environment legibility, cognitive ownership, and independent verification** become the bottleneck. `jstack` connects the full loop:

```text
Product Strategy Philosophy (PSP)
  → Discovery, L0→L3 Triage (+ Tech Credit) & Single-File HTML Prototypes (≥3 Variants)
  → Executable Vertical-Slice Specs (`spec-prd` + `feature_list.json` + Holdout Scenarios)
  → System/Code Architecture (`architect`) + UX (`ux-design`) + Security (`security-auditor`)
  → Ephemeral Terraform Cloud Dev Environments (`cloud-dev-env` + SSH/CLI Agent Dispatch)
  → Parallel Build, Adversarial Proof & Holdout/Swarm Verification (`orchestrate`, `unslop`, `verify`)
  → Per-Repo Factory Cockpit & PR Review Surfaces (`system-atlas`) + Async Decisions (`communicate`) → Shift Left (`compound`)
```

---

## Install (Works Across Every Coding Agent / ADE)

All 21 skills live in one flat [`skills/`](./skills/) directory following the Open Agent Skills (`SKILL.md`) format. Works with **Antigravity, Claude Code, Cursor, OpenAI Codex, OpenCode, Gemini CLI, and Windsurf** — zero generated duplicate trees.

```bash
git clone https://github.com/jshearin01/jstack.git ~/src/jstack

# Project-local install (universal open standard)
mkdir -p .agents && ln -s ~/src/jstack/skills .agents/skills

# Or user-global install
mkdir -p ~/.agents && ln -s ~/src/jstack/skills ~/.agents/skills
```

Both [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) and [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json) point directly at `./skills/` and `./agents/`. See [`docs/harness/README.md`](./docs/harness/README.md) for per-ADE capability mappings and multi-model panel setup.

---

## Per-Repo AI-Native Factory Cockpit & PR Review Surfaces (Zero Local Server)

Every repository using `jstack` maintains a single-file HTML dashboard updated automatically on each PR (`playbooks/opening-a-pr.md` & `playbooks/factory-run.md`):

- **Per-Repo Factory Cockpit (`docs/factory-cockpit.html` + `.jstack/factory-metrics.json`):** See the live dogfooded example for this repo at [`docs/factory-cockpit.html`](./docs/factory-cockpit.html). Open directly in any browser (`file://`) for a quick glance at:
  1. **AI-Native Factory Maturity Score (L1–L5) & 8-Stage `jstack` Loop** (showing which factory stages are Active, Partial, or Missing in *this* repo with 1-click next prompts).
  2. **Recent PR Updates, Commits & Decision Lineage** (PSP, ADR, PDR, TSV trails).
  3. **Live Architecture Graph & Lint Health** (real AST/import dependency map, active lint configs, and every surviving suppression with `file:line`).
  4. **Visual & Functional Reality** (`feature_list.json`, `verify-*/features/`, holdout scenarios, statecharts, UI screenshots & prototypes).
  5. **Team Habits & 2 AM Cognitive Ownership** (per-module 2 AM checklist, Shift-Left log, Tech Credit ledger, Repo Eval leaderboard — persisted in `localStorage` with **Export `factory-metrics.json`** and **Reset / Clear State**).
- **Per-PR Interactive Review Surface (`.audit/pr-<slug>-review.html`):** Replaces line-by-line boilerplate diff review with touched architecture boundaries, new code suppressions, Blast-Radius safety fact, screenshots/proofs, and `Accept / Shift Left / Block` assumption triage.

---

## Quick Start

1. **Configure (optional):** Ask your agent to run `jstack-mode` setup (`skills/jstack-mode/references/setup.md`) to map capability tiers in `~/.config/jstack/models.yaml` and check what factory primitives your repo already has.
2. **Start any non-trivial task with [`jstack-mode`](./skills/jstack-mode/SKILL.md):**
   - Product strategy: *"Use `jstack-mode` to create a Product Strategy Philosophy for this repo."*
   - Feature triage: *"Use `jstack-mode` to triage this customer request against our PSP (including Tech Credit)."*
   - Legacy repo hardening: *"Use `jstack-mode` (`repo-hardening`) to harden this repo and initialize `docs/factory-cockpit.html`."*
   - Prototype a fork: *"Use `jstack-mode` to prototype 3+ onboarding layouts as a single self-contained HTML file with persistent state."*
   - Spec + scenarios: *"Use `jstack-mode` to write an SDD vertical-slice PRD, `feature_list.json`, and holdout scenarios for billing."*
   - Refresh the team cockpit & PR review: *"Use `system-atlas` to update `.jstack/factory-metrics.json`, regenerate `docs/factory-cockpit.html`, and generate `.audit/pr-review.html`."*
   - Ephemeral cloud sandbox: *"Use `cloud-dev-env` to scaffold a cloud-agnostic Terraform CDE for AWS and GCP with Claude Code and Codex over SSH."*

---

## All 21 Skills (`skills/`)

### Core Factory Skills (16)

| Skill | Purpose & Modes |
|---|---|
| [`jstack-mode`](./skills/jstack-mode/SKILL.md) | Unified PM + Architecture + Engineering + DevOps + Factory router, **PSP-first gate**, 30 principles (`principles/`), 20 playbooks (`playbooks/`), setup & help. |
| [`product-strategy-philosophy`](./skills/product-strategy-philosophy/SKILL.md) | `CREATE`, `APPLY` (L0→L3 Abstraction Laddering, 5-way Verdict + Tech Credit), and `EVOLVE & AUDIT` (PDRs, Assumptions Register, Codebase Drift Audit). |
| [`spec-prd`](./skills/spec-prd/SKILL.md) | `REFRAME` (domain vocabulary), `SHARPEN` (prompt deepening), `SPEC` (PSP-aligned vertical-slice SDD PRD, `feature_list.json`, independent Holdout Scenarios), and `PLAN`. |
| [`ai-native-organization`](./skills/ai-native-organization/SKILL.md) | 5-Step AI Maturity Ladder, 11 Swappable Software Factory Primitives, Process Power redesign, system-layer security, bifurcated FinOps, and 25 company case studies. |
| [`architect`](./skills/architect/SKILL.md) | `MICRO` (code boundaries, types, single state owner) + `SYSTEM` (Stage 0–3 evolution, Type 1/2 doors, DB/service trees, ADRs + `generate_adr.py`). |
| [`ux-design`](./skills/ux-design/SKILL.md) | `DESIGN` + `CRITIQUE`, Anti-AI-Slop Manifesto, 8 aesthetic systems, OKLCH/Tailwind v4/DTCG tokens, AI-native UX patterns, WCAG 2.2 AA + 3 Python scripts. |
| [`security-auditor`](./skills/security-auditor/SKILL.md) | 8-phase pentest: secrets/git history, OWASP 2025, RSC/Server Actions, OWASP LLM & Agentic ASI01–10 (delegated identities, write-only OTel, kill switches), MCP security, RAG ACLs, supply chain, IaC/CI OIDC. |
| [`cloud-dev-env`](./skills/cloud-dev-env/SKILL.md) | Cloud-agnostic Terraform/OpenTofu IaC for ephemeral VM/microVM + one-time VPC and container/pod dev environments (AWS, GCP, Azure, K8s, Docker) with `env-ctl` supervisor, Digital Twins, OIDC/egress/OTel kill-switch controls, SSH/CLI agent dispatch, and `scaffold_cde.py`. |
| [`system-atlas`](./skills/system-atlas/SKILL.md) | Per-repo comprehension & factory visibility updated every PR: `COCKPIT` (`docs/factory-cockpit.html` + `.jstack/factory-metrics.json` via `generate_cockpit.py`) and `PR-REVIEW` (`.audit/pr-review.html` via `generate_pr_review.py`). |
| [`investigate`](./skills/investigate/SKILL.md) | Read-only codebase & context intelligence: `HOW`, `WHY`, `TEACH` (progressive diagrams), `BLAST-RADIUS` (5-level executed proof ladder), `RECALL`. |
| [`orchestrate`](./skills/orchestrate/SKILL.md) | ADE-agnostic multi-agent parallelism with Topology Selector & 3-tier cross-vendor fallback: `ARENA` (bakeoff + cross-judge + graft), `SWARM` (slices/races), `INTERROGATE` (execution-proven adversarial review). |
| [`verify`](./skills/verify/SKILL.md) | `CREATE-HARNESS` & `MAINTAIN-HARNESS` (`verify-<app>` + user-POV feature map), `TDD` (property/mutation/DST/shadow), `BENCHMARK` (7-question vetting), `HOLDOUT-SCENARIOS`, `SWARM-QA`, and `REPO-EVAL`. |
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

## The 20 Playbooks (`skills/jstack-mode/playbooks/`)

- **Product Management & Strategy (5):** [`product-strategy`](./skills/jstack-mode/playbooks/product-strategy.md) · [`product-triage`](./skills/jstack-mode/playbooks/product-triage.md) · [`product-discovery`](./skills/jstack-mode/playbooks/product-discovery.md) · [`spec-and-scenarios`](./skills/jstack-mode/playbooks/spec-and-scenarios.md) · [`product-drift-audit`](./skills/jstack-mode/playbooks/product-drift-audit.md)
- **Engineering & Architecture (9):** [`repo-hardening`](./skills/jstack-mode/playbooks/repo-hardening.md) · [`investigation`](./skills/jstack-mode/playbooks/investigation.md) · [`feature`](./skills/jstack-mode/playbooks/feature.md) · [`bug-fix`](./skills/jstack-mode/playbooks/bug-fix.md) · [`refactoring`](./skills/jstack-mode/playbooks/refactoring.md) · [`prototype`](./skills/jstack-mode/playbooks/prototype.md) *(single self-contained `.html` file, zero local server, CDNs allowed, ≥3 distinct variants, `localStorage`/`IndexedDB` + Reset)* · [`performance`](./skills/jstack-mode/playbooks/performance.md) · [`visual-parity`](./skills/jstack-mode/playbooks/visual-parity.md) · [`multi-phase-plan`](./skills/jstack-mode/playbooks/multi-phase-plan.md)
- **Delivery, Factory & Meta (6):** [`opening-a-pr`](./skills/jstack-mode/playbooks/opening-a-pr.md) · [`pr-delivery`](./skills/jstack-mode/playbooks/pr-delivery.md) · [`factory-run`](./skills/jstack-mode/playbooks/factory-run.md) · [`session-handoff`](./skills/jstack-mode/playbooks/session-handoff.md) · [`custom-workflow`](./skills/jstack-mode/playbooks/custom-workflow.md) · [`skill-and-eval`](./skills/jstack-mode/playbooks/skill-and-eval.md)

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
