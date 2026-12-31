# Secrets Detection, Git History Audit & Quick Scanners (Phase 2)

Secrets detection is always the FIRST scan. Exposed secrets are highest-impact and easiest to exploit.

---

## Secret Patterns to Find

Scan ALL files — including comments, fixtures, tests, CI workflows, and documentation:

| Secret Type | Detection Pattern | Notes |
|---|---|---|
| AWS Access Key (Long-Lived) | `AKIA[0-9A-Z]{16}` | Static IAM user key — CRITICAL |
| AWS Temporary STS Key | `ASIA[0-9A-Z]{16}` | Flag if paired with session token/secret |
| AWS Secret Key | 40-char base64/alphanum near `aws_secret` | Rotate immediately if committed |
| GitHub Tokens | `(ghp\|gho\|ghu\|ghs\|ghr)_[A-Za-z0-9]{36}\|github_pat_[A-Za-z0-9_]{22,}` | Personal, OAuth, user-to-server, installation, refresh, fine-grained PAT |
| OpenAI API Key | `sk-(proj\|svcacct)-[A-Za-z0-9_-]{20,}` | Also check legacy `sk-[A-Za-z0-9]{48}` |
| Anthropic API Key | `sk-ant-[A-Za-z0-9_-]{20,}` | CRITICAL — direct billing & data exposure |
| Hugging Face Token | `hf_[A-Za-z0-9]{34,}` | Can push poisoned models or read private datasets |
| npm Access Token | `npm_[A-Za-z0-9]{36}` | Supply chain takeover risk — CRITICAL |
| PyPI API Token | `pypi-[A-Za-z0-9_-]{50,}` | Supply chain takeover risk — CRITICAL |
| Supabase Secret / PAT | `sb_secret_[A-Za-z0-9_-]+` or `sbp_[a-f0-9]{40}` | Bypasses RLS (`sb_publishable_` / `anon` key is public if RLS is enforced) |
| Stripe Secret / Webhook Keys | `(sk_live\|rk_live\|whsec)_[0-9a-zA-Z]{24,}` | **Note:** `pk_live_` is an intentionally public publishable key — do NOT flag `pk_live_` as a leaked secret |
| Google API Key | `AIza[0-9A-Za-z_-]{35}` | Flag unrestricted keys or server-side keys; verify referrer/API restrictions |
| Slack Token | `xox[baprs]-[0-9a-zA-Z-]{10,}` | Bot, app, user, refresh, config tokens |
| Twilio API Key | `SK[0-9a-fA-F]{32}` | Check alongside Account SID `AC...` |
| JWT Token | `eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+` | Decode header/payload; check `alg`, `exp`, PII |
| Private Key Material | `-----BEGIN (RSA\|EC\|ED25519\|OPENSSH\|DSA\|PGP)? ?PRIVATE KEY-----` | Also check `.p12` / `.pfx` PKCS#12 bundles |
| Database / Broker URL | `(postgres\|postgresql\|mysql\|mongodb\+srv\|redis\|rediss\|amqp)://[^/\s]+:[^@\s]+@` | Embedded credentials in URI |
| Generic Password / API Key | `(password\|passwd\|api_key\|secret_key\|client_secret)\s*[:=]\s*["'][^"']+["']` | Exclude placeholders (`YOUR_...`, `EXAMPLE`) |

**Also look for:**
- Tokens hardcoded in `Authorization: Bearer ...` headers inside source code or scripts
- Credentials embedded in URLs (`https://user:password@host`) or Docker `ARG`/`ENV`
- Secrets inside comments, `.mcp.json` / agent configs, or test snapshots
- High-entropy strings or base64-encoded secrets near `key`, `secret`, `token`, `credential`
- `.env` files accidentally committed (verify `.gitignore` covers `.env` and `.env.*` except `.env.example`)

---

## Recommended Scanners & CLI Commands

Prefer dedicated secret scanners over ad-hoc grep whenever installed:

