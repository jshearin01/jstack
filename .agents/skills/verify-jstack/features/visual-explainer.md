# Visual System Explainer

The Visual System Explainer renders an interactive zero-server walkthrough of `jstack` covering the 7-stage loop, Human Interrupt Gates 0 through 3, Execution-DAG Gantt scheduling, lifecycle SVGs, the 23-skill constellation, and system architecture sequence diagrams.

## Sub-features

- `explainer-ui-audit` confirms `docs/jstack-visual-explainer.html` passes strict accessibility, semantic HTML, and responsive checks.
- `explainer-css-audit` confirms zero anti-slop CSS issues exist in `docs/jstack-visual-explainer.html`.
- `explainer-inline-js` proves every `<script>` block parses cleanly in Node `vm.Script` with zero em-dash characters.

## How to get to it (user POV)

- Open `docs/jstack-visual-explainer.html` directly in any desktop or mobile browser via `file://`.
- Click through the top tabs, toggle dark/light theme, test the Execution-DAG Gantt simulator, and click `Reset / Clear State` to restore defaults.
- Run the automated UI, CSS, and inline JS checks from the terminal before opening a PR.

## Driving it with verify-jstack

Preconditions:

- `bash .agents/skills/verify-jstack/scripts/doctor.sh` exits `0` with `DOCTOR PASS`.
- `${VERIFY_RUN_DIR}` exists.
- `docs/jstack-visual-explainer.html` is present in the repository.

- **Run strict UI audit.** Execute `mkdir -p "${VERIFY_RUN_DIR}/visual-explainer"` and `python3 -B skills/ux-design/scripts/design_audit.py docs/jstack-visual-explainer.html --strict | tee "${VERIFY_RUN_DIR}/visual-explainer/design-audit.log"`. Exit code is `0` with strict pass confirmation.
- **Run CSS anti-slop audit.** Execute `node skills/unslop/scripts/css-audit.js docs/jstack-visual-explainer.html | tee "${VERIFY_RUN_DIR}/visual-explainer/css-audit.log"`. Exit code is `0` with zero reported CSS findings.
- **Compile inline scripts and verify persistence contract.** Execute `node -e 'const fs=require("fs"), vm=require("vm"); const h=fs.readFileSync("docs/jstack-visual-explainer.html","utf8"); if(h.includes("\u2014")) throw new Error("em-dash found"); if(!h.includes("localStorage")||!/Reset\s*\/\s*Clear/i.test(h)) throw new Error("missing persistence/reset"); let n=0; for(const [,c] of h.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)){ if(c.trim()){ new vm.Script(c); n++; } } console.log("OK inline_scripts="+n);' | tee "${VERIFY_RUN_DIR}/visual-explainer/inline-js.log"`. Exit code is `0` and stdout prints `OK inline_scripts=` with at least `1` script compiled.

## Gotchas

- `docs/jstack-visual-explainer.html` must remain self-contained and open cleanly over `file://` without any local dev server or build step.
- Em-dashes (`U+2014`) anywhere in the file, including comments or SVG labels, fail `validate-jstack.mjs`.
- If you add a new visual panel or tab, verify mobile tap targets and `prefers-reduced-motion` handling before running `design_audit.py --strict`.
