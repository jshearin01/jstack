# `jstack` System Architecture & Playbook Sequence Diagrams

> Architectural blueprint of `jshearin01/jstack`: how one portable flat skill tree orchestrates Product Management, Architecture, Engineering, Security, DevOps, and Production Ops across 7 coding agents (ADEs) with deterministic mechanical gates and zero vendor lock-in.
>
> Pair with [`system-context.md`](system-context.md) (runtime profile & scale), [`code-map.md`](code-map.md) (auto-generated module map), and [`factory-cockpit.html`](factory-cockpit.html) (unified zero-server Factory Cockpit & interactive Visual System Explainer).

---

## 1. High-Level 4-Layer Architecture

`jstack` separates **portable agent guidance** from **execution concurrency**, **mechanical verification**, and **human comprehension surfaces**. Every coding agent loads the exact same [`skills/`](../skills/) directory—no generated per-IDE forks.

```mermaid
flowchart TB
  subgraph L1["Layer 1: ADE Host & Portable Control Plane (7 ADEs)"]
    ADE["Coding Agent Host<br/>Antigravity · Claude Code · Cursor · Codex · OpenCode · Gemini CLI · Windsurf"]
    ROUTER["jstack-mode Front Door<br/>SKILL.md · 31 Principles · 24 Playbooks · Tiered Gate 0"]
    SKILLS["23 Progressive-Disclosure Skills (all <=180L)<br/>18 Core Factory + 5 Domain Specialists<br/>(SKILL.md routers + on-demand references/)"]
    MANIFESTS["Synced Plugin Manifests & Rules<br/>plugin.json · .claude-plugin · .cursor-plugin · AGENTS.md"]
    ADE --> ROUTER
    ROUTER --> SKILLS
    MANIFESTS --> ADE
  end

  subgraph L2["Layer 2: Execution-DAG Concurrency & Isolation Runtime"]
    MAIN["Main Agent (Default Serial · inherit model)<br/>Owns mental model, target code reading & production writes"]
    SCOUT["ROLE: SCOUT (Leaf, Zero Main-Repo Writes)<br/>ARENA CDE spikes · External research · Holdout QA · INTERROGATE"]
    SLICE["ROLE: SLICE-OWNER (Explicit Opt-In SWARM Only)<br/>Peer writer in isolated git worktree / CDE · Zero nested writers"]
    MAIN -->|"ARENA / Research / Non-author QA"| SCOUT
    MAIN -.->|"User-approved disjoint DAG lanes"| SLICE
    SLICE -->|"Max 2-3 depth-1 scouts"| SCOUT
  end

  subgraph L3["Layer 3: Mechanical Verification, Security & Telemetry Gates"]
    VAL["Deterministic Repo & Code Gates<br/>validate-jstack.mjs · audit-pipeline-locks.mjs · init-repo.mjs · verify-&lt;app&gt;"]
    SEC["Security & Anti-Slop Audits<br/>security-auditor (6 refs) · unslop (.unslop-allowlist) · design_audit.py · css-audit.js"]
    OPS["Production Telemetry & Shift-Left Immunity<br/>operate (OTel/Sentry/CloudWatch/GCP/Datadog) -> compound"]
  end

  subgraph L4["Layer 4: Unified Cockpit, Conflict-Free PR Notes & Cloud Delivery"]
    ATLAS["system-atlas (gather_facts.py + build_cockpit.py)<br/>docs/system-context.md · docs/code-map.md<br/>Unified docs/factory-cockpit.html · docs/cockpit/pr-notes/"]
    GIT["Git Worktrees, CAS Merge & Trunk Sync<br/>refresh-cockpit.yml · --match-head-commit · SHA Fence · SBOM/SLSA"]
    CDE["Ephemeral Cloud Dev Environments<br/>cloud-dev-env (Terraform/OpenTofu + Digital Twins + TTL)"]
  end

  ROUTER --> MAIN
  MAIN --> VAL
  MAIN --> SEC
  SCOUT --> CDE
  SLICE --> CDE
  VAL --> GIT
  SEC --> GIT
  MAIN --> ATLAS
  GIT --> OPS
  OPS -->|"Shift-Left Check"| VAL
```

