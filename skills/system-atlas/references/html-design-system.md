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

### For Target-Repo Factory Cockpits (`docs/factory-cockpit.html`)
- **Target-Repo-Only Invariant:** Every diagram, layer, sequence, state machine, metric, and module in `docs/factory-cockpit.html` MUST model **the target repository's own software system**. Never copy `jstack`'s own 4-layer skill control plane, 7-stage factory loop, 6 `jstack` playbook sequences, Execution-DAG Gantt simulator, or 23-skill constellation into a consumer application's cockpit (those views belong exclusively inside `jshearin01/jstack` itself).
- **Embedded Deterministic JSON Data (`<script id="jstack-cockpit-data" type="application/json">`):** Hydrated by `skills/system-atlas/scripts/build_cockpit.py` from `gather_facts.py` + conflict-free `docs/cockpit/pr-notes/*.json`. For target repos, `build_cockpit.py` emits `repoKind: "application"`, real `version` (from `package.json` / `pyproject.toml`), `counts` (`totalFiles`, `codeFiles`, `modules`, `circularDeps`, `externalDeps`, `ciWorkflows`, `realBypasses`, `prNotes`), `modules`, `internalEdges`, and `prNotes` with zero `jstack`-meta fields.
- **30-Second Health Pulse + Collapsible Latest-PR Command Deck + Variant B Tab Bar:** Slim sticky pulse bar showing live app version, latest PR, strategy alignment, and real counts (`Theme` and `Reset / Clear State` in header / mobile `⚙` drawer). Below it, a collapsible Latest-PR Command Deck sits above an always-visible equal-flex tab bar (`Factory Status`, `Architecture`, `Flows & State`, `Checks & Lints`, `Modules & Infra`, plus `Prototypes` when UI prototypes exist):
- **Tab 1 (`Factory Status`):** 4 SVG trend sparklines hydrated from embedded target-repo metrics (`codeFiles`, `modules`, `realBypasses`, `prNotes` or automated check trends) with plain-English hints and `?` tooltips, this repo's Product Strategy (`PSP.md`) alignment card, Latest PR summary card, and responsive PR History table rendered directly from `prNotes`.
- **Tab 2 (`Architecture`, `id="dep-explorer"`):** Sub-pills switching between:
  - **Live Runtime Topology:** Pinned Big-Picture System Topology minimap with clickable deployment layers and service chips above a 100%-width pan/zoom inline `<svg>` stage (`Fit`, `+`, `-`) using real infrastructure-typed SVG shapes (Browser/Client chrome, Container/API/CLI accent box, Queue/Event stadium, DB/Storage cylinder, External API dashed box), PR change highlights with hover/tap diff tooltips, and automatic vertical layout at `<= 640px`.
  - **System Layers & Key End-to-End Sequences:** Interactive layer inspector and 2–6 step-through sequence diagrams illustrating **this application's** core user, API, data, and background-job flows (e.g., Auth/Session, Checkout, Webhook Ingest, Batch Pipeline).
- **Tab 3 (`Flows & State`):** Interactive statecharts for **this application's** core state machines (compiled via `formal-verification` `scripts/statechart` or extracted from real code transitions) plus any real DB migration, API contract, or rollout lifecycles used by this repo (omit views that do not apply).
- **Tab 4 (`Checks & Lints`):** This repo's CI workflows, test suites, linters, `verify-<app>` feature maps, real linter bypass audit, and interactive *Suggested Next Checks to Automate* triage queue persisted to `localStorage`. Every suggested check row MUST open an accessible detail modal (`role="dialog"`, `Esc`/backdrop/`×` close, responsive bottom-sheet on `<= 640px`) showing problem statement, implementation plan, touched files, verification proof command, and 1-click Copy Agent Prompt.
- **Tab 5 (`Modules & Infra`):** Interactive module & dependency graph hydrated from `data.modules` and `data.internalEdges`, repo / `infra/cde/` file tree, and active specs/tasks (include repo-local `.agents/skills/` only if present).
- **Tab 6 (`Prototypes`):** Toggleable live `<iframe srcdoc>` preview of this repo's latest single-HTML prototype plus Download HTML buttons for recent prototypes (omit tab cleanly if the repo has no UI prototypes).

### For Per-PR Interactive Review Surfaces (`.audit/pr-<slug>-review.html`)
- **Blast-Radius Safety Fact** (from `investigate` `BLAST-RADIUS` — executed proof, never vague assertions).
- **Architecture Delta** (focused flow diagram + table of *only* the boundaries/contracts touched and any new code suppressions).
- **Proof & Visual Captures** (embedded Playwright screenshots or executed command outputs).
- **Interactive Assumption Triage:** `Accept` / `Shift Left` / `Block` buttons + reviewer notes saved in `localStorage` + **1-click Copy Review Verdict** + **Reset / Clear State**.
