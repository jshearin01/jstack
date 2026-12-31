# Task as Code (TaC): Build, Module & Validation Guide

Detailed scaffolding layout, module implementation notes, examples, and checklist extracted from `../SKILL.md`.

## Scaffolded SDK Layout

Run `scaffold_sdk.py` (`--no-llm` for a zero-dependency Core-Only SDK):

```bash
python3 scripts/scaffold_sdk.py <task-name> [output-dir]
python3 scripts/scaffold_sdk.py <task-name> [output-dir] --no-llm
```

```text
<task-name>-sdk/
├── SKILL.md                  # Consumer skill (generate in Step 6)
├── pyproject.toml            # Modern packaging (uv / pip install -e .)
├── requirements.txt          # Direct dependency pins
├── <task_name>_sdk/          # Unique package namespace (avoids `sdk` collisions)
│   ├── __init__.py           # Exports core, [llm,] orchestrate, utils submodules
│   ├── core.py               # Deterministic primitives
│   ├── llm.py                # Prompts + staged (prepare/apply) + direct/CLI ops
│   ├── orchestrate.py        # TaskState + atomic save/load + job-shard staging + loop
│   └── utils.py              # Pluggable call_llm (staged/cli/api/callable), retry, batch
├── examples/
│   ├── simple_usage.py       # Stateless single-turn example
│   ├── staged_usage.py       # Zero-API-key staged host/subagent example (full SDK)
│   └── agentic_usage.py      # Multi-turn agentic example with state persistence
└── prompts/
    └── system.md             # Control-plane system prompt (<2,000 tokens)
```

## Module Implementation Rules

### `<task_name>_sdk/core.py`
- Deterministic Python with explicit I/O timeouts (`timeout: float = 30.0` for HTTP/file reads) and zero LLM calls.
- Every public function carries full parameter + return type hints and docstrings (Args/Returns/Example).
- Reuse `dedupe_by` from `.utils` instead of duplicating logic.

### `<task_name>_sdk/llm.py` (Omitted with `--no-llm`)
Each operation owns one module-level `_PROMPT_*` constant and shares one typed parser (`parse_<op>_result`) across both keyless staged execution and direct API/CLI execution:

```python
from pathlib import Path
from typing import Any
from . import orchestrate
from .utils import call_llm, parse_json_robust

# 1) Keyless Staged Execution (works inside any agent harness with zero API keys):
#    manifest = llm.prepare_classify_jobs(texts, categories, batch_dir=Path(".tac_state/jobs/run1"))
#    -> Host agent or parallel subagents solve shard_k.json -> results_k.json
#    results, missing = llm.apply_classify_results(batch_dir=Path(".tac_state/jobs/run1"))
#
# 2) Direct / CLI / Custom Callable Execution:
#    results = llm.classify_many(texts, categories, client=my_client_or_callable)
```

Because `anthropic`, `openai`, and `google-genai` depend on **Pydantic v2**, you may define `BaseModel` result schemas for both staged JSON Schema manifests and native Structured Outputs (see [sdk-design.md](sdk-design.md)).

### `<task_name>_sdk/orchestrate.py` & `utils.py`
- **`orchestrate.py`:** `TaskState`, atomic `save_state` (`tmp_file.replace(state_file)`), `load_state`, `run_task_loop`, `resume_task_loop`, plus disjoint shard staging (`JobItem`, `stage_job_shards`, `load_result_shards`, `missing_job_ids`).
- **`utils.py`:** `call_llm` (`TAC_BACKEND=auto|staged|cli|api`), injectable callables (`client=fn`), headless CLI adapter (`claude -p`, `codex exec`, `gemini -p`, or `TAC_CLI_CMD`), Anthropic/OpenAI Responses/Gemini adapters, `StagedExecutionRequired`, `parse_json_robust`, `retry`, `batch`, `dedupe_by`, and `flatten`.

## Examples, Consumer `SKILL.md` & Output Checklist

- Write `examples/staged_usage.py` (runnable with zero secrets), `examples/simple_usage.py`, `examples/agentic_usage.py`, and concise `prompts/system.md` (<2,000 tokens).
- Generate and validate the consumer skill:
  ```bash
  python3 scripts/gen_consumer_skill.py <task-name>-sdk/
  python3 scripts/validate_sdk.py <task-name>-sdk/ --strict
  ```
- Verify against [skill-output-template.md](skill-output-template.md):
  - `<task_name>_sdk/__init__.py` exports `core`, [`llm`,] `orchestrate`, `utils` (`__all__`).
  - Every public function has full type annotations and docstrings.
  - Every `llm.py` op uses one `_PROMPT_*` constant, shares its parser across staged & direct entry points, and propagates `StagedExecutionRequired` / `LLMConfigError`.
  - `orchestrate.py` passes atomic `TaskState` JSON roundtrip and disjoint shard staging.
  - `pyproject.toml` and `requirements.txt` keep provider SDKs optional for keyless runs.
  - `validate_sdk.py <path> --strict` exits 0 and consumer `SKILL.md` stays <500 lines with zero `TODO` placeholders.