```bash
# Dedicated secret scanners (strongly recommended — entropy + history + verification)
gitleaks detect --source . --verbose
trufflehog filesystem . --only-verified
trufflehog git file://. --only-verified

# Fallback shell / grep scans (always use -E and exclude .git/node_modules)
find . \( -name ".env*" -o -name "*.env" \) -not -path "*/node_modules/*" -not -path "*/.git/*" -not -name ".env.example"

grep -rnE --exclude-dir=.git --exclude-dir=node_modules \
  "(AKIA|ASIA)[0-9A-Z]{16}|(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_|sk-(proj|svcacct|ant)-|hf_[A-Za-z0-9]{20,}|npm_[A-Za-z0-9]{30,}|pypi-|sb_secret_|sbp_|(sk_live|rk_live|whsec)_[0-9A-Za-z]{24,}" .

grep -rnE --exclude-dir=.git --exclude-dir=node_modules \
  "BEGIN (RSA |EC |ED25519 |OPENSSH |DSA )?PRIVATE KEY" .

find . \( -name "*.pem" -o -name "*.key" -o -name "*.p12" -o -name "*.pfx" \
  -o -name "id_rsa" -o -name "id_ed25519" -o -name "id_ecdsa" \) \
  -not -path "*/node_modules/*" -not -path "*/.git/*" 2>/dev/null

# Verify .gitignore protects sensitive files
grep -E "\.env|secret|credential|\.pem|\.p12" .gitignore
```

**Critical:** If `.env` is NOT in `.gitignore`, flag as HIGH — it is a data leak waiting to happen.

---

## Git History Audit

Secrets deleted in a later commit remain exposed in git history until rotated and purged:

```bash
# Preferred: scan full git history with gitleaks or trufflehog
gitleaks git --verbose .

# Manual fallback: search git history for credential assignments and deleted sensitive files
git log --all --full-history -p | grep -E "(password|api_key|secret|token)[[:space:]]*="
git log --all --diff-filter=D --name-only --pretty=format: | grep -iE "secret|key|env|config|\.pem|\.p12"
git log --all --oneline | grep -iE "remove|delete|secret|key|password|leak"
```

**IMPORTANT:** A secret found only in git history is still **CRITICAL** if it has not been rotated.
Deleting a file or rewriting history does NOT revoke a compromised credential; rotate FIRST,
then purge history with `git filter-repo` if necessary.

---

## Quick Scanner & Grep Reference (All Phases)

Run dedicated tools first, then targeted `grep -rnE` sweeps:

```bash
# === AUTOMATED SCANNERS (RUN FIRST WHEN AVAILABLE) ===
gitleaks detect --source . --verbose
osv-scanner scan -r .
trivy fs --scanners vuln,secret,misconfig .
semgrep scan --config auto .
bandit -r . -x ./tests,./.venv

# === SECRETS & KEYS ===
find . \( -name ".env*" -o -name "*.env" \) -not -path "*/node_modules/*" -not -path "*/.git/*" -not -name ".env.example"
find . \( -name "*.pem" -o -name "*.key" -o -name "*.p12" -o -name "*.pfx" -o -name "id_rsa" -o -name "id_ed25519" -o -name "id_ecdsa" \) -not -path "*/node_modules/*" -not -path "*/.git/*" 2>/dev/null
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "(AKIA|ASIA)[0-9A-Z]{16}|(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_|sk-(proj|svcacct|ant)-|hf_[A-Za-z0-9]{20,}|npm_[A-Za-z0-9]{30,}|pypi-|sb_secret_|sbp_|(sk_live|rk_live|whsec)_[0-9A-Za-z]{24,}" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "BEGIN (RSA |EC |ED25519 |OPENSSH |DSA )?PRIVATE KEY" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "(mongodb\+srv|postgresql|postgres|mysql|redis|rediss)://[^/[:space:]]+:[^@[:space:]]+@" .

# === INJECTION, XSS, DESERIALIZATION & SSRF ===
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "innerHTML|outerHTML|insertAdjacentHTML|dangerouslySetInnerHTML|v-html|\{@html|bypassSecurityTrust" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "shell=True|os\.system\(|eval\(|new Function\(|pickle\.loads|yaml\.load\(|unserialize\(" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "169\.254\.169\.254|metadata\.google\.internal|verify[[:space:]]*=[[:space:]]*False|rejectUnauthorized:[[:space:]]*false" .

# === AUTH, CRYPTO & CONFIG ===
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "localStorage\.(set|get)Item.*([Tt]oken|[Aa]uth|[Jj]wt)" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "hashlib\.(md5|sha1)|passlib|Math\.random\(\)" .
grep -rnE --exclude-dir=.git --exclude-dir=node_modules "DEBUG[[:space:]]*=[[:space:]]*True|0\.0\.0\.0/0|pull_request_target" .

# === AI / AGENT / MCP ===
find . \( -name "*mcp*.json" -o -name "*agent*.yaml" -o -name "*agent*.yml" \) -not -path "*/node_modules/*" -not -path "*/.git/*" 2>/dev/null
```
