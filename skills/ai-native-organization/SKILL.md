---
name: ai-native-organization
description: >-
  Full-lifecycle AI-Native Organization architecture, engineering, and
  transformation skill. Use when the user wants to assess an organization's AI
  maturity (beyond seat counts), design an AI-native operating model or org
  topology (CoE, Hub-and-Spoke, Forward-Deployed Engineers, flat pods), build an
  AI-native engineering harness (AGENTS.md, BrainLifts, Skills, MCP, Compound
  Engineering, closed-loop self-verification, background agents, ADLC evals),
  redesign workflows for Process Power, create a 30/60/90-day AI transformation
  roadmap, establish Default-Yes governance and system-level agent security
  (OIDC, sandboxes, OWASP Agentic, ISO 42001/EU AI Act/NIST AI RMF), manage AI
  FinOps and token unit economics, design AI-native hiring/leveling rubrics and
  junior mentorship, set outcome-aligned metrics (DORA + SPACE + code survival),
  or benchmark decisions against 25+ real-world company playbooks and cautionary
  tales.
---

# AI-Native Organization

Architect, transform, and operate an **AI-Native Organization** where human judgment, software harnesses, shared context, and autonomous agents compound velocity, quality, and business outcomes rather than decaying into slop or theater.

Operational test: **does every cycle of work permanently upgrade shared context, verification harnesses, and end-to-end workflows, and show up in durable business outcomes instead of seat counts?**

## Operating Modes (Router)

| Mode | Focus | Primary References & Templates |
|---|---|---|
| **1. `ASSESS`** | Behavioral maturity audit (5-Step Ladder) and anti-pattern diagnosis | [org-design-culture-and-talent.md](references/org-design-culture-and-talent.md), [governance-finops-and-metrics.md](references/governance-finops-and-metrics.md), [maturity-assessment-template.md](assets/maturity-assessment-template.md) |
| **2. `ARCHITECT`** | Engineering harness, `AGENTS.md`, `BrainLifts`, Skills, MCP, worktrees, ADLC evals | [engineering-and-harness-playbook.md](references/engineering-and-harness-playbook.md), [governance-finops-and-metrics.md](references/governance-finops-and-metrics.md), [governance-and-hiring-templates.md](assets/governance-and-hiring-templates.md) |
| **3. `TRANSFORM`** | Org topology (CoE, Hub-and-Spoke, FDE, Flat Pods), Process Power redesign, 30/60/90-day roadmap | [org-design-culture-and-talent.md](references/org-design-culture-and-talent.md), [engineering-and-harness-playbook.md](references/engineering-and-harness-playbook.md), [company-case-studies.md](references/company-case-studies.md), [transformation-roadmap-template.md](assets/transformation-roadmap-template.md) |
| **4. `GOVERN, FUND & MEASURE`** | Default-Yes ZDR policy, OIDC/sandbox security, EU AI Act/ISO 42001/NIST RMF, bifurcated FinOps, DORA+SPACE+survival | [governance-finops-and-metrics.md](references/governance-finops-and-metrics.md), [governance-and-hiring-templates.md](assets/governance-and-hiring-templates.md) |
| **5. `HIRE, LEVEL & BENCHMARK`** | Trust-gap hiring loops, junior onboarding vs. review starvation, executive briefs with real precedents | [org-design-culture-and-talent.md](references/org-design-culture-and-talent.md), [company-case-studies.md](references/company-case-studies.md), [governance-and-hiring-templates.md](assets/governance-and-hiring-templates.md) |

## Eight Non-Negotiable Principles (Summary)

Read [references/principles-and-protocol.md](references/principles-and-protocol.md) for the full definitions and 4-step consulting protocol:

1. **Outcomes over Seats:** Track code survival, revert rate, cycle time, and P&L outcomes, never license or prompt counts.
2. **Process Power Redesign:** Reorder workflows for hybrid human-AI strengths instead of speeding up legacy steps 20%.
3. **Harness Engineering & Verification:** Pair agents with closed-loop verification, concise repo maps, and mechanical lints.
4. **Compound Memory (`ADLC`):** Turn every bug or PR correction into a permanent test, lint, `BrainLift`, or Skill.
5. **System-Layer Safety:** Enforce security via OIDC, sandboxes, dev/prod split, and gates, never prompt politeness.
6. **Bifurcated FinOps:** Fund developer tokens generously; engineer runtime unit economics strictly (`L0 -> L4` cascade).
7. **Enablement over Fear:** Default-Yes tooling, Jevons Paradox framing, and moving top-5% wizards into shared templates.
8. **Shift Compute Left (`L4 -> L0`):** Start on the lowest effective tier, log I/O + confidence, and distill trajectories left into ML or code.

