---
name: security-auditor
description: >
  Expert security audit and penetration testing skill for evaluating frontend, backend,
  infrastructure, and AI/agentic code repositories. Use this skill whenever a user wants
  to audit code for security vulnerabilities, find exposed secrets or API keys, check for
  OWASP Top 10:2025 or OWASP LLM/Agentic Top 10 issues, review authentication/authorization
  flaws, identify injection or SSRF vulnerabilities, assess supply-chain and MCP risks, or
  generate a prioritized security report. Trigger on any mention of "security audit",
  "pen test", "penetration test", "security review", "find vulnerabilities", "exposed keys",
  "hardcoded secrets", "security scan", "code security", "OWASP check", "security flaws",
  "MCP security", "prompt injection audit", or whenever the user shares code and asks if
  it is secure. Also trigger when users ask to "check my repo", "review my code for security",
  or "find security issues" even without explicitly naming it a security audit.
---

# Security Auditor — Code Repository Penetration Testing Skill

Systematic 8-phase security audit for frontend, backend, infrastructure, and AI/agentic repositories, structured with progressive disclosure so agents load only the phase references matching the target stack or PR diff.

**Standards referenced:**
- **OWASP Top 10:2025** (A01–A10) and **OWASP API Security Top 10**
- **OWASP Top 10 for LLM Applications (2026)** and **OWASP Top 10 for Agentic Applications (2026: ASI01–ASI10)**
- **CWE Top 25**, **CVSS v4.0**, **EPSS**, and **CISA KEV**
- **NIST SP 800-53 Rev 5**, **NIST SP 800-63B-4 (2025)**, **NIST SP 800-218 (SSDF)**, **NIST CSF 2.0**, and **NIST FIPS 203/204** (PQC)

---

## 8-Phase Methodology & Reference Routing

Always run **Phase 1** and **Phase 2** first, then load only the references applicable to the repository or diff (skip Phase 5 if the repo has no LLM, agent, RAG, or MCP components and note it as `N/A`). Scan ALL files including tests, docs, scripts, and configs; flag both confirmed vulnerabilities and suspicious patterns.

| Phase | Focus | Load Reference |
|---|---|---|
| **1. Reconnaissance & Triage** | Map stack, entry points, and trust boundaries | Inline below |
| **2. Secrets & Exposed Credentials** | Hardcoded keys, `.env`/`.gitignore`, git history, quick grep & CLI scanners (run FIRST) | [`references/secrets-and-scanners.md`](references/secrets-and-scanners.md) |
| **3. Frontend & Full-Stack Frameworks** | XSS/SVG, RSC/Server Actions, CSP/Trusted Types, CSRF, HttpOnly, public env vars, SRI | [`references/frontend-and-rsc.md`](references/frontend-and-rsc.md) |
| **4. Backend, API, Auth & Crypto** | Injection/XXE/Deserialization, SSRF (A01), Argon2id/Passkeys/OAuth 2.1/JWT, IDOR/TOCTOU, TLS 1.3/PQC, uploads/Zip Slip, A09/A10 | [`references/backend-and-api.md`](references/backend-and-api.md) |
| **5. AI, LLM, Agentic & MCP** | OWASP LLM01–10, Agentic ASI01–10, MCP tool poisoning/auth, RAG ACL pre-filtering, Denial-of-Wallet | [`references/ai-llm-and-mcp.md`](references/ai-llm-and-mcp.md) |
| **6. Dependencies & Supply Chain** | Multi-ecosystem CVEs (`osv-scanner`/`trivy`), SAST, slopsquatting, lifecycle scripts, SBOM/SLSA/Sigstore/OIDC | [`references/supply-chain-and-infra.md`](references/supply-chain-and-infra.md) |
| **7. Infra, Containers & CI/CD** | Terraform/K8s IaC, non-root digest-pinned Dockerfiles, GitHub Actions (`pull_request_target`, SHA pinning, OIDC), edge config | [`references/supply-chain-and-infra.md`](references/supply-chain-and-infra.md) |
| **8. Report & Risk Prioritization** | CVSS v4.0 + CISA KEV + EPSS triage, Executive Summary & per-finding remediation templates | [`references/reporting-and-triage.md`](references/reporting-and-triage.md) |

---

## Phase 1: Reconnaissance and Repository Triage

Map the attack surface before diving into vulnerabilities.

**Identify the tech stack:**
- **Frontend / Full-Stack:** React (Next.js/RSC, Vite), Vue (Nuxt), Svelte (SvelteKit), Astro, Angular, Expo/React Native
- **Backend:** Node/TypeScript, Python, Go, Rust, Java/Kotlin, Ruby, PHP
- **Database & Cache:** PostgreSQL, MySQL, MongoDB, Redis/Valkey, Vector DBs (`pgvector`, Qdrant, Pinecone)
- **Auth mechanism:** Passkeys/WebAuthn, OAuth 2.1 + OIDC, JWT, server sessions, API keys
- **AI / Agentic layer:** LLM SDKs, MCP servers/clients (`.mcp.json`, `mcp.json`), RAG pipelines, tool/code sandboxes
- **Infrastructure:** Docker, Kubernetes, Terraform/OpenTofu, GitHub Actions / GitLab CI, cloud provider

