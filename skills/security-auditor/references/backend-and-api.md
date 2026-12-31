# Backend, API, Auth & Cryptography Security Audit (Phase 4)

Audit server-side handlers, data access layers, outbound HTTP calls, auth/sessions, cryptography, file handling, and error/logging paths.

---

## Injection Vulnerabilities (OWASP A05:2025)

**SQL Injection (CWE-89) — CRITICAL:**
```python
# VULNERABLE
cursor.execute(f"SELECT * FROM users WHERE name = '{name}'")

# SAFE: parameterized queries / bound ORM parameters
cursor.execute("SELECT * FROM users WHERE name = %s", (name,))
```

**NoSQL Injection (MongoDB, etc.) — HIGH:**
```javascript
// VULNERABLE: req.body.username = { "$ne": null } bypasses auth
db.users.findOne({ username: req.body.username });

// SAFE: validate with schema (Zod) and force primitive types
const { username } = LoginSchema.parse(req.body);
db.users.findOne({ username: String(username) });
```

**OS Command Injection (CWE-78) — CRITICAL:**
```python
# VULNERABLE
os.system("ping -c 1 " + host)
subprocess.run(f"ls {directory}", shell=True)

# SAFE: argument list, shell=False, validate against allowlist
subprocess.run(["ping", "-c", "1", validated_host], shell=False, check=True)
```

**Server-Side Template Injection / SSTI (CWE-1336) — CRITICAL:**
- Flag `render_template_string`, `jinja2.Template(user_input)`, Pug/EJS/Handlebars compiling user strings.

**XML External Entity / XXE (CWE-611) — HIGH/CRITICAL:**
- Flag standard XML parsers with external entity resolution or DTD loading enabled (`lxml.etree`, `xml.etree.ElementTree`, Java `DocumentBuilderFactory`, `libxmljs`).
- Require `defusedxml` in Python, `disallow-doctype-decl` in Java `DocumentBuilderFactory`, and disabled DTD/external entities across all parsers.

**Insecure Deserialization (CWE-502, OWASP A08:2025) — CRITICAL:**
- Flag untrusted data passed to Python `pickle.loads`, `yaml.load` (without `Loader=yaml.SafeLoader`), `torch.load` (without `weights_only=True`), `marshal`, `shelve`, Java `ObjectInputStream`, PHP `unserialize()`, Ruby `Marshal.load`, or Node `node-serialize`.
- Use safe data formats (JSON, Protobuf, `safetensors` for ML weights) with strict schema validation.

---

## Server-Side Request Forgery — SSRF (CWE-918, OWASP A01:2025)

SSRF was merged into **A01:2025 Broken Access Control**. Audit every server-side outbound request
(`fetch`, `axios`, `requests`, `httpx`, `urllib`, `http.Get`, webhooks, image/PDF renderers, link previews):

- **Flag as CRITICAL/HIGH** if a user-controlled URL can reach internal services or cloud metadata:
  - Loopback (`127.0.0.0/8`, `::1`), RFC 1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), Link-Local (`169.254.0.0/16`, `fe80::/10`), IPv6 ULA (`fc00::/7`)
  - Cloud metadata endpoints: `169.254.169.254` (AWS/GCP/Azure), `fd00:ec2::254`, `169.254.170.2` (ECS), `metadata.google.internal`
- **Safe controls to verify:**
  - Allowlist exact schemes (`https:` only) and hostnames/domains whenever possible
  - Resolve DNS and validate the **resolved IP** against deny-ranges immediately before connecting (prevents DNS rebinding & IPv4-mapped IPv6 bypasses like `::ffff:169.254.169.254`)
  - Disable automatic HTTP redirects or re-validate every redirect hop
  - Enforce IMDSv2 (hop limit = 1) on AWS EC2/EKS and egress firewalling

---

## Authentication and Session Management (OWASP A07:2025, NIST SP 800-63B-4)

