# Product Strategy Philosophy — `demo-full`

## North Star
Run reliable B2B subscription billing with strict API contracts and predictable latency.

## Explicit Anti-Goals (Never Build)
1. **No speculative LLM calls on deterministic invoice math.** Use L0 deterministic code for totals and tax rules.
2. **No silent destructive migrations.** All schema changes follow expand-contract.