## 5-Step AI Adoption Maturity Ladder

| Step | Stage | Agent Scale | Human Role | Primary Bottleneck | Unlock Lever |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | **Gated (Legacy)** | 0 agents | Manual executor | Legal/security defaults to "no"; no proxy; token penny-pinching | Default-Yes ZDR policy + centralized proxy + funded builder budgets |
| **1** | **Assisted** | ~1 agent | Pair programmer | Reading every line manually; chat prompts evaporating | Plan Mode first + concise `AGENTS.md` + automated lint/type/test loops |
| **2** | **Parallel Orchestrator** | 5-10 agents | Tech Director | PR review throughput; cross-stream coherence; junior starvation | `git worktrees` + diff-bounded PRs + unresolved-assumptions checklists |
| **3** | **Supervised Autonomy** | 50-100 loops | Factory Architect | Trust, silent semantic bugs passing weak CI, eval coverage | Deterministic blueprints + sandboxes + max 2 CI rounds + ADLC golden evals |
| **4** | **Full AI-Native Org** | Org-wide Brain | Intent & Taste Leader | Product taste, Process Power redesign, cross-org governance | Unified internal MCP harness + ontology/permissions across all functions |

## Quick Decision Routing

| Organization Signal / Symptom | Diagnose As | Primary Reference to Load |
| :--- | :--- | :--- |
| High seat adoption, flat shipping velocity | Assistant Theater (Step 1 stall) | `engineering-and-harness-playbook.md` |
| PR backlog exploding; seniors burned out reviewing | Review Bottleneck & Bifurcation | `org-design-culture-and-talent.md` |
| AI PRs pass CI yet cause subtle prod incidents | Weak Verification / Semantic Bug Gap | `engineering-and-harness-playbook.md` |
| AI bill exploding without clear ROI | Unmanaged Token Spread / No FinOps | `governance-finops-and-metrics.md` |
| Legal/Infosec blocking every AI initiative | Step 0 Gating / Missing System Guardrails | `governance-finops-and-metrics.md` |
| Only 5% of team gets huge gains; 95% stuck | Wizard Tower Syndrome | `org-design-culture-and-talent.md` |
| Pilots look cool in demos, never reach prod | Last-Mile / Missing FDE + Ontology | `org-design-culture-and-talent.md` & `company-case-studies.md` |
| Executives debating mandates vs. culture | Change Management & Hybrid Design | `company-case-studies.md` & `org-design-culture-and-talent.md` |
| Codebase drifting into bloated abstractions | Missing Harness Lints & GC Agents | `engineering-and-harness-playbook.md` |

## Bundled Resources (Load on Demand)

- [references/principles-and-protocol.md](references/principles-and-protocol.md): Full 8 principles and 4-step consulting protocol.
- [references/engineering-and-harness-playbook.md](references/engineering-and-harness-playbook.md): 12 universal techniques, Harness & Compound Engineering, 11 Factory Primitives, ADLC, Process Power.
- [references/org-design-culture-and-talent.md](references/org-design-culture-and-talent.md): Org topologies, change management, hiring/leveling rubrics, junior pipeline, 8 anti-patterns.
- [references/governance-finops-and-metrics.md](references/governance-finops-and-metrics.md): Bifurcated FinOps, system-level agent security, EU AI Act / ISO 42001 / NIST RMF, DORA + SPACE + survival metrics.
- [references/company-case-studies.md](references/company-case-studies.md): 25 distilled 2025-2026 company playbooks and cautionary tales plus 18 primary sources.
- [assets/maturity-assessment-template.md](assets/maturity-assessment-template.md), [assets/transformation-roadmap-template.md](assets/transformation-roadmap-template.md), [assets/governance-and-hiring-templates.md](assets/governance-and-hiring-templates.md): Reusable scorecards, roadmaps, and charters.
