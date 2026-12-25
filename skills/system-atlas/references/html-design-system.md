# Editorial HTML Brief Design System (`system-atlas`)

Use this craft bar whenever authoring a **Repo Architecture & Factory Brief** (`docs/factory-cockpit.html`) or **Per-PR Interactive Review Surface** (`.audit/pr-<slug>-review.html`).

## Non-Negotiable Quality Rules

1. **Synthesize real meaning — never dump raw file counts or empty tables.**
   - Read the actual code, specs, ADRs, linters, and recent commits before writing a single tag.
   - Omit any section that has nothing real to show (never render placeholder boxes like *"No screenshots found"* or *"No formal specs yet"*).
   - Never invent synthetic readiness percentages from naive filename checks; write an honest, evidence-backed engineering assessment instead.
2. **Single self-contained `.html` file, zero local server, CDNs allowed:**
   - Must open directly via `file://` in any desktop or mobile browser with zero build step and zero local server.
   - CDNs are allowed (e.g., Mermaid, Google Fonts, Lucide/Chart.js), but every diagram/table must degrade cleanly if opened offline.
3. **Interactive state persisted to `localStorage` with Reset / Clear:**
   - Persist theme preference (`light`/`dark`), active tab, and reviewer checklists (`2 AM Readiness`, `PR Assumption Triage`, or team audit ticks) under a namespaced key (`jstack-brief:<repo>:v1`).
   - Always include a visible **Reset / Clear State** button in the header or checklist footer.
4. **Visual & Typography Standards (Editorial Precision):**
   - Warm-neutral canvas (`#fbfbfa` light / `#121211` dark), crisp 1px borders (`#e2e2dd` / `#2e2e2c`), calm semantic accents (`blue` info, `green` verified, `amber` warning/gap, `rust` risk), zero neon AI-slop glow blobs or purple gradients.
   - Mobile-responsive (`<= 680px` stacks grids and converts tables cleanly; sticky pill tab nav with mobile `<select>` jump fallback).
   - Keep visual flow diagrams crisp (**≤6–8 meaningful nodes** per diagram, plain English labels, real `file:line` citations).
   - Filter every word of prose through `unslop` (`PROSE` mode): short, direct, active sentences; no buzzword padding.

## Required Components to Include

### For Repo Factory Briefs (`docs/factory-cockpit.html`)
- **Executive Header & Key Metrics (3–4 real, grounded numbers only)** — e.g., active guardrails, real suppression count, verified skills/modules, coupling/cycles, CI status.
- **Tab 1 — Separated Systems Architecture Diagrams (Anti-Lumping Rule):** Never collapse distinct architectures into generic stacked layer boxes. Separate distinct architectural planes (each with its own full systems diagram showing individual subsystems, internal pipelines, stores, and data/control arrows as crisp inline SVG or Mermaid) plus **Key Architectural Trade-offs** (*why* it's built this way).
- **Tab 2 — Granular Dependencies & Coupling Breakdown:** Interactive SVG **Subsystem Dependency Graph** (filterable by plane; clicking any node highlights upstream/downstream edges and opens its detail card with exact internal scripts/sub-modules, inputs/outputs, fan-in/fan-out), a **Caller-to-Module Routing Matrix** (`file_edges`), circular-dependency audit, and **External & Toolchain Dependencies** parsed from real manifests.
- **Tab 3 — Recent Updates & Why:** Plain-English digest of recent PRs/commits (*what changed for users/engineers, what was shifted left, what was cut*).
- **Tab 4 — Lints, Guardrails & Factory Posture:** What mechanical checks actually run today, exact lint/type suppressions (distinguishing intentional negative type tests from real suppressions), honest **Gaps & Next Shift-Left Actions**, and how this repo connects to the `jstack` loop.
- **Tab 5 — Visual / Functional Reality & 2 AM Ownership:** Real UI captures/mockups or core user journeys (only when applicable) + interactive **2 AM Cognitive-Ownership Checklist** persisted in `localStorage` with **Reset / Clear State**.

### For Per-PR Interactive Review Surfaces (`.audit/pr-<slug>-review.html`)
- **Blast-Radius Safety Fact** (from `investigate` `BLAST-RADIUS` — executed proof, never vague assertions).
- **Architecture Delta** (focused flow diagram + table of *only* the boundaries/contracts touched and any new code suppressions).
- **Proof & Visual Captures** (embedded Playwright screenshots or executed command outputs).
- **Interactive Assumption Triage:** `Accept` / `Shift Left` / `Block` buttons + reviewer notes saved in `localStorage` + **1-click Copy Review Verdict** + **Reset / Clear State**.
