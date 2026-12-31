---
name: prompt-engineering
description: Expert LLM prompt engineering skill for creating new prompts and optimizing existing ones. Use this skill whenever a user wants to write, improve, refine, audit, compress, cache-optimize, secure, or evaluate any prompt for any LLM (Claude, OpenAI, Gemini, Llama, Qwen, DeepSeek, etc.). Trigger on requests like "write me a prompt", "improve this prompt", "make my prompt shorter", "why isn't my prompt working", "optimize this system prompt", "help me get better results from AI", "reduce tokens in my prompt", "add structured outputs", "prevent prompt injection", or any time the user pastes a prompt and wants help with it. Also use when building system prompts, tool descriptions, multimodal prompts, or eval harnesses for AI applications, agents, and workflows.
---

# Prompt Engineering Skill

Create new prompts from scratch or audit, secure, cache-optimize, and evaluate existing ones to maximize reliability while minimizing latency and token cost. Load references on demand for API snippets, templates, and before/after compression examples.

## Core Workflow

### 1. Establish Goal & Constraints
Before editing or authoring, identify:
1. **Task:** Classify, extract, generate, reason, tool-use, or analyze media.
2. **Model Tier & Provider:** Standard/fast instruction model vs. native reasoning/thinking model (Anthropic Claude, OpenAI, Google Gemini, or open-weights).
3. **Context & Constraints:** API call, multi-turn agent loop, RAG, or batch job; latency, cache-hit, schema, and untrusted-input boundaries.
4. **Failure Mode:** Read any existing prompt completely before diagnosing.

### 2. Diagnose Existing Prompts

| Problem | Common Cause | Fix |
|---|---|---|
| Inconsistent format / parse errors | Prose format instructions or legacy `json_object` | Use native **Structured Outputs** (JSON Schema) + 1-2 schema-aligned examples |
| Hallucination | No grounding constraint or uncertainty permission | Require citations/quoting + explicit `"unknown"` / `null` escape hatch |
| Slow or bloated reasoning | Manual CoT (`"Think step by step"`) on a native reasoning model | Remove manual CoT; tune provider `reasoning_effort` / thinking budget |
| Wrong tone/style | No style spec | Add concise role + tone rules (use personas for style, not factual authority) |
| Ignores instructions | Buried, redundant, or contradictory rules | Move critical rules to top (`system`/`developer` role); resolve contradictions |
| Complex task fails | Single-prompt overload | Split into a prompt chain or tool-assisted workflow with deterministic checks |
| High API spend | Dynamic variables at the top, busting prefix cache | Reorder for **Prompt Caching** (static prefix, dynamic suffix) + compress filler |
| Agent calls wrong tools / loops | Vague tool descriptions, no stop criteria | Add explicit when-to-use / when-not-to-use rules + max-step guard |
| Prompt injection / data leakage | Untrusted data mixed with instructions | Enforce **Instruction Hierarchy** + XML delimiters + least-privilege tool validation |

### 3. Apply Techniques (Standard vs. Reasoning Models)

Read [references/techniques.md](references/techniques.md) for API snippets and [references/templates-and-providers.md](references/templates-and-providers.md) for templates and provider quirks.

- **Clarity & Delimiters:** State exact scope, edge cases, and output shape; separate sections with XML tags (`<instructions>`, `<context>`, `<examples>`, `<untrusted_input>`).
- **Native Structured Outputs:** Use provider JSON Schema decoding (`output_config.format` on Claude without prefilling; Responses API `text.format` strict JSON Schema on OpenAI; `response_mime_type` + `response_schema` on Gemini).
- **Standard vs. Reasoning Models:** Standard models gain from brief `<analysis>` CoT and 3-5 diverse few-shot examples. Native reasoning models should **never** get manual `"Think step by step"` text; set API reasoning/thinking budgets instead.
- **Safety, Agents & Multimodal:** Isolate untrusted content strictly as data; treat tool descriptions and stopping criteria as first-class prompts; place shared multimodal media before dynamic queries so prefixes cache.
- **Eval-Driven Optimization:** Never tune by vibes alone; validate edits against golden + adversarial regression evals (or optimize with **DSPy** / **GEPA**).

### 4. Cost & Latency Optimization (Cache First, Compress Second)

Order every prompt strictly from most-static to most-dynamic for **50-90% prefix cache savings**:
1. System / developer instructions & behavioral rules (static)
2. Tool definitions & JSON schemas (static)
3. Shared reference docs / few-shot examples (semi-static)
4. Conversation history (append-only)
5. Per-request variables: timestamps, user IDs, retrieved chunks, current user query (**always last**)

Then apply **20-40% token compression** (see [references/compression-examples.md](references/compression-examples.md)): cut filler phrases, state each rule once with imperative verbs, use lists for multi-part rules, and bound output length (output tokens cost 3-5x input). Never cut schema constraints, high-leverage examples, security boundaries, or uncertainty permissions.

### 5. Delivery Bar
Return: (1) copy-paste ready prompt in cache-friendly order, (2) token/cache impact estimate, (3) concise rationale for each change, and (4) non-obvious API config or 3 verification test cases.

## Common Anti-Patterns & Technique Trade-Offs

| Anti-Pattern | Fix |
|---|---|
| Manual CoT sent to a native reasoning model | Remove manual CoT; set API reasoning effort / thinking budget |
| Deprecated prefilling or `json_object` | Switch to native provider JSON Schema Structured Outputs |
| `Current time: {{now}}` at line 1 of system prompt | Move volatile timestamps/IDs to the final user turn |
| Unescaped user/web text concatenated into policy | Wrap in `<untrusted_input>` with explicit data-only instruction |
| Contradictory rules (`"Be brief but thorough"`) | Bound explicitly (`"Cover these 3 points in <=100 words"`) |

| Technique | Cost Impact | Benefit | When to Use |
|---|---|---|---|
| Prompt caching layout | **-50% to -90%** | Very High | Repeated system prompts, tools, RAG, agents |
| Native Structured Outputs | Zero-Low | Very High | Any programmatic JSON/schema output |
| Instruction hierarchy + delimiters | Low | High | Any prompt touching untrusted user/external data |
| Few-shot examples | Medium (cached) | Very High | Format-critical, nuanced, or classification tasks |
| Native reasoning effort/budget | Medium-High | Very High | Hard logic, coding, math, multi-constraint planning |
| Eval-driven / DSPy / GEPA tuning | Upfront eval cost | Very High | Production prompts with measurable quality metrics |

## Reference Files (Load on Demand)

- [references/templates-and-providers.md](references/templates-and-providers.md): Copy-paste prompt templates (cache-friendly system, few-shot, reasoning, extraction) and Claude/OpenAI/Gemini/open-weights provider notes
- [references/techniques.md](references/techniques.md): Deep dive on structured outputs, reasoning vs. standard models, caching, agentic/tool prompting, injection defense, multimodal prompting, and DSPy/GEPA
- [references/compression-examples.md](references/compression-examples.md): Side-by-side prompt compression and cache-friendly restructuring examples
