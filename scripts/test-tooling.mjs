#!/usr/bin/env node
/**
 * Golden & fixture tests for jstack's core zero-dependency CLI scripts.
 * Covers gather_facts.py (including cycle detection), build_cockpit.py,
 * design_audit.py, text-scanner.js (allowlist & density thresholds),
 * init-repo.mjs, and audit-pipeline-locks.mjs.
 *
 * Usage: node scripts/test-tooling.mjs
 */

import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");

function makeTmp(prefix) {
  return mkdtempSync(join(tmpdir(), prefix));
}

test("gather_facts.py --mode repo & codemap detect import cycles deterministically", () => {
  const tmp = makeTmp("jstack-facts-");
  try {
    mkdirSync(join(tmp, "pkg_a"), { recursive: true });
    mkdirSync(join(tmp, "pkg_b"), { recursive: true });
    writeFileSync(join(tmp, "pkg_a", "alpha.py"), "import pkg_b.beta\ndef run_alpha():\n    return 1\n");
    writeFileSync(join(tmp, "pkg_b", "beta.py"), "import pkg_a.alpha\ndef run_beta():\n    return 2\n");

    const script = join(ROOT, "skills", "system-atlas", "scripts", "gather_facts.py");
    const repoRaw = execFileSync("python3", ["-B", "-W", "error", script, "--repo", tmp, "--mode", "repo"], {
      encoding: "utf8",
    });
    const repoJson = JSON.parse(repoRaw);
    const totalCodeFiles = Object.values(repoJson.code_by_ext || {}).reduce((a, b) => a + b, 0);
    assert.equal(repoJson.total_files, 2);
    assert.equal(totalCodeFiles, 2);
    assert.ok(Array.isArray(repoJson.modules) && repoJson.modules.length >= 2);
    assert.ok(
      Array.isArray(repoJson.circular_dependencies) && repoJson.circular_dependencies.length >= 1,
      "expected A->B->A circular dependency to be detected"
    );

    const map1 = execFileSync("python3", ["-B", "-W", "error", script, "--repo", tmp, "--mode", "codemap"], {
      encoding: "utf8",
    });
    const map2 = execFileSync("python3", ["-B", "-W", "error", script, "--repo", tmp, "--mode", "codemap"], {
      encoding: "utf8",
    });
    assert.equal(map1, map2, "codemap output must be deterministic across repeated runs");
    assert.match(map1, /pkg_a/);
    assert.match(map1, /pkg_b/);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("build_cockpit.py injects repo-generic PR notes & counts and --check catches stale JSON", () => {
  const tmp = makeTmp("jstack-cockpit-");
  try {
    mkdirSync(join(tmp, "docs", "cockpit", "pr-notes"), { recursive: true });
    mkdirSync(join(tmp, "src"), { recursive: true });
    writeFileSync(join(tmp, "src", "index.js"), "export const ok = true;\n");
    writeFileSync(join(tmp, "package.json"), JSON.stringify({ name: "demo-app", version: "1.2.3" }));
    writeFileSync(
      join(tmp, "docs", "cockpit", "pr-notes", "001-first.json"),
      JSON.stringify({ pr: "#1", title: "First PR", date: "2026-12-30", strategy: "Aligned", changed: "a", checks: "ok", skills: "implement" })
    );
    writeFileSync(
      join(tmp, "docs", "cockpit", "pr-notes", "002-second.json"),
      JSON.stringify({ pr: "#2", title: "Second PR", date: "2026-12-31", strategy: "Aligned", changed: "b", checks: "ok", skills: "implement" })
    );
    const cockpitHtml = join(tmp, "docs", "factory-cockpit.html");
    writeFileSync(
      cockpitHtml,
      '<!DOCTYPE html><html><head><title>Demo</title></head><body><script id="jstack-cockpit-data" type="application/json">{}</script></body></html>'
    );

    const script = join(ROOT, "skills", "system-atlas", "scripts", "build_cockpit.py");
    execFileSync("python3", ["-B", "-W", "error", script, "--repo", tmp], { encoding: "utf8" });

    const checkOk = spawnSync("python3", ["-B", "-W", "error", script, "--repo", tmp, "--check"], { encoding: "utf8" });
    assert.equal(checkOk.status, 0, checkOk.stderr);

    const injected = readFileSync(cockpitHtml, "utf8");
    const match = injected.match(/<script id="jstack-cockpit-data" type="application\/json">([\s\S]*?)<\/script>/);
    assert.ok(match, "embedded JSON script tag should exist");
    const payload = JSON.parse(match[1]);
    assert.equal(payload.repoKind, "application");
    assert.equal(payload.version, "1.2.3");
    assert.equal("skills" in payload.counts, false, "target app repo must not emit jstack skills count");
    assert.equal("playbooks" in payload.counts, false, "target app repo must not emit jstack playbooks count");
    assert.equal("principles" in payload.counts, false, "target app repo must not emit jstack principles count");
    assert.ok(payload.counts.totalFiles >= 5, "totalFiles must reflect real files");
    assert.equal(payload.counts.codeFiles, 1, "codeFiles must count src/index.js");
    assert.ok(payload.counts.modules >= 1, "modules must include src");
    assert.equal(payload.counts.prNotes, 2);
    assert.equal(payload.prNotes[0].pr, "#2", "newest PR note should sort first");

    writeFileSync(cockpitHtml, injected.replace('"1.2.3"', '"0.0.0"'));
    const checkStale = spawnSync("python3", ["-B", "-W", "error", script, "--repo", tmp, "--check"], { encoding: "utf8" });
    assert.equal(checkStale.status, 1, "stale cockpit JSON must exit 1");
    assert.match(checkStale.stderr, /stale/i);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("design_audit.py --strict passes clean HTML and rejects broken HTML", () => {
  const tmp = makeTmp("jstack-design-");
  try {
    const clean = join(tmp, "clean.html");
    const broken = join(tmp, "broken.html");
    writeFileSync(
      clean,
      `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clean Surface</title><style>body{font-family:"Plus Jakarta Sans",sans-serif;background:#fafaf7;color:#181816}</style></head><body><main><h1>Clean Surface</h1><p>Accessible minimal fixture.</p></main></body></html>`
    );
    writeFileSync(
      broken,
      `<!DOCTYPE html><html><head><style>.a{text-transform:uppercase}.b{text-transform:uppercase}.c{text-transform:uppercase}.d{text-transform:uppercase}body{background:linear-gradient(135deg,#8b5cf6,#ec4899)}</style></head><body><img src="x.png"><div onclick="x()">Click</div><input type="text"></body></html>`
    );

    const script = join(ROOT, "skills", "ux-design", "scripts", "design_audit.py");
    const okRes = spawnSync("python3", ["-B", script, clean, "--strict"], { encoding: "utf8" });
    assert.equal(okRes.status, 0, okRes.stdout + okRes.stderr);

    const badRes = spawnSync("python3", ["-B", script, broken, "--strict"], { encoding: "utf8" });
    assert.notEqual(badRes.status, 0, "broken HTML must fail design_audit.py --strict");
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("text-scanner.js honors .unslop-allowlist while still flagging slop phrases and thresholds", () => {
  const tmp = makeTmp("jstack-prose-");
  try {
    const domainDoc = join(tmp, "domain.md");
    const slopDoc = join(tmp, "slop.md");
    writeFileSync(
      domainDoc,
      "# Verification\n\nRun the local harness script before every pull request. The harness checks links and scripts.\n"
    );
    writeFileSync(
      slopDoc,
      "# Pitch\n\nIn today's fast-paced world, we seamlessly delve into transformative solutions to harness the power of synergy and unlock robust tapestry outcomes — truly revolutionary.\n"
    );

    const script = join(ROOT, "skills", "unslop", "scripts", "text-scanner.js");
    const allowRes = spawnSync("node", [script, "--allow", "harness", "--max-density", "low", domainDoc], {
      cwd: tmp,
      encoding: "utf8",
    });
    assert.equal(allowRes.status, 0, allowRes.stdout + allowRes.stderr);

    const phraseRes = spawnSync("node", [script, "--allow", "harness", "--max-density", "medium", slopDoc], {
      cwd: tmp,
      encoding: "utf8",
    });
    assert.equal(phraseRes.status, 1, "slop doc with 'harness the power of' must fail even with harness allowlisted");
    assert.match(phraseRes.stdout, /harness the power of/i);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("init-repo.mjs and audit-pipeline-locks.mjs self-tests pass cleanly", () => {
  const initRes = spawnSync("node", [join(ROOT, "scripts", "init-repo.mjs"), "--self-test"], { encoding: "utf8" });
  assert.equal(initRes.status, 0, initRes.stdout + initRes.stderr);
  assert.match(initRes.stdout, /SELF-TEST PASS/);

  const lockRes = spawnSync("node", [join(ROOT, "scripts", "audit-pipeline-locks.mjs"), "--self-test"], { encoding: "utf8" });
  assert.equal(lockRes.status, 0, lockRes.stdout + lockRes.stderr);
  assert.match(lockRes.stdout, /SELF-TEST PASS/);
});

test("init-repo.mjs --mode full on a target app repo emits app-only cockpit with zero jstack meta-diagrams", () => {
  const tmp = makeTmp("jstack-target-app-");
  try {
    mkdirSync(join(tmp, "src", "billing"), { recursive: true });
    mkdirSync(join(tmp, "src", "web"), { recursive: true });
    mkdirSync(join(tmp, ".github", "workflows"), { recursive: true });
    writeFileSync(join(tmp, "package.json"), JSON.stringify({ name: "demo-shop", version: "2.4.0" }));
    writeFileSync(join(tmp, "src", "billing", "checkout.js"), "export function chargeOrder(cents) { return cents; }\n");
    writeFileSync(join(tmp, "src", "web", "cart.js"), "import { chargeOrder } from '../billing/checkout.js';\nexport const run = () => chargeOrder(500);\n");
    writeFileSync(join(tmp, ".github", "workflows", "ci.yml"), "name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n");

    const initRes = spawnSync("node", [join(ROOT, "scripts", "init-repo.mjs"), "--repo", tmp, "--mode", "full", "--name", "demo-shop"], {
      encoding: "utf8",
    });
    assert.equal(initRes.status, 0, initRes.stdout + initRes.stderr);

    const cockpitPath = join(tmp, "docs", "factory-cockpit.html");
    const html = readFileSync(cockpitPath, "utf8");
    const match = html.match(/<script id="jstack-cockpit-data" type="application\/json">([\s\S]*?)<\/script>/);
    assert.ok(match, "starter cockpit must include embedded JSON data");
    const payload = JSON.parse(match[1]);

    assert.equal(payload.repoKind, "application");
    assert.equal(payload.version, "2.4.0");
    assert.ok(payload.counts.codeFiles >= 2, "must count demo-shop source files");
    assert.ok(payload.counts.modules >= 2, "must discover demo-shop modules");
    assert.equal("skills" in payload.counts, false, "must not include jstack skills count");
    assert.equal("playbooks" in payload.counts, false, "must not include jstack playbooks count");
    assert.equal("principles" in payload.counts, false, "must not include jstack principles count");
    assert.doesNotMatch(html, /4-Layer Control Plane|Playbook Sequences|23-Skill|7-Stage Loop/i);

    const checkRes = spawnSync("python3", ["-B", "-W", "error", join(ROOT, "skills", "system-atlas", "scripts", "build_cockpit.py"), "--repo", tmp, "--check"], {
      encoding: "utf8",
    });
    assert.equal(checkRes.status, 0, checkRes.stdout + checkRes.stderr);

    const uiAudit = spawnSync("python3", ["-B", join(ROOT, "skills", "ux-design", "scripts", "design_audit.py"), cockpitPath, "--strict"], {
      encoding: "utf8",
    });
    assert.equal(uiAudit.status, 0, uiAudit.stdout + uiAudit.stderr);

    const cssAudit = spawnSync("node", [join(ROOT, "skills", "unslop", "scripts", "css-audit.js"), cockpitPath], {
      encoding: "utf8",
    });
    assert.equal(cssAudit.status, 0, cssAudit.stdout + cssAudit.stderr);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});
