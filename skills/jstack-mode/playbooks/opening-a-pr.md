# Playbook: Opening a PR

**Invoked at the end of every code-changing playbook. Deliver a clean, reviewable, verified PR with zero slop and explicit unresolved assumptions.**

1. **Isolate & clean commits:** Work on a clean branch/worktree off current trunk (`main`). Organize into small, ordered, independently landable commits (`sequence-verifiable-units`). Never include throwaway prototypes or scratch logs unless the reviewer explicitly needs a committed `decisions.tsv`.
2. **Pre-PR quality & security sweep:**
   - Run `../../unslop/SKILL.md` (`CODE` + `UI` + `NO-COMMENTS` modes) on the diff.
   - Run `../../security-auditor/SKILL.md` on security-sensitive changes (auth, permissions, external input, secrets, IaC, AI/MCP, dependencies).
   - Run the repo's local checks (types, lint, tests) and confirm every check passes on the exact committed head.
3. **Draft the briefing body (`communicate` `DOCS` + `unslop` `PROSE`):**
   - **Title:** Conventional Commits (`type(scope): subject`).
   - **Body (≤40 lines total; omit empty headings):**
     - `## Why` — User/product goal (cite PSP/PDR/spec ID when present)
     - `## What changed` — Concrete summary of behavior and structural changes
     - `## Scope` — Included vs. explicitly excluded
     - `## Tradeoffs` — Key alternatives rejected and why
     - `## Blast Radius` — Proven safety fact or external impact
     - `## Unresolved Assumptions` — Explicit list of assumptions about edge cases, auth, concurrency, or failure modes so reviewers inspect intent rather than skimming blindly
     - `## Verification` — Exact commands run + live surface / holdout scenario proof pointers (link long logs/tables in a file or PR comment instead of pasting)
4. **Open ready for review:** Push the branch and create the PR via the repo's forge CLI (`gh pr create` by default; `draft: false` unless explicitly running a bounded draft-only intake automation).

**Reply:** PR URL, commit list, verification receipts, and any open human review items.
