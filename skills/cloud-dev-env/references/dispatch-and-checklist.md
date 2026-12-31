# Cloud Dev Env: Module Contract, Dispatch & Shipping Checklist

Detailed Terraform/OpenTofu interface fields, generated directory tree, SSH/CLI dispatch commands, and shipping checklist extracted from `../SKILL.md`.

## Cloud-Agnostic Module Contract (Mandatory)

Every provider module (`providers/aws`, `providers/gcp`, `providers/azure`, `providers/k8s`, `providers/docker`, or optional Coder template) MUST implement the same interface:

### Required Inputs
- `task_id` (string): DNS-safe unique slug per task/PR driving naming, VPC CIDR/namespace, and TTL tags.
- `repo_url` (string) and `git_ref` (string, branch/commit SHA).
- `compute_mode`: `"vm"` | `"container"`.
- `size_profile`: `"small"` | `"medium"` | `"large"` (maps to provider vCPU/RAM/disk).
- `agent_runtimes`: list of strings (e.g. `["claude", "codex", "opencode", "gemini", "cursor"]`).
- `egress_allowlist`: list of allowed domains/CIDRs for outbound proxy.
- `ttl_hours`: number (default `4`, hard max enforced by reaper).
- `ssh_access_mode`: `"tailscale"` | `"ssm"` | `"iap"` | `"bastion"` | `"direct-restricted"` (**never `0.0.0.0/0` on port 22**).

### Required Outputs
- `environment_id`: unique resource/workspace ID.
- `ssh_cmd`: exact non-interactive SSH/tunnel command to reach the workspace.
- `app_endpoints`: map of private/tunneled service URLs (never public unauthenticated internet by default).
- `agent_dispatch_cmd`: single command template to execute an agent run on the workspace.
- `teardown_cmd`: exact idempotent `tofu destroy` / `terraform destroy` command.
- `ttl_expires_at`: ISO-8601 expiration timestamp.

---

## Scaffolded `infra/cde/` Layout

```bash
python3 scripts/scaffold_cde.py <project-slug> [output-dir] \
  --provider aws,gcp,docker \
  --compute both \
  --agents claude,codex,opencode,gemini \
  --ttl 4
```

```text
infra/cde/
├── main.tf                        # Provider-agnostic root dispatcher (routes by var.provider)
├── variables.tf                   # Canonical CDE input contract
├── outputs.tf                     # Canonical CDE output contract
├── providers/
│   ├── aws/                       # Ephemeral VPC + EC2 (VM) or ECS/Fargate (container) + SSM + OIDC
│   ├── gcp/                       # Ephemeral VPC + GCE (VM) or Cloud Run/GKE (container) + IAP + WIF
│   ├── k8s/                       # Ephemeral Namespace + NetworkPolicy + Pod + sidecars
│   └── docker/                    # Local/remote rootless Docker sandbox for fast offline parity
├── bootstrap/
│   ├── cloud-init.yaml            # Declarative VM setup (non-root user, Docker, runtime, Playwright)
│   ├── install-agents.sh          # Installs chosen ADE-agnostic agent CLIs + mounts jstack skills
│   ├── env-cli.sh                 # Single-command `env` supervisor (`up|doctor|test|reset|logs|down`)
│   └── dispatch-agent.sh          # SSH/CLI headless runner + artifact/evidence harvester
└── twins/
    └── README.md                  # Digital Twin stubs for 3rd-party SaaS APIs (zero rate limits/prod risk)
```

---

## End-to-End SSH/CLI Dispatch & Teardown Sequence

```bash
# 1. Provision isolated ephemeral CDE (OpenTofu or Terraform)
tofu -chdir=infra/cde apply -auto-approve \
  -var="provider=gcp" -var="compute_mode=vm" \
  -var="task_id=pr-412-billing" -var="git_ref=feat/billing-slice-1" -var="ttl_hours=4"

# 2. Verify environment health (`env doctor`)
$(tofu -chdir=infra/cde output -raw ssh_cmd) -- "env up && env doctor"

# 3. Dispatch any coding agent non-interactively via SSH/CLI
./infra/cde/bootstrap/dispatch-agent.sh \
  --ssh-cmd "$(tofu -chdir=infra/cde output -raw ssh_cmd)" \
  --agent claude \
  --prompt-file docs/specs/billing-slice-1.md \
  --artifacts-out ./.audit/pr-412-billing/

# 4. Run independent Holdout Scenarios verifier (fresh agent, read-only)
./infra/cde/bootstrap/dispatch-agent.sh \
  --ssh-cmd "$(tofu -chdir=infra/cde output -raw ssh_cmd)" \
  --agent codex \
  --readonly \
  --prompt-file scenarios/billing-slice-1.md \
  --artifacts-out ./.audit/pr-412-billing/holdout/

# 5. Tear down cleanly (idempotent)
tofu -chdir=infra/cde destroy -auto-approve -var="task_id=pr-412-billing"
```

---

## Output Checklist (Before Shipping a CDE Module)

- Root `variables.tf` and `outputs.tf` conform to the cloud-agnostic module contract.
- `tofu validate` / `terraform validate` and `tofu plan` pass cleanly (no hardcoded secrets, no `0.0.0.0/0` ingress).
- Both VM (`docker compose` + one-time VPC) and container/pod isolation paths are documented or implemented as needed.
- `env up && env doctor && env reset && env down` is proven end-to-end on a fresh instance (artifacts survive `env down`).
- At least one headless coding agent CLI (`claude`, `codex`, `opencode`, `gemini`, or `cursor-agent`) executes a smoke task over SSH/CLI and writes proof artifacts.
- TTL auto-teardown tags and a scheduled reaper are wired so idle environments cannot leak spend.