**High-value targets to locate immediately:**
- `.env`, `.env.local`, `.env.production`, `.env.*`
- `config.js`, `config.ts`, `settings.py`, `application.properties`, `application.yml`
- `docker-compose.yml`, `Dockerfile`, `*.tfvars`, `*.tfstate`
- `.aws/credentials`, `id_rsa`, `id_ed25519`, `id_ecdsa`, `*.pem`, `*.key`, `*.p12`, `*.pfx`
- `.github/workflows/`, `.gitlab-ci.yml`, `.mcp.json`, `mcp_config.json`
- `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `bun.lock`, `pyproject.toml`, `uv.lock`, `Cargo.lock`, `go.sum`, `Gemfile.lock`

**Pre-audit questions to answer:**
- Where does untrusted user (or external web/document/tool) input enter the system?
- What authenticates and authorizes users, services, and AI agents?
- Where is sensitive data stored, logged, embedded, and transmitted?
- What external URLs, webhooks, APIs, or MCP servers does the backend call?
- Is there file upload, archive extraction, XML parsing, or deserialization?
- Are there admin-only endpoints, Server Actions, or privileged background jobs?

---

## OWASP Top 10:2025 Reference Map

| ID | Category | Key Audit Focus |
|---|---|---|
| **A01:2025** | Broken Access Control *(absorbs SSRF)* | IDOR/BOLA, BFLA, privilege escalation, CORS, open redirects, SSRF (CWE-918), RSC/Server Action authz |
| **A02:2025** | Security Misconfiguration | Debug flags, default creds, permissive CSP/CORS, cloud bucket/IAM exposure, verbose errors |
| **A03:2025** | Software Supply Chain Failures | Vulnerable/abandoned deps, slopsquatting, unpinned CI actions, unsigned artifacts, lifecycle scripts |
| **A04:2025** | Cryptographic Failures | Weak hashing/ciphers, TLS < 1.3, hardcoded keys, weak RNG, PQC readiness for long-lived data |
| **A05:2025** | Injection | SQLi, NoSQLi, OS command injection, SSTI, XSS, XXE, prompt injection into downstream sinks |
| **A06:2025** | Insecure Design | Missing rate limits, business-logic flaws, TOCTOU/race conditions, missing threat model / agency caps |
| **A07:2025** | Authentication Failures | Weak password hashing, JWT alg confusion, missing MFA/Passkeys, OAuth 2.1/PKCE gaps, session fixation |
| **A08:2025** | Software or Data Integrity Failures | Insecure deserialization, missing SRI/checksums, unsigned webhooks, unverified CI/CD pipelines |
| **A09:2025** | Security Logging & Alerting Failures | Missing auth/authz audit trails, secret/PII leakage in logs (CWE-532), log injection |
| **A10:2025** | Mishandling of Exceptional Conditions | Fail-open catch blocks, partial-state corruption on errors, unhandled async/resource exhaustion |

---

## Bundled References

| Path | Load When |
|---|---|
| [`references/secrets-and-scanners.md`](references/secrets-and-scanners.md) | Phase 2 secrets patterns, `gitleaks`/`trufflehog`, Git history rotation, and quick cross-phase grep sweeps |
| [`references/frontend-and-rsc.md`](references/frontend-and-rsc.md) | Phase 3 browser XSS/SVG, Next.js RSC & Server Actions, CSP/Trusted Types, CSRF, public env prefixes, SRI |
| [`references/backend-and-api.md`](references/backend-and-api.md) | Phase 4 injection, SSRF, Argon2id/Passkeys/OAuth 2.1/JWT, access control, TOCTOU, crypto/PQC, uploads/Zip Slip, A09/A10 |
| [`references/ai-llm-and-mcp.md`](references/ai-llm-and-mcp.md) | Phase 5 OWASP LLM01–10, Agentic ASI01–10, MCP security, RAG ACL pre-filtering, Denial-of-Wallet |
| [`references/supply-chain-and-infra.md`](references/supply-chain-and-infra.md) | Phases 6–7 CVE/SAST scanners, slopsquatting, SBOM/SLSA/Sigstore, Terraform/K8s IaC, Docker, GitHub Actions OIDC |
| [`references/reporting-and-triage.md`](references/reporting-and-triage.md) | Phase 8 CVSS v4.0 + CISA KEV + EPSS triage matrix, Executive Summary & Finding templates |
