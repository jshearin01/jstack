# System Context — `demo-full`

- Stage: Stage 1 Modular Monolith (Node 22 API + static admin UI)
- Runtime: Single region, 2 API instances, PostgreSQL primary
- Invariants: Idempotency keys required on billing writes; conflict-free PR notes under `docs/cockpit/pr-notes/`.
