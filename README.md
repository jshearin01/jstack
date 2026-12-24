# jstack

An **ADE-agnostic Product Management, Architecture, Engineering, DevOps, and Software Factory skill stack** — distilled from `pstack` and `agent-skills` into **20 cohesive, progressive-disclosure skills** inside a single flat [`skills/`](./skills/) folder.

When AI makes writing code cheap, **product intent, strategy, architecture, environment legibility, and independent verification** become the bottleneck. `jstack` connects the full loop:

```text
Product Strategy Philosophy (PSP)
  → Discovery, L0→L3 Triage & Single-File HTML Prototypes
  → Executable Vertical-Slice Specs (`spec-prd` + `feature_list.json` + Holdout Scenarios)
  → System/Code Architecture (`architect`) + UX (`ux-design`) + Security (`security-auditor`)
  → Ephemeral Terraform Cloud Dev Environments (`cloud-dev-env` + SSH/CLI Agent Dispatch)
  → Parallel Build, Adversarial Proof & Holdout Verification (`orchestrate`, `unslop`, `verify`)
  → Async Human Decisions (`communicate` CATCH-UP/TRAIL) → Compound & Drift Gardening (`compound`)
```

---

## Install (Works Across Every Coding Agent / ADE)

All 20 skills live in one flat [`skills/`](./skills/) directory following the Open Agent Skills (`SKILL.md`) format. Works with **Antigravity, Claude Code, Cursor, OpenAI Codex, OpenCode, Gemini CLI, and Windsurf** — zero generated duplicate trees.

```bash
git clone https://github.com/jshearin01/jstack.git ~/src/jstack

# Project-local install (universal open standard)
mkdir -p .agents && ln -s ~/src/jstack/skills .agents/skills

# Or user-global install
mkdir -p ~/.agents && ln -s ~/src/jstack/skills ~/.agents/skills
```

Both [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) and [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json) point directly at `./skills/` and `./agents/`. See [`docs/harness/README.md`](./docs/harness/README.md) for per-ADE capability mappings and multi-model panel setup.

---

## Quick Start

1. **Configure (optional):** Ask your agent to run `jstack-mode` setup (`skills/jstack-mode/references/setup.md`) to map capability tiers in `~/.config/jstack/models.yaml` and check what factory primitives your repo already has.
2. **Start any non-trivial task with [`jstack-mode`](./skills/jstack-mode/SKILL.md):**
   - Product strategy: *"Use `jstack-mode` to create a Product Strategy Philosophy for this repo."*
   - Feature triage: *"Use `jstack-mode` to triage this customer request against our PSP."*
   - Prototype a fork: *"Use `jstack-mode` to prototype 3 onboarding layouts as a single self-contained HTML file I can open in my browser."*
   - Spec + scenarios: *"Use `jstack-mode` to write an SDD vertical-slice PRD, `feature_list.json`, and holdout scenarios for billing."*
   - Ephemeral cloud sandbox: *"Use `cloud-dev-env` to scaffold a cloud-agnostic Terraform CDE for AWS and GCP with Claude Code and Codex over SSH."*
   - Ship a feature/fix: *"Use `jstack-mode` to build Slice 1, prove it live, and open a PR."*

---

## All 20 Skills (`skills/`)

### Core Factory Skills (15)

