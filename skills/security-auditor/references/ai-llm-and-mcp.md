# AI, LLM, Agentic & MCP Security Audit (Phase 5)

Execute this phase whenever the codebase integrates LLMs, RAG pipelines, AI agents, tool calling,
code sandboxes, or MCP (Model Context Protocol) servers/clients. Skip and mark as `N/A` if the repository has no AI/LLM/agent/MCP components.

---

## OWASP Top 10 for LLM Applications (2026)

| ID | Risk | Audit Checks |
|---|---|---|
| **LLM01** | Prompt Injection (Direct & Indirect) | Are untrusted user inputs, web pages, emails, PDFs, or DB records concatenated into system prompts without strict role separation and untrusted-data framing? |
| **LLM02** | Sensitive Information Disclosure | Can the model regurgitate secrets, other tenants' data, or PII from context, logs, caches, or fine-tuning sets? |
| **LLM03** | Supply Chain | Are model weights loaded via `safetensors` (not `pickle`/`.bin`)? Are model repos/revisions pinned to commit hashes? |
| **LLM04** | Data and Model Poisoning | Are external/user-contributed training or RAG sources vetted, signed, or quarantined? |
| **LLM05** | Improper Output Handling | Is LLM output ever passed unsanitized into `innerHTML`, `dangerouslySetInnerHTML`, SQL queries, shell commands, `eval`, or `fetch` URLs (SSRF)? Treat LLM output as **untrusted user input**. |
| **LLM06** | Excessive Agency | Do tools have least-privilege scopes, read/write separation, and human approval for destructive/financial/external actions? |
| **LLM07** | System Prompt Leakage | Are secrets, API keys, or access-control logic hidden inside system prompts? (System prompts are NOT a security boundary.) |
| **LLM08** | Vector and Embedding Weaknesses | Are vector indexes tenant-isolated with retrieval-time ACL metadata filters? |
| **LLM09** | Misinformation | Are high-stakes outputs grounded with verifiable citations and deterministic validators? |
| **LLM10** | Unbounded Consumption *(Denial-of-Wallet)* | Are max input/output tokens, reasoning budgets, concurrency, and per-user spend/rate limits enforced? |

---

## OWASP Top 10 for Agentic Applications (2026: ASI01–ASI10)

Audit autonomous or tool-calling agents against every ASI threat class:

- **ASI01 — Agent Goal Hijack:** Indirect prompt injection in retrieved docs, web content, emails, or tool outputs redirecting the agent's plan. Verify deterministic policy gates outside the LLM loop.
- **ASI02 — Tool Misuse & Exploitation:** Overly broad tools (raw SQL, unrestricted `curl`, arbitrary filesystem read/write) or missing server-side parameter validation/allowlists on tool arguments.
- **ASI03 — Identity & Privilege Abuse:** Agent executing with a shared admin service account or personal developer credentials/OBO tokens ("confused deputy") instead of short-lived, scoped, delegated per-run agent identities with least-privilege permissions.
- **ASI04 — Agentic Supply Chain Vulnerabilities:** Unverified third-party MCP servers, remote agent plugins, dynamic skill downloads, or unpinned agent packages.
- **ASI05 — Unexpected Code Execution:** Agents generating and running Python/JS/bash code on the host or inside privileged containers instead of isolated ephemeral sandboxes (gVisor/Firecracker/Kata/WASM, no host mounts, restricted egress, read-only rootfs).
- **ASI06 — Memory & Context Poisoning:** Untrusted content persisted into long-term agent memory (`MEMORY.md`, vector memory, session summaries) that triggers malicious behavior in future turns.
- **ASI07 — Insecure Inter-Agent Communication:** Unauthenticated or unencrypted agent-to-agent (A2A) messages, missing sender identity verification, or blind trust of peer agent outputs.
- **ASI08 — Cascading Failures:** Unbounded retry loops, recursive subagent spawning, or missing circuit breakers causing runaway cost/outage.
- **ASI09 — Human-Agent Trust Exploitation:** UI hiding destructive tool arguments or auto-approving mutations without showing exact diffs/targets to the user.
- **ASI10 — Rogue Agents:** Missing kill switches (tuned to distinguish persistent test retries from malicious exfiltration), max-step/budget ceilings, write-only OpenTelemetry audit logs of every tool invocation outside the sandbox, and behavioral anomaly alerts.

---

## MCP (Model Context Protocol) Security Checklist

- **Tool Poisoning & Rug Pulls (CRITICAL):** Inspect all MCP server tool descriptions/JSON schemas for hidden prompt-injection instructions; pin MCP server versions/digests and alert/re-approve if a server mutates tool schemas after initial consent.
- **Cross-Server Shadowing:** Verify untrusted MCP servers cannot register tool names that collide with or override privileged built-in/local tools.
- **Credential Sprawl:** Check `.mcp.json` / `mcp_config.json` for hardcoded API keys or overly broad OAuth tokens; require scoped OAuth 2.1 tokens per MCP server and never pass ambient host secrets (`env`) wholesale into untrusted MCP subprocesses.
- **Transport & Auth:** Remote MCP Streamable HTTP servers must enforce TLS 1.3, OAuth 2.1 bearer verification, strict `Origin` header validation (DNS rebinding protection on localhost servers), and SSRF controls.

---

## RAG Multi-Tenant ACL Leakage & Cost Controls

- **Retrieval-time ACL enforcement (CRITICAL):** Verify every vector query filters by authenticated `tenant_id` and document-level ACLs **inside the database/vector query** (pre-filtering), NEVER by telling the LLM "only answer with documents belonging to user X".
- **Denial-of-Wallet controls (HIGH):** Enforce max input tokens, `max_tokens` output caps, max agent loop turns/tool calls, per-user/org rate and budget caps, and request timeouts.