**Password storage — flag plaintext, MD5, SHA-1, unsalted SHA-256, or abandoned `passlib`:**
```python
# CRITICAL: plaintext or fast hashes
hashlib.sha256(password.encode()).hexdigest()  # Too fast for passwords!

# SAFE: Argon2id via argon2-cffi (or pwdlib for multi-hash migration)
from argon2 import PasswordHasher
ph = PasswordHasher()  # Argon2id with OWASP-aligned memory/time defaults
hashed = ph.hash(password)
ph.verify(hashed, candidate_password)
```
*(Note: `passlib` is unmaintained and broken on Python 3.13+ / `bcrypt>=4.1`. Prefer `argon2-cffi`
or `pwdlib` in Python, `@node-rs/argon2` in Node.js, and `golang.org/x/crypto/argon2` in Go.
Follow **NIST SP 800-63B-4 (2025)**: screen against breached-password lists, allow 64+ character
passphrases, avoid arbitrary composition rules or forced periodic rotation without compromise.)*

**Passkeys / WebAuthn & OAuth 2.1:**
- Prefer **Passkeys / WebAuthn (FIDO2)** as phishing-resistant primary authentication or MFA.
- For OAuth/OIDC, audit against **OAuth 2.1**:
  - Authorization Code + **PKCE (`S256`)** mandatory for all clients (public and confidential)
  - Exact redirect URI string matching (no wildcards or open redirectors)
  - No deprecated Implicit (`response_type=token`) or Resource Owner Password Credentials (ROPC) flows
  - Validate `state` and OIDC `nonce`; consider DPoP / sender-constrained tokens for high-value APIs

**JWT security:**
```javascript
// CRITICAL: missing algorithm pinning, issuer, or audience checks
// Vulnerable to RS256 -> HS256 algorithm confusion and cross-service token replay
jwt.verify(token, key);

// SAFE: use modern `jose`, asymmetric EdDSA/ES256, and pin alg + iss + aud
import { jwtVerify } from "jose";
const { payload } = await jwtVerify(token, publicKey, {
  algorithms: ["EdDSA"],        // Prefer EdDSA (Ed25519) or ES256 over HS256
  issuer: "https://auth.example.com",
  audience: "https://api.example.com",
});
```
- **Flag JWT anti-patterns:** `alg: none` acceptance, algorithm confusion (`RS256` public key verified as `HS256` secret), unvalidated `kid` (path traversal/SQLi) or `jku`/`x5u` (SSRF), weak HMAC secrets (< 256 bits), missing `exp`/`nbf`/`iss`/`aud` enforcement, missing token revocation/short TTL + refresh token rotation.

**Session management checklist:**
- Cryptographically random session IDs (>= 128 bits of entropy)
- Regenerate session ID on login and privilege change (prevents session fixation CWE-384)
- Invalidate server-side session on logout; enforce both idle and absolute timeouts

---

## Broken Access Control, Open Redirects, and Race Conditions (OWASP A01 & A06:2025)

- **IDOR / BOLA (API1) & BFLA (API5):** Every object read/write/delete must verify tenant + resource ownership and role/permission on the server, never trusting client-supplied `userId`, `orgId`, or `role`.
- **Mass Assignment (BOPLA / API3):** Never bind raw `req.body` into ORM models; enforce explicit allowlisted DTOs/schemas and filter response fields.
- **Open Redirect (CWE-601) — MEDIUM/HIGH:** Flag `res.redirect(req.query.next)` without validation; allow only relative paths starting with single `/` (not `//evil.com`) or strict origin allowlists.
- **TOCTOU & Race Conditions (CWE-362 / CWE-367) — HIGH:** Audit check-then-act flows (wallet transfers, coupon redemption, seat booking, rate-limit counters, file existence checks). Require database transactions with `SELECT ... FOR UPDATE`, atomic conditional `UPDATE ... WHERE balance >= $1`, unique constraints, or idempotency keys.

---

## Cryptography, TLS 1.3, and Post-Quantum Readiness (OWASP A04:2025)

