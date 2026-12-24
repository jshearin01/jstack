# Playbook: Prototype (Single Self-Contained HTML Mockup)

**A throwaway decision instrument that settles product, UX, or design forks cheaply before writing production code. Inverts Minimal Footprint (Minimum Viable Change) for exploration — build to learn and observe, never to ship directly.**

## Non-Negotiable Output Contract (Always Apply)

**Every UI, product, workflow, or interactive prototype MUST be delivered as a single self-contained `.html` file that the operator can open directly as one file in any browser (`file://`) with zero build step, zero local server, and zero external network/CDN dependencies.**

- Inline all CSS inside `<style>`, all JavaScript inside `<script>`, and all icons/illustrations as inline `<svg>` (no `<link>`/`<script src="https://...">` CDN calls, no external JS bundles, no `fetch()` to local files that fail under `file://` CORS).
- Use realistic domain data and copy (never "Lorem ipsum" or placeholder boxes).
- When comparing 2–3 competing directions (`exhaust-the-design-space`), package **all variants inside the same single `.html` file** behind a clean top/floating **variant switcher bar** (keyboard shortcuts `1`/`2`/`3` + side-by-side or instant toggle, plus optional light/dark or state toggles for empty/loading/error/populated states).
- Save outside production source paths (e.g., `prototypes/<slug>.html` or `/tmp/prototypes/<slug>.html` — never leave throwaway mockups in a shipping PR unless explicitly requested).

*(Only for pure non-UI backend/algorithm/data-structure empirical forks with zero visual/workflow surface may you use a standalone runnable script instead — and even then, prefer generating a single self-contained `.html` interactive comparison viewer when visualizing tradeoffs or benchmarks helps the operator decide.)*

---

## Steps

1. **Frame the exact decision:** State the specific product, UX, or behavioral fork this prototype must settle — and what observation would pick a winner. Check `docs/psp/05-taste-and-interaction.md` (if present) and `../../ux-design/SKILL.md` so variants honor aesthetic direction, WCAG 2.2 AA contrast/focus, and anti-AI-slop rules.
2. **Design 2–3 genuinely distinct variants (`exhaust-the-design-space`):** Do not produce cosmetic color swaps. Vary the actual interaction model, information hierarchy, or workflow structure (e.g., *Variant A: Subtractive/Minimal*, *Variant B: Power-User Keyboard-First*, *Variant C: Guided/AI-Assisted*).
3. **Build the single self-contained `.html` file:**
   - Single file (`<slug>-prototype.html`), zero external dependencies, works offline via `file://`.
   - Built-in switcher bar to flip between variants AND toggle realistic UI states (`populated`, `empty`, `loading`, `error`).
   - Interactive controls actually work in-memory (filtering, modals via native `<dialog>`, form validation, drag/click feedback, inline state transitions) so the operator feels the real loop.
4. **Self-verify the file:** Open/render it in a headless browser (Playwright/CDP if available) or audit with `ux-design/scripts/design_audit.py` + `unslop/scripts/css-audit.js` to confirm zero JS console errors, zero broken external asset requests, crisp layout across desktop/mobile widths, and working variant switching.
5. **Observe & recommend:** Summarize each variant's strengths, trade-offs, and PSP taste alignment in a tight comparison table, state your concrete recommendation, and hand off the chosen direction to `playbooks/spec-and-scenarios.md` or `playbooks/feature.md`.

**Reply:** Exact file path to the single self-contained `.html` mockup (confirming it opens directly in any browser with zero server/CDN), variant comparison table, what you observed, and your recommended direction.
