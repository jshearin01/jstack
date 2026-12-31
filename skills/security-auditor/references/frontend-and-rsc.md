# Frontend & Full-Stack Framework Security Audit (Phase 3)

Audit browser surfaces, full-stack frameworks (Next.js/RSC, Vite, Vue/Nuxt, SvelteKit, Astro, Angular, Expo), security headers, client storage, and third-party assets.

---

## XSS — Cross-Site Scripting (CWE-79)

**Flag these sinks as CRITICAL or HIGH when reachable by untrusted or LLM-generated data:**

```javascript
// Vanilla DOM — CRITICAL
element.innerHTML = userInput;
element.outerHTML = userInput;
element.insertAdjacentHTML("beforeend", userInput);
document.write(userInput);

// Code execution sinks — CRITICAL
eval(userInput);
new Function(userInput)();
setTimeout(userInput, 100);     // string argument form

// React escape hatches — HIGH (must sanitize with DOMPurify + block javascript: URLs)
<div dangerouslySetInnerHTML={{ __html: userInput }} />
<a href={userProvidedUrl}>Link</a>   // Validate protocol is http:/https:, never javascript:

// Vue, Svelte, Angular XSS sinks — HIGH
// Vue:     <div v-html="userInput" />
// Svelte:  {@html userInput}
// Angular: sanitizer.bypassSecurityTrustHtml(userInput) / [innerHTML]="userInput"

// jQuery unsafe sinks — HIGH
$(element).html(userInput);
$(element).append(userInput);
```

**DOM-based XSS & cross-window sources:**
- `location.hash`, `location.search`, `location.href`, `document.referrer`, `window.name`
- `window.addEventListener("message", ...)` — verify strict `event.origin === "https://trusted.example"` (never `.includes()` or regex without anchors)
- **SVG XSS:** User-uploaded or inline `<svg>` payloads can embed `<script>` or `onload=` handlers; sanitize SVGs rigorously or serve from a sandboxed origin with `Content-Disposition: attachment`

**Safe patterns to confirm:** `textContent` instead of `innerHTML`, DOMPurify with strict config,
Trusted Types policies, and strict URL protocol validation (`new URL()` checking `http:`/`https:`).

---

## React Server Components (RSC) & Server Actions Security

For Next.js App Router and other RSC/full-stack frameworks, audit these 2025–2026 threat classes:

- **Middleware-only auth bypass (CRITICAL):** Never rely exclusively on `middleware.ts` / `proxy.ts`
  for authentication or authorization (historical Next.js header-spoofing bypasses proved edge
  middleware must be defense-in-depth only). Verify auth + authz inside every Server Action,
  Route Handler, and Data Access Layer (DAL) function.
- **Server Actions are public POST endpoints (HIGH/CRITICAL):** Every `'use server'` function
  can be invoked directly with arbitrary payloads. Verify every Server Action:
  1. Authenticates the caller (`getSession()`) and verifies resource ownership/roles.
  2. Validates all arguments with a runtime schema (Zod/Valibot) — TypeScript types disappear at runtime.
  3. Does not pass raw closure variables containing secrets to client-bound payloads.
- **RSC Flight protocol & deserialization risks:** Keep React / Next.js / RSC bundler packages
  patched against Flight deserialization CVEs; never pass unvalidated user input into dynamic
  server module loaders or `eval`.
- **Server-to-client secret leakage:** Confirm server-only modules use `import 'server-only'`,
  DTOs strip sensitive fields (password hashes, internal IDs, PII) before crossing the RSC
  serialization boundary, and no `process.env.*` secrets leak into `'use client'` files.

---

## Security Headers, CSP, and Browser Isolation

**Check HTTP response headers. Flag missing or weak values:**

| Header | Recommended Value | Risk if Missing/Weak |
|---|---|---|
| `Content-Security-Policy` | `default-src 'self'; script-src 'nonce-...' 'strict-dynamic'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; require-trusted-types-for 'script'` | HIGH — XSS & clickjacking amplification |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains; preload` | HIGH — SSL stripping / downgrade |
| `X-Content-Type-Options` | `nosniff` | MEDIUM — MIME sniffing |
| `Cross-Origin-Opener-Policy` | `same-origin` | MEDIUM — XS-Leaks / cross-origin window access |
| `Cross-Origin-Resource-Policy` | `same-origin` (or `same-site` as needed) | MEDIUM — cross-origin resource reading / Spectre |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | LOW — URL/token leakage in Referer |
| `Permissions-Policy` | Disable unused APIs (`camera=(), microphone=(), geolocation=()`) | LOW-MEDIUM |
| `X-Frame-Options` | `DENY` (legacy fallback alongside CSP `frame-ancestors`) | MEDIUM — clickjacking on older clients |

**CSP weaknesses to flag:**
- Missing CSP entirely or missing `frame-ancestors` — HIGH
- `script-src *` or `default-src *` — HIGH
- `'unsafe-inline'` or `'unsafe-eval'` in `script-src` without nonce/`'strict-dynamic'` — MEDIUM-HIGH
- Missing **Trusted Types** (`require-trusted-types-for 'script'`) in high-security SPAs — LOW-MEDIUM

---

## Authentication, Sessions, and CSRF (Frontend)

```javascript
// INSECURE: localStorage / sessionStorage accessible to any XSS script — HIGH
localStorage.setItem("token", jwtToken);

// SECURE: HttpOnly cookies inaccessible to JavaScript
// Set-Cookie: __Host-session=...; HttpOnly; Secure; SameSite=Lax; Path=/
```

**CSRF protection checklist:**
- Validate `Sec-Fetch-Site` (`same-origin` / `same-site`) and `Origin` headers on state-changing requests
- Use `SameSite=Lax` or `SameSite=Strict` + `__Host-` cookie prefix on session cookies
- Require anti-CSRF tokens (synchronizer or double-submit with HMAC) for cross-site form posts or legacy browser support

---

## Client-Side Sensitive Data & Public Env Var Exposure

Every public prefix below is **inlined into client JavaScript** and visible to all users — NEVER
store secrets, database URLs, or private API keys in them:

- **Vite:** `VITE_*`
- **Next.js:** `NEXT_PUBLIC_*`
- **Astro:** `PUBLIC_*`
- **SvelteKit:** `PUBLIC_*`
- **Nuxt:** `NUXT_PUBLIC_*`
- **Expo / React Native:** `EXPO_PUBLIC_*`
- **Legacy CRA (deprecated):** `REACT_APP_*`

Flag any `process.env.DATABASE_URL`, `JWT_SECRET`, `SUPABASE_SERVICE_ROLE_KEY`, or private AI keys
referenced in client components as **CRITICAL**.

---

## Third-Party Frontend Assets

- CDN-loaded `<script>` / `<link>` tags missing Subresource Integrity (`integrity="sha384-..."` + `crossorigin="anonymous"`) — MEDIUM
- Third-party analytics/tag managers loaded on authentication, checkout, or PII screens — MEDIUM-HIGH