| Issue | Severity | Fix |
|---|---|---|
| MD5 / SHA-1 / plain SHA-256 for passwords | CRITICAL | Use Argon2id (`argon2-cffi`, `pwdlib`, `@node-rs/argon2`) |
| DES, 3DES, RC4, or AES-ECB | CRITICAL/HIGH | Use AES-256-GCM or ChaCha20-Poly1305 |
| Hardcoded encryption keys or static IVs/nonces | CRITICAL | Use cloud KMS / Vault / OpenBao + unique random nonces |
| TLS 1.0 / 1.1 or unencrypted HTTP | HIGH | Enforce **TLS 1.3** (TLS 1.2 strong suites fallback only) |
| `verify=False` / `rejectUnauthorized: false` | CRITICAL | Never disable TLS certificate verification |
| `Math.random()` / Python `random` for tokens | HIGH | Use `crypto.randomBytes()` / Python `secrets` |
| Long-lived confidential data without PQC roadmap | INFO/LOW | Adopt hybrid PQC TLS (`X25519MLKEM768`, **NIST FIPS 203 ML-KEM**) and plan **FIPS 204 ML-DSA** for long-lived signatures against Harvest-Now-Decrypt-Later (HNDL) |

---

## Security Misconfiguration & API Security (OWASP A02:2025 & API Top 10)

- **Framework flags:** Django `DEBUG = True`, `ALLOWED_HOSTS = ["*"]`, `django-insecure-` secret key; Express/FastAPI `cors({ origin: "*", credentials: true })` or wildcard reflection of `Origin` header.
- **REST & GraphQL API checklist:**
  - Rate limiting & per-tenant quotas on auth, expensive compute, and public endpoints (API4)
  - Strict input validation (type, length, range, enum) and bounded pagination
  - GraphQL: disable introspection in production, enforce query depth & complexity limits, limit batching/aliases
  - Webhook verification: verify HMAC signatures using constant-time comparison (`crypto.timingSafeEqual` / `hmac.compare_digest`) + timestamp replay window (Standard Webhooks)
  - Unsafe API consumption (API10): treat third-party API responses as untrusted input

---

## File Upload, Path Traversal, Zip Slip, and SVG XSS

- **Path Traversal (CWE-22) — CRITICAL:** Resolve canonical paths (`os.path.realpath` / `path.resolve`) and verify `real_path.startswith(real_base + os.sep)`.
- **Zip Slip (CWE-22) — CRITICAL:** When extracting `.zip`/`.tar` archives, validate every entry's resolved target path stays inside the extraction directory (in Python 3.12+, use `tarfile.extractall(..., filter="data")` and manually validate `zipfile` member paths). Enforce max extracted file count and total decompressed bytes to prevent zip bombs.
- **File Uploads & SVG XSS:** Validate file type by magic bytes (not just filename/MIME), regenerate filenames with UUIDs, enforce size limits, store outside the web root or on a dedicated sandboxed domain with `Content-Disposition: attachment` and `Content-Security-Policy: sandbox` (prevents stored SVG/HTML XSS).

---

## Mishandling of Exceptional Conditions & Logging (OWASP A10 & A09:2025)

**Flag these A10:2025 defects:**
- **Fail-open error handling (CRITICAL/HIGH):** `catch (err) { return true; }` or `except Exception: pass` inside auth, rate-limit, signature-check, or permission middleware. Always **fail closed**.
- **Partial-state corruption:** Multi-step mutations without DB transactions/rollbacks or compensating logic when a downstream call fails mid-flight.
- **Verbose error leakage (MEDIUM):** Returning stack traces, SQL errors, file paths, or internal hostnames to clients; use generic external errors (e.g., RFC 9457 `application/problem+json` without internals) and log details server-side with a correlation ID.
- **Logging & Alerting (A09:2025):** Log auth successes/failures, authz denials, privilege changes, and high-risk actions; NEVER log passwords, tokens, session cookies, API keys, or sensitive PII (CWE-532); sanitize newlines/control characters to prevent log injection.
