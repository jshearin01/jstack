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
- **30-Second Factory & PR Pulse Header + Collapsible Drawer:** Sticky top pulse bar with 3–4 grounded metrics (CI status, latest PR, cycle count, real suppression count, `2 AM Owned` progress), `Theme`, and `Reset / Clear State`. Tuck **Recent Updates & Why**, **Guardrails & Real Suppressions** (distinguishing intentional negative type tests from real suppressions), and **External/Toolchain Dependencies** inside a clean collapsible drawer so the architecture owns the viewport.
- **Pinned Big-Picture Flow Minimap (Anti-Lumping Rule):** Keep all architectural planes pinned at the top with explicit left-to-right flow connectors (`1 → 2 → 3 → 4 ↩`) and clickable subsystem chips inside each plane (never lump distinct architectures into generic stacked boxes). Adapt cleanly to 2-column / 1-column cards on mobile (`<= 920px` / `<= 520px`) with 36px+ touch targets.
- **Full-Width Interactive Drill-Down Stage (`id="dep-explorer"`, Zero Permanent Right Sidebar):** Render a 100%-width pan/zoom inline `<svg>` stage for the selected Plane (subsystems in center, upstream callers on left, downstream targets on right) or Subsystem (numbered internal script/component pipeline `1 → 2 → 3` flanked by direct callers/targets). Put concise handoff labels inside node subtitles rather than floating text colliding with curved arrows, and switch automatically to a vertical Top → Center → Bottom SVG layout on phones (`<= 640px`).
- **Slim Bottom Detail Strip (Zero Duplication):** Anchored below the diagram showing only non-duplicated metadata: plain-English role, entry file, bundled scripts/files, and the interactive **2 AM Ready** ownership checkbox persisted to `localStorage`.

### For Per-PR Interactive Review Surfaces (`.audit/pr-<slug>-review.html`)
- **Blast-Radius Safety Fact** (from `investigate` `BLAST-RADIUS` — executed proof, never vague assertions).
- **Architecture Delta** (focused flow diagram + table of *only* the boundaries/contracts touched and any new code suppressions).
- **Proof & Visual Captures** (embedded Playwright screenshots or executed command outputs).
- **Interactive Assumption Triage:** `Accept` / `Shift Left` / `Block` buttons + reviewer notes saved in `localStorage` + **1-click Copy Review Verdict** + **Reset / Clear State**.