### Core Architectural Properties

1. **Single Flat `skills/` Source of Truth:** All 23 skills live under `skills/<name>/SKILL.md` (`<= 180` lines each, enforced mechanically) with YAML `name:` matching the folder name and three fully parity-checked manifests (`plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`). Subagents default to `inherit` (active ADE model), with optional `.jstack/models.yaml` or `JSTACK_MODEL_*` env var overrides—never hardcoded editor tool names or vendor model slugs.
2. **Progressive Disclosure (`guard-the-context-window`):** Every skill keeps `SKILL.md` at or below 180 lines (`validate-jstack.mjs` §1) and loads focused sibling `references/*.md` files strictly when the active diff or tech stack requires them.
3. **Main-Agent-First Execution DAG (`worker.md`):**
   - **Main Agent (Default):** Reads target code directly, preserves hot context, and writes production code serially unless parallel lanes beat serial coordination overhead.
   - **`ROLE: SCOUT` (Default Subagent):** Strictly read-only on the main repo and strictly leaf (no child subagents). Used for noisy logs/external docs, disposable-CDE `ARENA` option bakeoffs, and non-author `HOLDOUT-SCENARIOS` / `INTERROGATE` proofs.
   - **`ROLE: SLICE-OWNER` (Explicit User Opt-In Only):** Runs in an isolated git worktree or ephemeral `cloud-dev-env` on disjoint files after the operator approves a Mermaid Execution DAG. Converges at a main-agent Join Barrier verified with `git range-diff`.
4. **Single Unified Comprehension Surface (`system-atlas`):** `gather_facts.py` extracts grounded repository facts and generates `docs/code-map.md`. `build_cockpit.py` injects live counts and conflict-free append-only `docs/cockpit/pr-notes/*.json` directly into one unified zero-server `docs/factory-cockpit.html` (combining the live Factory Cockpit and interactive Visual System Explainer with zero dual-doc drift). Post-merge `.github/workflows/refresh-cockpit.yml` refreshes trunk automatically.

---

## 2. The Four Human Interrupt & Safety Gates

Every playbook enforces four non-negotiable gates so agents stay autonomous on reversible work while humans retain product intent, verification ownership, and irreversible-action control:

| Gate | Trigger | Required Before Proceeding | Mechanical Enforcer |
|---|---|---|---|
| **Gate 0: Tiered Repo Bootstrap (Lite / Full)** | `install/init/bootstrap/start jstack` OR any repo missing PSP or `verify-*` harness | Run `scripts/init-repo.mjs --mode lite\|full` + [`skills/jstack-mode/references/setup.md`](../skills/jstack-mode/references/setup.md). **Lite** (PSP + `AGENTS.md` + smoke `verify-<app>`) unblocks regular coding; **Full** adds feature maps, context/code maps, unified `docs/factory-cockpit.html`, and trunk sync CI | [`scripts/validate-jstack.mjs`](../scripts/validate-jstack.mjs) (§4) + [`scripts/init-repo.mjs`](../scripts/init-repo.mjs) |
| **Gate 1: Pre-Implementation Approval** | Any feature, UI change, refactor, scaffold, or schema migration | Explicit human approval of a **final single-HTML prototype** (≥3 variants) OR **final design/spec document** (+ optional Writer `SWARM` opt-in). Trivial 1-file bug fixes/typos may proceed after reproducing root cause | [`skills/jstack-mode/SKILL.md`](../skills/jstack-mode/SKILL.md) |
| **Gate 2: Human Merge & Release** | Ready PR or versioned release cut | All local + CI checks green (`validate.yml`), conflict-free `docs/cockpit/pr-notes/<slug>.json` appended, Per-PR Review Surface generated when non-trivial, then pause for explicit merge/release sign-off | [`AGENTS.md`](../AGENTS.md) + [`.github/workflows/validate.yml`](../.github/workflows/validate.yml) |
| **Gate 3: Irreversible Production Writes** | Prod rollback, traffic shift, force-push, data delete, billing/security policy change | Explicit human authorization + monotonic SHA ancestry fence (`merge-and-deploy-safety.md`) | [`scripts/audit-pipeline-locks.mjs`](../scripts/audit-pipeline-locks.mjs) + [`merge-and-deploy-safety.md`](../skills/jstack-mode/references/merge-and-deploy-safety.md) |

