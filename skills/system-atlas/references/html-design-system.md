# Editorial HTML Brief Design System (`system-atlas`)

Use this craft bar whenever authoring a **Repo Architecture & Factory Brief** (`docs/factory-cockpit.html`) or **Per-PR Interactive Review Surface** (`.audit/pr-<slug>-review.html`).

## Non-Negotiable Quality Rules

1. **Synthesize real meaning — never dump raw file counts or empty tables.**
   - Read the actual code, specs, ADRs, linters, and recent commits before writing a single tag.
   - Omit any section that has nothing real to show (never render placeholder boxes like *"No screenshots found"* or *"No formal specs yet"*).
   - Never invent synthetic readiness percentages from naive filename checks; write an honest, evidence-backed engineering assessment instead.
2. **Single self-contained `.html` file, zero local server, zero broken offline/CSP dependencies:**
   - Must open directly via `file://` and inside sandboxed HTML preview iframes with zero build step and zero local server.
   - Render all diagrams and sparklines as zero-dependency inline `<svg>` so nothing breaks offline or under strict preview CSP rules.
3. **Interactive state persisted to `localStorage` with Reset / Clear:**
   - Persist theme preference (`light`/`dark`), active tab, collapsible deck state, diagram selection, and triage queues under a namespaced key (`jstack-brief:<repo>:v2`).
   - Always include a visible **Reset / Clear State** button in the header (and mobile settings drawer).
4. **Visual, Accessibility, and Plain-English Standards:**
   - Warm-neutral canvas (`#f6f6f3` light / `#10100f` dark), crisp 1px borders, calm semantic accents (`blue`, `green`, `amber`, `red`, `purple`, `teal`), zero neon glow blobs or AI-slop gradients.
   - Always include `[hidden] { display: none !important; }` so display rules never override HTML `hidden`.
   - Mobile-first (`<= 680px` equal-flex visible tab bar with zero hidden horizontal scroll, secondary controls tucked behind a `⚙` drawer, responsive tables, and vertical Top -> Center -> Bottom SVG diagram flip at `<= 640px`).
   - **Plain-English Copy + Hover/Tap `?` Tooltips + Zero Em-Dashes:** Avoid cryptic jargon and never use em-dashes (`—`) in cockpit prose. Pair every non-obvious concept with an accessible `?` tooltip button that works on desktop hover/focus and mobile tap (bottom card with `×` close on phones).
   - Keep visual flow diagrams crisp (**<=6–8 meaningful nodes** per diagram, plain English labels, real file citations).

## Required Components to Include

### For Unified Repo Factory Cockpits (`docs/factory-cockpit.html`)
- **Embedded Deterministic JSON Data (`<script id="jstack-cockpit-data" type="application/json">`):** Hydrated by `skills/system-atlas/scripts/build_cockpit.py` from `gather_facts.py` + conflict-free `docs/cockpit/pr-notes/*.json` so live counts and PR history never drift or conflict across parallel PRs.
- **30-Second Health Pulse + Collapsible Latest-PR Command Deck + Variant B 6-Tab Bar:** Slim sticky pulse bar showing live version, latest PR, strategy alignment, and counts (`Theme` and `Reset / Clear State` in header / mobile `⚙` drawer). Below it, a collapsible Latest-PR Command Deck sits above an always-visible equal-flex 6-tab bar (`Factory Status`, `Architecture`, `Factory Loop`, `Checks & Lints`, `Skills & Ops`, `Prototypes`) with focused sub-pills inside multi-view tabs:
- **Tab 1 (`Factory Status`):** 4 SVG trend sparklines hydrated from embedded JSON with plain-English hints and `?` tooltips, Product Strategy (`PSP.md`) alignment card, Latest PR summary card, and responsive PR History table rendered directly from `prNotes`.
- **Tab 2 (`Architecture`, `id="dep-explorer"`):** Sub-pills switching between:
  - **Live Repo Topology:** Pinned Big-Picture System Topology minimap with clickable deployment layers and service chips above a 100%-width pan/zoom inline `<svg>` stage (`Fit`, `+`, `-`) using real infrastructure-typed SVG shapes (Browser/ADE chrome, Container/CLI accent box, Queue/IaC stadium, DB/Git cylinder, External dashed box), PR change highlights with hover/tap diff tooltips, and automatic vertical layout at `<= 640px`.
  - **4-Layer Control Plane & 6 Playbook Sequences:** Interactive 4-layer architecture inspector and step-through playbook sequence diagrams.
- **Tab 3 (`Factory Loop`):** Sub-pills switching between the **Animated 7-Stage Loop**, **Concurrency & Live Gantt Simulator**, and **Four Production Lifecycle Blueprints**.
- **Tab 4 (`Checks & Lints`):** Active automated checks, past bugs converted into permanent checks, linter bypass audit, and interactive *Suggested Next Checks to Automate* triage queue persisted to `localStorage`. Every suggested check row MUST open an accessible detail modal (`role="dialog"`, `Esc`/backdrop/`×` close, responsive bottom-sheet on `<= 640px`) showing problem statement, implementation plan, touched files, verification proof command, and 1-click Copy Agent Prompt.
- **Tab 5 (`Skills & Ops`):** Sub-pills switching between the **Interactive Skill & Playbook Constellation** (displaying live `SKILL.md` line counts) and **Repo Tree, Active Tasks & File Footprint**.
- **Tab 6 (`Prototypes`):** Toggleable live `<iframe srcdoc>` preview of the latest single-HTML prototype plus Download HTML buttons for recent prototypes.

### For Per-PR Interactive Review Surfaces (`.audit/pr-<slug>-review.html`)
- **Blast-Radius Safety Fact** (from `investigate` `BLAST-RADIUS` — executed proof, never vague assertions).
- **Architecture Delta** (focused flow diagram + table of *only* the boundaries/contracts touched and any new code suppressions).
- **Proof & Visual Captures** (embedded Playwright screenshots or executed command outputs).
- **Interactive Assumption Triage:** `Accept` / `Shift Left` / `Block` buttons + reviewer notes saved in `localStorage` + **1-click Copy Review Verdict** + **Reset / Clear State**.