| Skill | Purpose & Modes |
|---|---|
| [`jstack-mode`](./skills/jstack-mode/SKILL.md) | Unified PM + Architecture + Engineering + DevOps + Factory router, **PSP-first gate**, 30 principles (`principles/`), 19 playbooks (`playbooks/`), setup & help. |
| [`product-strategy-philosophy`](./skills/product-strategy-philosophy/SKILL.md) | `CREATE`, `APPLY` (L0→L3 Abstraction Laddering, 5-way Verdict), and `EVOLVE & AUDIT` (PDRs, Assumptions Register, Codebase Drift Audit). |
| [`spec-prd`](./skills/spec-prd/SKILL.md) | `REFRAME` (domain vocabulary), `SHARPEN` (prompt deepening), `SPEC` (PSP-aligned vertical-slice SDD PRD, `feature_list.json`, independent Holdout Scenarios), and `PLAN`. |
| [`ai-native-organization`](./skills/ai-native-organization/SKILL.md) | 5-Step AI Maturity Ladder, 11 Swappable Software Factory Primitives, Process Power redesign, system-layer security, bifurcated FinOps, and 25 company case studies. |
| [`architect`](./skills/architect/SKILL.md) | `MICRO` (code boundaries, types, single state owner) + `SYSTEM` (Stage 0–3 evolution, Type 1/2 doors, DB/service trees, ADRs + `generate_adr.py`). |
| [`ux-design`](./skills/ux-design/SKILL.md) | `DESIGN` + `CRITIQUE`, Anti-AI-Slop Manifesto, 8 aesthetic systems, OKLCH/Tailwind v4/DTCG tokens, AI-native UX patterns, WCAG 2.2 AA + 3 Python scripts. |
| [`security-auditor`](./skills/security-auditor/SKILL.md) | 8-phase pentest: secrets/git history, OWASP 2025, RSC/Server Actions, OWASP LLM & Agentic ASI01–10, MCP security, RAG ACLs, supply chain/slopsquatting, IaC/CI OIDC. |
| [`cloud-dev-env`](./skills/cloud-dev-env/SKILL.md) | Cloud-agnostic Terraform/OpenTofu IaC for ephemeral VM/microVM + one-time VPC and container/pod dev environments (AWS, GCP, Azure, K8s, Docker) with `env-ctl` supervisor, Digital Twins, OIDC/egress controls, SSH/CLI agent dispatch, and `scaffold_cde.py`. |
| [`investigate`](./skills/investigate/SKILL.md) | Read-only codebase & context intelligence: `HOW`, `WHY`, `TEACH` (progressive diagrams), `BLAST-RADIUS` (5-level executed proof ladder), `RECALL`. |
| [`orchestrate`](./skills/orchestrate/SKILL.md) | ADE-agnostic multi-agent parallelism (3-tier cross-vendor fallback): `ARENA` (bakeoff + cross-judge + graft), `SWARM` (slices/races), `INTERROGATE` (execution-proven adversarial review). |
| [`verify`](./skills/verify/SKILL.md) | `CREATE-HARNESS` & `MAINTAIN-HARNESS` (project-local `verify-<app>` + user-POV feature map), `TDD` (+ property/mutation testing), `BENCHMARK` (7-question vetting), `HOLDOUT-SCENARIOS`. |
| [`unslop`](./skills/unslop/SKILL.md) | Unified pre-review quality gate: `PROSE` (28 numbered rules + `text-scanner.js`), `UI` (`css-audit.js`), `CODE` (slopsquatting, gamed tests, silent fallbacks + `code-review.js`, `code_review_checklist.py`, `tech_debt_audit.py`), `NO-COMMENTS` (`comment-auditor`). |
| [`compound`](./skills/compound/SKILL.md) | Compound Engineering self-hardening: `CORRECT` (Architecture → Types/Lint/CI → Tests → Docs), `REFLECT` (session → skill updates), `PRUNE-PROSE` (blinded ablation). |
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

## The 19 Playbooks (`skills/jstack-mode/playbooks/`)

- **Product Management & Strategy (5):** [`product-strategy`](./skills/jstack-mode/playbooks/product-strategy.md) · [`product-triage`](./skills/jstack-mode/playbooks/product-triage.md) · [`product-discovery`](./skills/jstack-mode/playbooks/product-discovery.md) · [`spec-and-scenarios`](./skills/jstack-mode/playbooks/spec-and-scenarios.md) · [`product-drift-audit`](./skills/jstack-mode/playbooks/product-drift-audit.md)
- **Engineering & Architecture (8):** [`investigation`](./skills/jstack-mode/playbooks/investigation.md) · [`feature`](./skills/jstack-mode/playbooks/feature.md) · [`bug-fix`](./skills/jstack-mode/playbooks/bug-fix.md) · [`refactoring`](./skills/jstack-mode/playbooks/refactoring.md) · [`prototype`](./skills/jstack-mode/playbooks/prototype.md) *(always outputs a single self-contained `.html` file openable directly in any browser)* · [`performance`](./skills/jstack-mode/playbooks/performance.md) · [`visual-parity`](./skills/jstack-mode/playbooks/visual-parity.md) · [`multi-phase-plan`](./skills/jstack-mode/playbooks/multi-phase-plan.md)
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
