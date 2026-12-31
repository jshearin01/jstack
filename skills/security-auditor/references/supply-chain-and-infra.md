# Dependency, Supply Chain, IaC, Container & CI/CD Security (Phases 6 & 7)

Audit third-party packages, software provenance, cloud IaC, container images, CI/CD workflows, and edge/web server configs.

---

## Phase 6: Dependency and Supply Chain Security (OWASP A03:2025)

Run modern ecosystem vulnerability scanners (avoid deprecated tools such as `safety check`):

```bash
# Multi-ecosystem (preferred)
osv-scanner scan -r .
trivy fs --scanners vuln,secret,misconfig .
grype dir:.

# JavaScript / TypeScript
npm audit --audit-level=high
yarn npm audit --severity high   # Yarn Berry (v2+)
pnpm audit --audit-level high
bun audit

# Python (pip / uv)
pip-audit -r requirements.txt    # or `uv export --frozen | pip-audit -r /dev/stdin`

# Rust, Go, Ruby, Java
cargo audit
govulncheck ./...
bundle audit check --update
```

**Static Analysis (SAST) tools to run alongside manual audit:**
- `semgrep scan --config auto` / `opengrep` (multi-language SAST)
- `codeql` (GitHub Advanced Security dataflow analysis)
- `bandit -r .` (Python security linter)

**Supply chain & software provenance checks:**
- **Lockfiles & reproducibility:** Verify `package-lock.json`, `pnpm-lock.yaml`, `bun.lock`, `uv.lock`, `Cargo.lock`, or `go.sum` is committed and CI uses frozen installs (`npm ci`, `pnpm install --frozen-lockfile`, `uv sync --frozen`).
- **Slopsquatting & typosquatting (CRITICAL):** AI coding assistants frequently hallucinate plausible package names that attackers register on npm/PyPI. Verify every newly added or unfamiliar dependency exists legitimately, has real maintainer history, and is not a near-miss squat (`lodahs`, `recat`, or hallucinated helper packages).
- **Dependency confusion:** Ensure internal/private package scopes are reserved or configured via scoped registries so public registries cannot shadow internal packages.
- **Lifecycle scripts:** Audit `preinstall`/`install`/`postinstall` scripts; recommend `--ignore-scripts` (npm/pnpm/yarn) or allowlisting trusted native-build packages in CI/dev.
- **SBOM, SLSA & Artifact Signing:** Check for generated **SBOMs** (CycloneDX or SPDX), **SLSA** build provenance attestations, **Sigstore (`cosign`)** image/artifact verification, and **OIDC Trusted Publishing** (keyless publishing to npm/PyPI/RubyGems instead of long-lived publish tokens).

---

## Phase 7: Infrastructure, Container, and CI/CD Security

### Cloud IaC (Terraform / OpenTofu / CloudFormation / Kubernetes)

- Flag public object storage buckets (`acl = "public-read"`, public bucket policies) — HIGH/CRITICAL
- Flag `cidr_blocks = ["0.0.0.0/0"]` on SSH (22), RDP (3389), DB ports (5432, 3306, 6379, 27017), or wide ranges — CRITICAL
- Flag wildcard IAM policies (`Action: "*"`, `Resource: "*"`) — HIGH
- Flag secrets committed in `*.tfvars`, `*.tfstate`, or unencrypted Kubernetes `Secret` manifests — CRITICAL
- Kubernetes: flag `privileged: true`, `runAsRoot`, `hostNetwork: true`, `hostPath` mounts, missing `NetworkPolicy` or read-only rootfs — HIGH

### Docker / Container Hardening

```dockerfile
# BAD: EOL runtime (e.g., node:18), unpinned tag, running as root, secrets in layers
FROM node:18
ARG API_KEY=secret123
ENV DATABASE_URL=postgres://user:pass@host/db

# GOOD: Current supported LTS pinned by digest, multi-stage, non-root, no baked secrets
FROM node:24-slim@sha256:<verified-digest> AS runner   # Or node:26-slim (Active LTS)
WORKDIR /app
COPY --from=builder --chown=node:node /app/dist ./dist
USER node
CMD ["node", "dist/server.js"]
```

- Verify `.dockerignore` excludes `.env*`, `.git`, `node_modules`, SSH keys, and cloud credentials.
- Scan built images with `trivy image` or `grype`.

### CI/CD Pipeline Security (GitHub Actions / GitLab CI)

- **Pin third-party actions to full 40-char commit SHAs** (never mutable `@v3`/`@main` tags) and set **`persist-credentials: false`** on checkout:
  ```yaml
  # RISKY: retired/mutable tag + credentials left in .git/config
  - uses: actions/checkout@v3

  # SAFE: pinned SHA (current v4/v5) + no persisted token
  - uses: actions/checkout@<full-40-char-commit-sha> # v4.x / v5.x
    with:
      persist-credentials: false
  ```
- **Audit `pull_request_target` (CRITICAL):** Flag any workflow using `on: pull_request_target` that checks out `${{ github.event.pull_request.head.sha }}` / `head.ref` and runs untrusted build/test scripts — allows attackers from forks to exfiltrate repository secrets and gain write access.
- **Expression injection in `run:` blocks (HIGH/CRITICAL):** Flag untrusted inputs interpolated directly into shell scripts (`${{ github.event.issue.title }}`, `${{ github.event.pull_request.body }}`, `${{ github.head_ref }}`). Pass via `env:` and quote `"$VAR"`.
- **OIDC keyless cloud auth:** Flag long-lived static `AWS_ACCESS_KEY_ID`, `GCP_SA_KEY`, or `AZURE_CREDENTIALS` JSON blobs in CI; recommend **OIDC Workload Identity Federation** (`permissions: id-token: write`).
- **Least-privilege `GITHUB_TOKEN`:** Require explicit top-level `permissions: contents: read` (elevating per-job only where strictly needed).

### Web Server / Edge Configuration

- Hide server version banners (`server_tokens off`), disable directory indexing, block dotfiles/metadata paths (`/.git`, `/.env`, `/phpinfo.php`)
- Enforce HTTPS redirect and **TLS 1.3** (disable TLS 1.0/1.1)
