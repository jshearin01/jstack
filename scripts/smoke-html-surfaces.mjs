#!/usr/bin/env node
/**
 * Headless Chromium runtime smoke test for docs/factory-cockpit.html over file://.
 * Verifies all 6 Variant B tabs, sub-pills, Suggested Next Check plan modal,
 * localStorage reload persistence, Reset / Clear State, mobile 390px overflow,
 * and zero console/page errors.
 *
 * Uses local Playwright Python bindings + system Chrome/Chromium when installed;
 * pass --require-browser to fail instead of skipping when no browser is present.
 */

import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { resolve, join } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const requireBrowser = process.argv.includes("--require-browser");

const chromeCandidates = [
  process.env.CHROME_PATH || "",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
].filter(Boolean);

const chromePath = chromeCandidates.find((p) => existsSync(p));
const pyCheck = spawnSync("python3", ["-B", "-c", "import playwright.sync_api"], { encoding: "utf8" });

if (!chromePath || pyCheck.status !== 0) {
  const msg = "SKIP: headless browser smoke check requires Chrome/Chromium and python3 playwright.";
  if (requireBrowser) {
    console.error(`FAIL: ${msg}`);
    process.exit(1);
  }
  console.log(msg);
  process.exit(0);
}

const pyScript = `
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

url = Path(sys.argv[1]).resolve().as_uri()
chrome = sys.argv[2]
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=chrome, headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

    page.goto(url)
    page.wait_for_selector(".v3-tab-btn")
    assert page.locator(".v3-tab-btn").count() == 6, "Expected 6 Variant B tabs"

    page.click('[data-b-tab="arch"]')
    assert page.locator("#arch-svg").count() == 1
    page.click('[data-b-sub="arch:sequences"]')
    assert page.locator("#seq-svg").count() == 1

    page.click('[data-b-tab="loop"]')
    assert page.locator("#factory-svg").count() == 1
    page.click('[data-b-sub="loop:dag"]')
    assert page.locator("#gantt-svg").count() == 1
    page.click('[data-b-sub="loop:lifecycles"]')
    assert page.locator(".svg-canvas").count() == 1

    page.click('[data-b-tab="checks"]')
    page.locator('[data-open-check]').first.click()
    assert page.locator("#spec-modal-backdrop").is_visible()
    page.keyboard.press("Escape")
    assert page.locator("#spec-modal-backdrop").is_hidden()

    page.click('[data-b-tab="skills"]')
    assert page.locator("#constellation-svg").count() == 1
    assert "<=180L" in page.locator("#constellation-inspector").inner_text()
    page.click('[data-b-sub="skills:infra"]')
    assert page.locator(".tree-box").count() == 1

    page.click('[data-b-tab="prototypes"]')
    assert page.locator("#latest-proto-iframe").count() == 1
    page.reload()
    assert page.locator('[data-b-tab="prototypes"]').get_attribute("aria-selected") == "true"
    page.locator('[data-reset-btn="1"]').first.click()
    assert page.locator('[data-b-tab="status"]').get_attribute("aria-selected") == "true"

    page.set_viewport_size({"width": 390, "height": 844})
    for tab in ["status", "arch", "loop", "checks", "skills", "prototypes"]:
        page.click(f'[data-b-tab="{tab}"]')
        overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        assert overflow <= 1, f"Mobile horizontal overflow on {tab}: {overflow}px"

    browser.close()

assert not errors, f"Browser runtime errors: {errors}"
print("SMOKE PASS: docs/factory-cockpit.html verified over file:// (6 tabs, modal, persistence, Reset, 390px mobile, 0 errors).")
`;

const res = spawnSync("python3", ["-B", "-c", pyScript, join(ROOT, "docs", "factory-cockpit.html"), chromePath], {
  encoding: "utf8",
  timeout: 60000,
});
if (res.stdout) process.stdout.write(res.stdout);
if (res.stderr) process.stderr.write(res.stderr);
process.exit(res.status ?? 1);
