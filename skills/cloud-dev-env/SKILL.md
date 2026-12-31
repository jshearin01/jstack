---
name: cloud-dev-env
description: >-
  Generate cloud-platform-agnostic Terraform/OpenTofu Infrastructure-as-Code
  for ephemeral cloud development environments (CDEs) that run a full
  application stack (services, databases, queues, Digital Twin stubs, browser
  verification) alongside pre-installed, coding-agent-agnostic harnesses
  (Claude Code, Codex, OpenCode, Gemini CLI, Cursor CLI) dispatched over
  SSH/CLI. Supports both VM/microVM + one-time VPC isolation and container/pod
  isolation across AWS, GCP, Azure, Kubernetes, Docker, and Coder templates,
  with OIDC workload identity, default-deny egress controls, zero secrets in
  Terraform state, an env supervisor CLI, and TTL auto-teardown.
---

# Cloud Development Environments for Coding Agents (`cloud-dev-env`)

> **"The development environment is the product."** An autonomous coding agent that cannot boot the real stack, run migrations, drive the UI, and verify behavior end-to-end cannot close the loop.

Design, scaffold, harden, and operate **ephemeral, cloud-agnostic CDEs** in **Terraform / OpenTofu** where the full app stack and any coding agent CLI run cleanly without cloud or IDE lock-in.

## Operating Modes

1. **`DESIGN`:** Pick compute isolation (VM/microVM + one-time VPC vs. container/pod), cloud adapter, Digital Twin stubs, egress policy, and SSH/CLI dispatch.
2. **`SCAFFOLD`:** Generate a cloud-agnostic `infra/cde/` module + bootstrap scripts + `env` supervisor CLI + dispatch script using [scripts/scaffold_cde.py](scripts/scaffold_cde.py).
3. **`HARDEN & AUDIT`:** Verify zero secrets in state, OIDC workload identity, default-deny egress allowlists, zero production network reachability, and TTL auto-destroy (pair with `security-auditor`).
4. **`DISPATCH & LIFECYCLE`:** Provision per task/PR, dispatch any coding agent over SSH/CLI, collect proof artifacts (logs, screenshots, `verify` `LOAD-TEST`), and tear down cleanly.

## Five Swappable Layers

```text
1. Provisioning Contract (Terraform / OpenTofu) -> standard inputs + outputs
2. Isolation & Networking (One-Time VPC / Namespace + Default-Deny Egress Proxy + TTL)
3. Compute Runtime (VM / microVM + DinD  OR  Container / K8s Pod)
4. App Stack + Digital Twins + `env` Supervisor CLI (`up|doctor|test|reset|logs|down`)
5. Coding Agent Harness (ADE-Agnostic SSH/CLI: claude / codex / opencode / gemini / cursor)
```

## Compute Isolation Choice

| Model | Best For | Isolation Boundary | Trade-Offs |
|---|---|---|---|
| **VM / microVM + One-Time VPC** *(EC2/GCE/Firecracker)* | Multi-service stacks (`docker compose`, DBs, Playwright, Digital Twins), untrusted builds | Hardware virtualization + dedicated ephemeral VPC + security group | Strongest isolation; full Docker Compose; slower cold start (20-60s unless pre-baked) |
| **Container / K8s Pod** *(EKS/GKE/AKS + gVisor/Kata, Docker)* | Single-service/monorepo apps, lightweight APIs, high-parallelism swarms | Ephemeral K8s Namespace + `NetworkPolicy` + gVisor/Kata (or rootless Docker) | Fastest cold start (<10s) and cheapest; uses sidecars/rootless buildkit instead of DinD |

## Core Implementation Steps

1. **Conform to the Cloud-Agnostic Module Contract:** Every provider adapter (`aws`, `gcp`, `azure`, `k8s`, `docker`) must expose the same inputs (`task_id`, `repo_url`, `git_ref`, `compute_mode`, `size_profile`, `agent_runtimes`, `egress_allowlist`, `ttl_hours`, `ssh_access_mode`) and outputs (`environment_id`, `ssh_cmd`, `app_endpoints`, `agent_dispatch_cmd`, `teardown_cmd`, `ttl_expires_at`). See [references/dispatch-and-checklist.md](references/dispatch-and-checklist.md) and [references/terraform-module-contract.md](references/terraform-module-contract.md).
2. **Scaffold `infra/cde/`:** Run `python3 scripts/scaffold_cde.py <slug> [dir] --provider aws,gcp,docker --compute both --ttl 4`.
3. **Make the Environment Agent-Legible ([references/agent-harness-bootstrap.md](references/agent-harness-bootstrap.md)):**
   - Expose one self-documenting **`env` supervisor CLI**: `env up` (boots DB/twins/migrations/app and waits until truly usable), `env doctor` (fast read-only health check), `env test [scope]`, `env reset`, `env logs [service]`, `env down` (preserves `/var/artifacts/`).
   - Run lightweight **Digital Twin stubs (`twins/`)** for 3rd-party SaaS APIs so holdouts and failure modes run at zero external cost.
   - Pre-install headless Chromium + Playwright for live UI proof.
4. **Enforce Infrastructure-Layer Security ([references/security-and-egress.md](references/security-and-egress.md)):**
   - **Zero secrets in Terraform state or images:** Use OIDC Workload Identity / runtime secret brokers; never plain `tfvars` or Docker `ARG`/`ENV`.
   - **Default-deny egress proxy + zero prod route:** Allow only package registries, branch-scoped git proxy, and LLM proxy; redact secret values at the proxy boundary.
   - **Private ingress only:** Tailscale, AWS SSM, GCP IAP, or bastion (never `0.0.0.0/0` on port 22).
   - **Hard TTL reaper + delegated identity + write-only OTel + kill switches:** Tag `cde_task_id` / `cde_owner` / `cde_expires_at`, issue short-lived per-run tokens, stream audit logs outside the sandbox, and enforce cost/turn ceilings.
5. **Dispatch & Verify:** Follow the exact `tofu apply` -> `env up && env doctor` -> `dispatch-agent.sh` -> Holdouts -> `tofu destroy` sequence and shipping checklist in [references/dispatch-and-checklist.md](references/dispatch-and-checklist.md).

## Bundled References & Scripts

| Path | Purpose |
|---|---|
| [references/dispatch-and-checklist.md](references/dispatch-and-checklist.md) | Canonical module I/O fields, `infra/cde/` tree, SSH/CLI dispatch sequence, shipping checklist |
| [references/terraform-module-contract.md](references/terraform-module-contract.md) | Provider adapter blueprints across AWS, GCP, Azure, K8s, Docker, and Coder |
| [references/agent-harness-bootstrap.md](references/agent-harness-bootstrap.md) | Cloud-init/container setup, `env` CLI, Digital Twins, Playwright/CDP, agent dispatch |
| [references/security-and-egress.md](references/security-and-egress.md) | OIDC identity, zero-secret state, default-deny egress proxy, redaction, TTL reaper |
| [scripts/scaffold_cde.py](scripts/scaffold_cde.py) | Executable Python scaffolder generating a cloud-agnostic Terraform/OpenTofu CDE workspace |