---

## 3. Playbook Sequence Diagrams

### 3.1 Tiered First-Use Bootstrap (`install / init / bootstrap / start jstack` or Unbootstrapped Repo)

Triggered automatically on first use or whenever a repo lacks a PSP or `verify-<app>` harness. Runs `scripts/init-repo.mjs` deterministically first, then completes missing Lite or Full prerequisites.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant JM as jstack-mode (setup.md)
  participant CLI as scripts/init-repo.mjs
  participant PSP as product-strategy-philosophy
  participant ATL as system-atlas
  participant REPO as Target Repo & CI

  Op->>JM: "Init / install / bootstrap / start jstack" (or first task)
  JM->>CLI: Run init-repo.mjs --repo . --mode lite|full (idempotent)
  CLI->>REPO: Scaffold missing Gate 0 files (skip existing)
  JM->>Op: Confirm Lite vs Full tier (model defaults to active ADE inherit)

  alt Missing or draft PSP (docs/psp/ or PSP.md)
    JM->>PSP: Run CREATE mode
    PSP->>Op: Propose North Star, Anti-Goals, Even-Overs & Taste Bars
    Op-->>PSP: Approve PSP (Gate 0)
    PSP->>REPO: Write docs/psp/ or PSP.md
  end

  JM->>REPO: Run verify-<app> doctor.sh (and build 3-5 feature maps in Full tier)

  alt Full Tier (factory-run / repo-hardening)
    JM->>ATL: Run gather_facts.py --mode codemap + build_cockpit.py
    ATL->>REPO: Write docs/system-context.md, docs/code-map.md, unified docs/factory-cockpit.html
    JM->>REPO: Wire SHA-pinned validate.yml + post-merge refresh-cockpit.yml
  end

  JM-->>Op: Bootstrap Exit Gate passed -> ready for jstack playbooks
```

---

### 3.2 Feature & Single-HTML Prototype Delivery (`feature.md` + `prototype.md` + `opening-a-pr.md`)

Default serial main-agent loop with Gate 0 prerequisite check, single-HTML 3-variant prototyping for UI/UX forks, Gate 1 Pre-Implementation Approval, live verification, and mandatory PR cockpit refresh.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant JM as Main Agent (jstack-mode)
  participant SPEC as architect / spec-prd / prototype
  participant IMP as implement + ux-design
  participant QA as verify + unslop + security-auditor
  participant ATL as system-atlas + GitHub PR

  Op->>JM: Request new feature or UI workflow
  JM->>JM: Gate 0 Check (PSP + verify-<app> + context/code maps present)
  JM->>SPEC: Check PSP Anti-Goals; read target files directly via code-map.md
  alt UI or interactive product fork
    SPEC->>Op: Deliver single file:// HTML mockup (>=3 variants, localStorage + Reset)
  else Non-UI feature or architecture change
    SPEC->>Op: Deliver vertical-slice PRD/spec + Mermaid Execution DAG + proof plan
  end
  Op-->>JM: Gate 1 Approval (pick variant / approve spec & serial vs SWARM)

  JM->>IMP: Build directly (Work -> Right -> Fast + OTel/Sentry instrumentation)
  JM->>QA: Run verify-<app> live proof, unslop (CODE/UI/NO-COMMENTS), security-auditor
  QA-->>JM: Proof receipts pass (or shift-left defect via compound)
  JM->>ATL: Update docs/factory-cockpit.html + generate .audit/pr-review.html
  JM->>ATL: Push branch & open PR (<=40-line briefing + CI validate)
  ATL-->>Op: Green CI + Review Surface -> Gate 2 Human Merge Approval
```

