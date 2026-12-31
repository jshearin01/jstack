---
name: task-as-code
description: >
  Generate a reusable, platform-agnostic Python SDK for any task domain using the Task as
  Code (TaC) pattern — aligned with Perplexity's Search as Code, Cloudflare Code Mode,
  Anthropic Programmatic Tool Calling (PTC) / Code Execution with MCP, and smolagents.
  Works both with zero external LLM API keys inside agent harnesses (Claude Code,
  Antigravity, Codex, Cursor, Gemini CLI) via staged host/subagent execution, headless
  CLI adapters, or Core-Only SDKs, AND with direct provider APIs for production/CI.
  Use this skill whenever someone wants to make a complex multi-step task reusable and
  programmable: building an SDK for a domain (design systems, data analysis, document
  processing, code review, market research, competitive intelligence), creating a workflow
  that benefits from sandboxed code execution, parallelism, and composable primitives, or
  packaging agentic task logic so any LLM or agent harness can orchestrate it via Python.
---

# Task as Code (TaC)

Meta-skill for building reusable, typed Python SDKs (`<task_name>_sdk`) so an agent harness writes compact Python orchestration code inside an isolated sandbox instead of burning tokens on serial JSON tool loops.

**Three Layers:** (1) **Control Plane** (any coding agent reading consumer `SKILL.md`), (2) **SDK Layer** (`core.py` deterministic ops, optional `llm.py`, `utils.py`), and (3) **State Layer** (`orchestrate.py` atomic `state.json`, `turns.jsonl`, and disjoint `.tac_state/jobs/<batch>/` shards).

Read [references/pattern-theory.md](references/pattern-theory.md) for the full theory and ecosystem map, and [references/build-and-validate-guide.md](references/build-and-validate-guide.md) for module layouts, snippets, and the final output checklist.

## Execution Modes (Zero-API-Key First)

| Mode | Trigger / Setup | How Intelligence Runs | Best For |
|---|---|---|---|
| **1. Staged (Keyless Default)** | `TAC_BACKEND=staged` or `auto` | `prepare_*_jobs()` writes chunked shards -> host or parallel subagents solve -> `apply_*_results()` validates typed output | Any coding agent harness with zero extra API keys |
| **2. Core-Only (`--no-llm`)** | Scaffold with `--no-llm` | Deterministic Python filters/transforms/persists; host agent reasons directly over compact summaries | Domains needing only 1-2 reasoning steps |
| **3. Headless CLI (Optional)** | `TAC_BACKEND=cli` / `TAC_CLI_CMD` | `utils.call_llm()` runs local authenticated CLI (`claude -p`, `codex exec`, `gemini -p`) | Local synchronous automation without separate API keys |
| **4. Direct Provider API** | `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY` | `utils.call_llm()` calls provider APIs (or injectable `client=fn` / MCP `sampling/createMessage`) | Production services, CI pipelines, remote sandboxes |

## When to Use vs. Skip

Use TaC when a task has 5+ repeatable operations, large intermediate data that belongs in Python memory, and workflows that vary per request. Skip TaC when a single prompt or shell script solves the problem.

## Sandboxing & Safety (Mandatory)

Never run LLM-generated orchestration scripts directly on a developer workstation or production host with ambient secrets. Run inside **E2B / Modal / Daytona**, **Cloudflare Sandboxes**, **rootless Docker/Podman** (`--read-only`, `--cap-drop=ALL`, `--pids-limit`, egress proxy), or **Pyodide / WASM**. Prefer Staged or Core-Only mode so sandboxes hold zero LLM keys; when Direct API mode is required, broker calls through a least-privilege egress proxy with strict timeouts, resource caps, and output truncation.

## Six-Step Build Workflow

1. **Analyze the Domain:** Define goal, deterministic primitives (`core.py`), whether `llm.py` is needed (or `--no-llm`), dataclass/Pydantic v2 contracts, and multi-turn `TaskState`. Read [references/sdk-design.md](references/sdk-design.md) before coding.
2. **Design the Primitive Hierarchy:**
   - **Tier 1 (`core.py`):** Atomic deterministic functions (`fetch_`, `filter_`, `dedupe_by`, `score_`, `transform_`, `segment_`). Zero LLM calls.
   - **Tier 2 (`llm.py`, optional):** One module-level `_PROMPT_*` constant per op, sharing one typed parser across keyless `prepare_<op>_jobs` / `apply_<op>_results` and direct `<op>` / `<op>_many`.

| Domain Type | Core Primitives (`core.py`) | Intelligence Primitives (`llm.py`) |
|---|---|---|
| Retrieval | `fetch_`, `filter_`, `dedupe_by`, `score_` | `extract_`, `verify_` (+ staged shard pair) |
| Generation | `parse_spec_`, `validate_`, `assemble_` | `plan_`, `generate_`, `refine_` (or `--no-llm`) |
| Analysis | `load_`, `profile_`, `segment_`, `score_` | `classify_`, `summarize_` (+ staged shard pair) |
| Transformation | `read_`, `map_`, `normalize_`, `write_` | `enrich_`, `infer_` (+ staged shard pair) |

3. **Scaffold:** Run `python3 scripts/scaffold_sdk.py <task-name> [output-dir] [--no-llm]` (details in [references/build-and-validate-guide.md](references/build-and-validate-guide.md)).
4. **Implement Modules:** Build `core.py` (typed + explicit timeouts), optional `llm.py`, `orchestrate.py` (atomic `tmp.replace()` + disjoint shards), and `utils.py`.
5. **Write Examples & Prompt:** Add `examples/staged_usage.py`, `examples/simple_usage.py`, `examples/agentic_usage.py`, and concise `prompts/system.md` (<2,000 tokens).
6. **Generate & Strictly Validate Consumer `SKILL.md`:**
   ```bash
   python3 scripts/gen_consumer_skill.py <task-name>-sdk/
   python3 scripts/validate_sdk.py <task-name>-sdk/ --strict
   ```

## Reference Files & Scripts

| Path | Purpose |
|---|---|
| [references/pattern-theory.md](references/pattern-theory.md) | TaC theory, keyless modes (Staged, Core-Only, CLI, MCP Sampling), ecosystem, sandboxing |
| [references/sdk-design.md](references/sdk-design.md) | Naming, dataclasses/Pydantic v2, staged job shards, pluggable `call_llm`, testing |
| [references/build-and-validate-guide.md](references/build-and-validate-guide.md) | Scaffolded layout, module implementation rules, examples, and full output checklist |
| [references/skill-output-template.md](references/skill-output-template.md) | Consumer `SKILL.md` template with Zero-API-Key host/subagent pattern |
| [scripts/scaffold_sdk.py](scripts/scaffold_sdk.py) | Scaffold `<task-name>-sdk/` (`--package`, `--no-llm`) |
| [scripts/validate_sdk.py](scripts/validate_sdk.py) | Import, AST, state & staged roundtrip, frontmatter, and `--strict` validator |
| [scripts/gen_consumer_skill.py](scripts/gen_consumer_skill.py) | Introspect SDK modules and generate clean consumer `SKILL.md` |
