# Security Audit Reporting, Risk Triage & Templates (Phase 8)

Produce a concise, actionable, risk-prioritized report backed by concrete file/line evidence and remediation code.

---

## Severity Classification & Risk Prioritization

Combine **CVSS v4.0** base/environmental severity with real-world exploitability signals:
- **CISA KEV (Known Exploited Vulnerabilities):** Any dependency or component listed in CISA KEV escalates immediately to **CRITICAL / Immediate** regardless of CVSS score.
- **EPSS (Exploit Prediction Scoring System):** Prioritize vulnerabilities with high EPSS probability (e.g., >= 0.1 / top percentiles) ahead of theoretical high-CVSS flaws with no known exploit path.

| Severity | CVSS v4.0 | Description | Example | Target SLA |
|---|---|---|---|---|
| **CRITICAL** | 9.0–10.0 *(or CISA KEV)* | Direct path to full compromise or active exploitation | Leaked prod secret, RCE, SQLi, SSRF to cloud metadata, MCP tool poisoning RCE, `pull_request_target` takeover | Immediate (< 24h) |
| **HIGH** | 7.0–8.9 | Significant data breach, privilege escalation, or cross-tenant leak | Stored XSS, IDOR/BOLA, broken JWT/Server Action auth, RAG ACL leak, Zip Slip, high-EPSS CVE | 7 days |
| **MEDIUM** | 4.0–6.9 | Conditional exploit, defense-in-depth failure, or partial exposure | Missing CSRF, open redirect, verbose errors, missing SRI, weak CSP | 30 days |
| **LOW** | 0.1–3.9 | Hardening / defense-in-depth improvement | Missing `Permissions-Policy`, PQC migration planning | 90 days |
| **INFO** | 0.0 | Best-practice recommendation or architectural note | Logging enrichment, SBOM automation | Backlog |

---

## Executive Summary Template

Always open the report with an executive summary, followed by structured findings:

```text
SECURITY AUDIT SUMMARY
======================
Repository : [name]
Date       : [YYYY-MM-DD]
Stack      : [tech stack identified]
Scope      : [phases executed; note if Phase 5 AI/Agentic is N/A]

FINDINGS OVERVIEW
  Critical : X    High : X    Medium : X    Low : X    Info : X
  Total    : X    (CISA KEV matches: X)

TOP 3 PRIORITY ACTIONS
  1. [Most critical finding — immediate action required]
  2. [Second finding — action required]
  3. [Third finding — action required]

POSITIVE SECURITY FINDINGS
  - [Acknowledge concrete good practices found, e.g., "Parameterized queries used consistently"]
  - [e.g., "Argon2id password hashing and HttpOnly SameSite cookies enforced"]
  - [e.g., "GitHub Actions pinned to commit SHAs with OIDC cloud authentication"]
```

---

## Per-Finding Template

Use this structure for every finding:

```text
Finding #N: [Descriptive Title]
Severity:   CRITICAL / HIGH / MEDIUM / LOW / INFO (CVSS v4.0 / EPSS / KEV if applicable)
Category:   OWASP A0X:2025 (or API / LLM / ASI0X:2026) — [Name] / CWE-XXX
Location:   path/to/file.py:42 (or endpoint / workflow / MCP server)
Description:
  What the vulnerability is and why it is dangerous.
Evidence:
  [Relevant code snippet or configuration showing the vulnerable pattern]
Impact:
  Concrete attacker capability if exploited.
Remediation:
  Step-by-step fix with corrected code example.
References:
  CWE-N: https://cwe.mitre.org/data/definitions/N.html
  OWASP: https://owasp.org/...
```

Always include positive findings. Security audits that acknowledge strong existing controls
build trust and accelerate remediation adoption.