---

### 3.3 AI-Native Shift-Left Feature (`ai-shift-left.md`)

Starts every AI-enabled feature on the lowest sufficient compute tier (`L0` deterministic code → `L4` agentic loop), builds golden evals first, wires I/O + confidence logging, and distills proven trajectories left into cheaper code/ML.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant JM as Main Agent (ai-shift-left)
  participant LLM as llm-agent-architect
  participant EVAL as verify (Golden Evals)
  participant IMP as implement + operate
  participant CMP as compound (SHIFT-LEFT)

  Op->>JM: Build AI-powered workflow or classifier
  JM->>LLM: Classify on Compute Ladder (L0 Code -> L1 Rules -> L2 ML -> L3 Prompt -> L4 Agent)
  JM->>EVAL: Build golden eval dataset + deterministic graders BEFORE writing prompts/code
  JM->>Op: Present Compute Tier choice, eval harness & latency/cost budget (Gate 1)
  Op-->>JM: Approve design & eval threshold
  JM->>IMP: Implement behind gateway + schema validation + confidence/I/O OTel logging
  IMP->>EVAL: Run eval suite (pass^k consistency + cost/p95 gates)
  Note over IMP,CMP: Production trajectories accumulate high-confidence labeled data
  IMP->>CMP: Distill repeated L4/L3 trajectories left into L2 classifier or L0 deterministic rules
  CMP-->>Op: Lower token cost/latency proven against same golden eval suite
```

---

### 3.4 Autonomous Software Factory Run with Opt-In `SWARM` (`factory-run.md` + `orchestrate`)

Shows how `jstack` executes multi-slice work safely: blocking contracts land serially in the main agent first, parallel `ROLE: SLICE-OWNER` writers activate *only* on explicit user opt-in over disjoint files, and non-author `ROLE: SCOUT` verifiers grade holdout scenarios independently.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant MAIN as Main Agent (Coordinator)
  participant S1 as SLICE-OWNER A (Worktree/CDE)
  participant S2 as SLICE-OWNER B (Worktree/CDE)
  participant QA as Non-Author ROLE: SCOUT
  participant CI as GitHub CI & Cockpit

  Op->>MAIN: Approve PRD, Execution DAG & opt-in Writer SWARM lanes (Gate 1)
  MAIN->>MAIN: Gate 0 check + verify merge/deploy locks (CAS, SHA fence)
  MAIN->>MAIN: C1/C2 Serial: freeze DB schemas, types & API contracts

  par Disjoint Parallel Lanes (Zero Nested Writers)
    MAIN->>S1: Kickoff (worker.md + ROLE: SLICE-OWNER + Owns/Do-Not-Touch)
    S1->>S1: implement + verify-<app> + unslop (max 2 fix rounds)
    S1-->>MAIN: Committed branch + TSV trail log
  and
    MAIN->>S2: Kickoff (worker.md + ROLE: SLICE-OWNER + Owns/Do-Not-Touch)
    S2->>S2: implement + verify-<app> + unslop (max 2 fix rounds)
    S2-->>MAIN: Committed branch + TSV trail log
  end

  MAIN->>MAIN: Join Barrier: integrate branches + git range-diff conflict check
  MAIN->>QA: Spawn fresh ROLE: SCOUT (zero main-repo writes)
  QA->>QA: Run HOLDOUT-SCENARIOS + INTERROGATE + security-auditor on live app
  QA-->>MAIN: Independent verdict + satisfaction score
  MAIN->>CI: Update docs/factory-cockpit.html + PR Review HTML + destroy CDEs
  MAIN-->>Op: Deliver CATCH-UP brief & PRs -> Gate 2 Human Merge Approval
```

