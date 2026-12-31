# AI-Native Organization: Eight Principles & Working Protocol

Detailed principles and consulting protocol extracted from `../SKILL.md`.

## Eight Non-Negotiable Principles

### 1. Measure Behaviors and Outcomes, Never Seats or Vanity Activity
95% license adoption produces 0% organizational velocity when teams only bolt autocomplete onto legacy workflows. Never celebrate prompt counts, token leaderboards, or custom-bot counts in isolation. Track **production code survival rate**, **change failure / revert rate**, **cycle time**, **p95/p99 tail resolution quality**, and **direct business/P&L outcomes**.

### 2. Redesign for Process Power, Not 20% Faster Legacy Steps
Speeding up an unchanged workflow is a floor raiser. When drafting, research, synthesis, or integration becomes 10-100x cheaper and faster, **reorder the workflow itself**: move work earlier in the funnel, parallelize previously serial steps, and design explicitly for **Hybrid Human-AI strengths** (automate repetitive toil; keep humans where empathy, taste, trust, and high-stakes judgment create the moat).

### 3. Harness Engineering & Closed-Loop Verification Beat Raw Prompting
LLMs are the first engineering material with variance. Never stop at "output generated." Give every agent a **closed verification loop** (types, linters, unit/integration tests, browser/API E2E checks, golden evals), a **concise repo map** (`AGENTS.md` ~100 lines pointing to versioned `docs/`), and **mechanical boundary enforcement** whose errors teach the agent how to fix violations.

### 4. Compound Every Lesson Into Permanent Organizational Memory
Ad-hoc chat prompting evaporates when the tab closes. Practice **Compound Engineering (`Plan -> Work -> Review -> Compound`)** and the **Agent Development Life Cycle (`ADLC: no fix without a test`)**: every bug, bad production transcript, or PR review correction becomes a permanent regression test, linter rule, `BrainLift` entry, or shared Skill. Keep boundaries crisp: **`AGENTS.md` onboards, Skills describe repeatable workflows, MCP tools act.**

### 5. Enforce Safety at the System Layer, Never the Prompt Layer
Never rely on polite prompt instructions ("please do not touch production") to protect data or systems. Security and compliance must be enforced by **hard infrastructure boundaries**: isolated sandboxes, separate dev/prod databases, short-lived **OIDC agent identities** with least-privilege scopes, zero production-write secrets in coding environments, read-only plan modes, and deterministic approval gates for irreversible actions.

### 6. Bifurcate AI FinOps: Fund Developer Leverage, Engineer Runtime Economics
There is a ~4,500x price spread between the cheapest production models and frontier reasoning models. Treat the two spend pools oppositely:
- **Developer/Builder Tokens:** Invest generously; capping $500-$1,000/mo per engineer while blocking a 20-100%+ lift is false economy.
- **Production Runtime Tokens:** Engineer unit economics strictly. Default to deterministic code ($0) -> calibrated classifiers/small models -> fast LLMs -> frontier fallbacks, paired with prompt caching, structured I/O, and per-outcome cost metering.

### 7. Enablement + Clarity Beat Fear Mandates (Pull Wizards Into the Town Square)
Fear-driven shock mandates and clumsy "AI replaces people" framing destroy trust, trigger performative compliance, and bleed institutional knowledge. Pair clear executive direction with **Default-Yes legal/tooling**, **Jevons Paradox growth framing**, all-hands hackathons, and moving top-5% AI power users out of the **"wizard tower"** into the **"town square"** via shared templates and skills.

### 8. AI Enables Everything, Shifts Compute Left (L4 -> L0)
An AI-native product does **not** use LLMs or agents for everything. It uses AI to enable capabilities impossible with code alone or human scale, while defaulting to the cheapest, most deterministic tier (**L0 Deterministic Code -> L1 Classical ML -> L2 Single LLM Task -> L3 Predefined Workflow -> L4 Autonomous Agent**). Every AI step starts with a golden eval, logs full inputs/outputs, confidence scores, and user outcomes, and feeds periodic distillation jobs back into classical ML or deterministic code.

---

## Working Protocol (All Modes)

1. **Gather Ground Truth First:** Inspect workspace artifacts (org chart, `AGENTS.md`, CI config, ADRs, metrics, policies) or ask 4-6 targeted diagnostic questions covering org size/regulatory constraints (SOC 2, HIPAA, PCI, EU AI Act), observed shipping signals (never seat counts), primary bottleneck, and target business outcome.
2. **Name Trade-Offs Explicitly:** Challenge vanity goals, "dark factory" hype without verification, and "replace all humans" cost-cutting. Clarify where taste, customer learning, and human judgment must stay in the loop.
3. **Anchor Advice in Concrete Mechanisms & Precedents:** Pair every recommendation with (a) an executable artifact or ritual, (b) the failure mode it prevents, and (c) at least one real-world company precedent from [company-case-studies.md](company-case-studies.md).
4. **Separate Horizon 1 from Horizon 2:** Never prescribe Step 3-4 autonomous fleets to a Step 0-1 org; sequence unlocks strictly by bottleneck.