---

### 3.5 Production Incident Response & Bug Fix (`incident-response.md` + `bug-fix.md`)

Connects live production telemetry (`operate`) to rapid stabilization (Gate 3), scientific root-cause reproduction (`Root cause: X because Y`), failing-test-first TDD, and permanent `compound` shift-left immunity.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant OPS as operate (MONITOR / TRIAGE)
  participant JM as Main Agent (bug-fix)
  participant VER as verify (TDD / Repro)
  participant CMP as compound (SHIFT-LEFT)

  Op->>OPS: Poll production telemetry (Sentry / CloudWatch / GCP / Datadog)
  OPS-->>Op: Structured INC-NNN Report (blast radius, GIT_SHA, redacted traces)
  Op-->>OPS: Gate 3 Approval: rollback immutable digest or flip flag kill switch
  OPS->>OPS: Stabilize production & verify /ready + error rate drop

  JM->>VER: Reproduce defect on real surface -> prove "Root cause: X because Y"
  VER->>VER: Write smallest failing behavior test (confirm fails for exact reason)
  JM->>JM: Implement smallest root-cause fix across all instances (Gate 1 if multi-file)
  VER-->>JM: Before/after proof passes on same surface + unslop clean
  JM->>OPS: Write blameless postmortem linked to INC-NNN
  JM->>CMP: Encode failure class as permanent lint, type, CI check, or burn-rate alert
  CMP-->>Op: PR with cockpit update + permanent regression immunity -> Gate 2
```

---

### 3.6 Progressive-Disclosure Security Audit (`security-auditor`)

Loads only the relevant security reference modules after Phase 1 reconnaissance so context stays lean while covering OWASP 2025, RSC, APIs, LLM/Agentic ASI01–10, MCP, supply chain, and IaC/CI.

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant SEC as security-auditor (SKILL.md)
  participant REFS as references/*.md (On-Demand)
  participant TOOLS as Scanners (gitleaks / osv / trivy / semgrep)
  participant CMP as compound (SHIFT-LEFT)

  Op->>SEC: "Security audit" / pre-PR or pre-release security sweep
  SEC->>SEC: Phase 1 Recon: map stack, entry points & trust boundaries
  SEC->>REFS: Always load secrets-and-scanners.md (Phase 2)
  SEC->>TOOLS: Scan working tree + git history for exposed keys/credentials

  par Load Only Matching Stack References
    SEC->>REFS: Frontend/RSC present? -> frontend-and-rsc.md (Phase 3)
    SEC->>REFS: Backend/API present? -> backend-and-api.md (Phase 4)
    SEC->>REFS: LLM/Agent/MCP present? -> ai-llm-and-mcp.md (Phase 5)
    SEC->>REFS: Deps/Docker/CI/IaC present? -> supply-chain-and-infra.md (Phases 6-7)
  end

  SEC->>REFS: Load reporting-and-triage.md (Phase 8: CVSS v4.0 + CISA KEV + EPSS)
  SEC-->>Op: Executive summary, prioritized findings + positive security findings
  Op-->>CMP: Convert recurring vuln classes into permanent CI/AST lints
```

---

## 4. Related Architecture & Reference Docs

- **Unified Factory Cockpit & Visual System Explainer:** [`docs/factory-cockpit.html`](factory-cockpit.html) *(zero-server single HTML, synced by `build_cockpit.py` from `docs/cockpit/pr-notes/*.json`)*
- **Runtime Profile & Invariants:** [`docs/system-context.md`](system-context.md)
- **Auto-Generated Module & Symbol Map:** [`docs/code-map.md`](code-map.md)
- **Gate 0 Scaffolder CLI:** [`scripts/init-repo.mjs`](../scripts/init-repo.mjs)
- **Multi-ADE Capability Matrix:** [`docs/harness/README.md`](harness/README.md)
- **Product Strategy Philosophy:** [`PSP.md`](../PSP.md)
