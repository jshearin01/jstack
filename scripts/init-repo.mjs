#!/usr/bin/env node
/**
 * init-repo.mjs — Deterministic zero-dependency jstack Gate 0 repo scaffolder.
 *
 * Scaffolds the mechanical boilerplate of Gate 0 in <1s so coding agents spend
 * zero tokens on boilerplate and focus on judgment (PSP + real feature recipes).
 *
 * Modes:
 *   --mode lite (default): PSP.md, AGENTS.md, .agents/skills/verify-<slug>/ (SKILL.md, doctor.sh, features/README.md + smoke-check.md)
 *   --mode full          : Everything in lite + docs/system-context.md, docs/code-map.md, docs/cockpit/pr-notes/000-bootstrap.json,
 *                          starter docs/factory-cockpit.html, and .github/workflows/refresh-cockpit.yml
 *
 * Usage:
 *   node scripts/init-repo.mjs [--repo <dir>] [--mode lite|full] [--name <slug>] [--dry-run] [--force]
 *   node scripts/init-repo.mjs --self-test
 */

import { execFileSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const JSTACK_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const GATHER_FACTS = join(JSTACK_ROOT, "skills", "system-atlas", "scripts", "gather_facts.py");
const CONTEXT_TEMPLATE = join(JSTACK_ROOT, "skills", "system-atlas", "templates", "system-context-template.md");

const USAGE = `init-repo.mjs — Deterministic jstack Gate 0 repo scaffolder

Usage:
  node scripts/init-repo.mjs [--repo <dir>] [--mode lite|full] [--name <slug>] [--dry-run] [--force]
  node scripts/init-repo.mjs --self-test

Options:
  --repo <dir>     Target repository directory (default: current working directory)
  --mode <tier>    Bootstrap tier: lite (default) or full
  --name <slug>    App slug for verify-<slug> (default: derived from repo folder name)
  --dry-run        Print planned writes without modifying disk
  --force          Overwrite existing files (default: idempotent skip)
  --self-test      Verify lite, full, dry-run, and idempotency in an isolated temp directory
  --help, -h       Show this help message`;

function slugify(raw) {
  return String(raw || "app")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 40) || "app";
}

function buildPspTemplate(slug) {
  return `# Product Strategy Philosophy (${slug})

> **North Star:** TODO: State in one concrete sentence who this product serves and what outcome it delivers.

## Target Users & Anti-Personas

- **Target Users:** TODO: Primary builders or customers and their core Job-to-be-Done.
- **Anti-Personas:** TODO: Who this product deliberately does NOT optimize for.

## Anti-Goals (What ${slug} Refuses to Become)

1. TODO: Name 3-5 tempting directions this repo explicitly rejects (must pass the Opposite Test).

## Even-Over Trade-Offs

- TODO: **[X]** *even over* **[Y]** (choose between two good things).

## Executable Taste & Quality Bars

- **Cold-Start Verification:** \`bash .agents/skills/verify-${slug}/scripts/doctor.sh\` exits \`0\`.
- **Smell Tests:** TODO: Name concrete merge blockers.
`;
}

function buildAgentsTemplate(slug, mode) {
  const fullBlock = mode === "full"
    ? `- \`docs/system-context.md\` — Runtime stage, scale, topology, and invariants.
- \`docs/code-map.md\` — Auto-generated module and symbol map (regenerate via \`gather_facts.py --mode codemap\`).
- \`docs/factory-cockpit.html\` — Unified zero-server Factory Cockpit (refreshed on trunk from \`docs/cockpit/pr-notes/*.json\`).
`
    : "";
  const prNoteRule = mode === "full"
    ? `- **Conflict-Free PR Notes:** Non-trivial PRs append one small JSON file under \`docs/cockpit/pr-notes/<slug>.json\` instead of hand-editing \`docs/factory-cockpit.html\`; post-merge trunk CI refreshes the cockpit automatically.
`
    : "";

  return `# AGENTS.md — \`${slug}\`

Read [\`PSP.md\`](PSP.md) before shaping features, authoring specs, or writing code. Keep this file concise (~60-80 lines).

## Repository Map

- \`PSP.md\` — Product Strategy Philosophy (North Star, Anti-Goals, Even-Over trade-offs, Taste bars).
- \`.agents/skills/verify-${slug}/\` — Project-local cold-start verification harness (\`SKILL.md\`, \`scripts/doctor.sh\`, \`features/\`).
${fullBlock}
## Verification Commands (Cold-Start)

\`\`\`bash
bash .agents/skills/verify-${slug}/scripts/doctor.sh
\`\`\`

## Default Operating Mode (\`jstack\`)

- **Always use \`jstack\` (\`jstack-mode\`) by default on every task in this repository unless the user explicitly says not to.**
- **Gate 0 (Bootstrap):** Keep \`PSP.md\`, \`AGENTS.md\`, and \`.agents/skills/verify-${slug}/\` present and passing cold-start checks (upgrade to Full Factory mode with \`init-repo.mjs --mode full\` when adding cockpit and context maps).
- **Gate 1 (Pre-Implementation Approval):** Never edit production code until the operator approves a final single-HTML prototype or design/spec document (trivial 1-file bug fixes may proceed after reproducing root cause).
${prNoteRule}- **Gate 2 (Human Merge Gate):** Open PRs and verify CI passes, then pause for explicit human approval before merging.
`;
}

function buildVerifySkill(slug) {
  return `---
name: verify-${slug}
description: >-
  Project-local cold-start verification skill for ${slug}. Runs environment
  doctor checks, drives mapped user-POV features, and stores durable proof
  artifacts outside disposable scratch folders.
---

# Verify \`${slug}\` (\`verify-${slug}\`)

Read [\`features/README.md\`](features/README.md) first, then follow the matching feature file for exact commands and observable proof.

## Launch

\`\`\`bash
export RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)-$$"
export VERIFY_RUN_DIR="/tmp/${slug}-verify-\${RUN_ID}"
export VERIFY_TMP_DIR="/tmp/${slug}-scratch-\${RUN_ID}"
mkdir -p "\${VERIFY_RUN_DIR}" "\${VERIFY_TMP_DIR}"
\`\`\`

## Doctor

\`\`\`bash
bash .agents/skills/verify-${slug}/scripts/doctor.sh
\`\`\`

## Drive

Select the matching user-POV recipe under [\`features/\`](features/README.md).

## Evidence

Save stdout, stderr, exit codes, and screenshots under \`\${VERIFY_RUN_DIR}/<feature-id>/\`.

## Cleanup

\`\`\`bash
rm -rf "\${VERIFY_TMP_DIR}"
test -d "\${VERIFY_RUN_DIR}" && ls -la "\${VERIFY_RUN_DIR}"
\`\`\`

## Helpers

- [\`scripts/doctor.sh\`](scripts/doctor.sh) — Read-only environment and repo readiness check.
`;
}

function buildDoctorScript(slug) {
  return `#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "\${BASH_SOURCE[0]}")/../../../.." && pwd)"
cd "\${REPO_ROOT}"

echo "=== verify-${slug} doctor ==="
echo "INFO repo:\${REPO_ROOT}"

missing=0
for req in PSP.md AGENTS.md ".agents/skills/verify-${slug}/SKILL.md" ".agents/skills/verify-${slug}/features/README.md"; do
  if [ -e "\${req}" ]; then
    echo "OK   file:\${req}"
  else
    echo "FAIL missing:\${req}"
    missing=1
  fi
done

if [ "\${missing}" -ne 0 ]; then
  echo "DOCTOR FAIL: missing required files." >&2
  exit 1
fi

echo "DOCTOR PASS: ${slug} environment is ready to verify."
`;
}

function buildFeaturesReadme(slug) {
  return `# \`${slug}\` User-POV Feature Map

| Feature | File | Primary Surface |
|---|---|---|
| Cold-Start Smoke Check | [\`smoke-check.md\`](smoke-check.md) | CLI / Repo Readiness |
`;
}

function buildSmokeFeature(slug) {
  return `# Feature: Cold-Start Smoke Check

## Sub-features

- Verify required Gate 0 files and runtimes via \`doctor.sh\`.

## How to get to it (user POV)

An engineer or coding agent opens a fresh checkout of \`${slug}\` and checks readiness before making changes.

## Driving it with CLI

\`\`\`bash
bash .agents/skills/verify-${slug}/scripts/doctor.sh
\`\`\`

Expected: Exit code \`0\` and \`DOCTOR PASS\`.

## Gotchas

- Replace or expand this starter map with real build, test, API, or browser verification recipes as soon as the first runnable slice lands.
`;
}

function buildBootstrapPrNote(slug, todayIso) {
  return JSON.stringify(
    {
      pr: "Bootstrap",
      title: `Initialize ${slug} with jstack Full Factory bootstrap`,
      date: todayIso,
      strategy: "Aligned",
      changed: "PSP.md, AGENTS.md, .agents/skills/verify-" + slug + "/, docs/system-context.md, docs/code-map.md, docs/factory-cockpit.html",
      checks: "verify-" + slug + " doctor.sh + conflict-free trunk cockpit sync",
      sandbox: "Local CLI",
      skills: "jstack-mode, verify, system-atlas",
    },
    null,
    2
  ) + "\n";
}

function buildStarterCockpitHtml(slug, todayIso) {
  const payload = {
    repo: slug,
    generatedBy: "init-repo.mjs",
    counts: { skills: 0, playbooks: 0, principles: 0 },
    prNotes: [
      {
        pr: "Bootstrap",
        title: `Initialize ${slug} with jstack Full Factory bootstrap`,
        date: todayIso,
        strategy: "Aligned",
      },
    ],
  };
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${slug} : Factory Cockpit</title>
<style>
*, *::before, *::after { box-sizing: border-box; }
[hidden] { display: none !important; }
:root { --bg: #f6f6f3; --surface: #ffffff; --text: #181816; --muted: #5a5a54; --border: #e0e0d8; --accent: #1d5bbf; }
body { margin: 0; background: var(--bg); color: var(--text); font-family: "Plus Jakarta Sans", "Segoe UI", Roboto, sans-serif; font-size: 14px; line-height: 1.5; }
.wrap { max-width: 960px; margin: 0 auto; padding: 20px 16px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 12px; }
.top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
button { padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border); background: var(--surface); cursor: pointer; }
</style>
</head>
<body>
<div class="wrap">
  <div class="card top">
    <strong>${slug} Factory Cockpit</strong>
    <button type="button" id="btn-reset">Reset / Clear State</button>
  </div>
  <main id="dep-explorer" class="card">
    <svg viewBox="0 0 420 72" width="420" height="72" role="img" aria-label="${slug} starter topology">
      <rect x="8" y="12" width="180" height="48" rx="8" fill="#e8f0fc" stroke="#1d5bbf" stroke-width="1.6"/>
      <text x="98" y="40" text-anchor="middle" font-size="13" font-weight="700" fill="#181816">${slug}</text>
      <rect x="228" y="12" width="180" height="48" rx="8" fill="#e6f4eb" stroke="#1a6b3a" stroke-width="1.6"/>
      <text x="318" y="40" text-anchor="middle" font-size="13" font-weight="700" fill="#181816">verify-${slug}</text>
    </svg>
    <div id="notes-list"></div>
  </main>
</div>
<div role="dialog" hidden aria-label="Check Specification"><button type="button">Copy Agent Prompt</button></div>
<script id="jstack-cockpit-data" type="application/json">${JSON.stringify(payload)}</script>
<script>
const KEY = "jstack-brief:${slug}:v1";
const data = JSON.parse(document.getElementById("jstack-cockpit-data").textContent);
document.getElementById("notes-list").textContent = "Loaded " + data.prNotes.length + " PR note(s).";
try { window.localStorage.setItem(KEY, JSON.stringify({ visited: true })); } catch (_) {}
document.getElementById("btn-reset").addEventListener("click", () => {
  try { window.localStorage.removeItem(KEY); } catch (_) {}
  document.getElementById("notes-list").textContent = "State cleared. Loaded " + data.prNotes.length + " PR note(s).";
});
</script>
</body>
</html>
`;
}

function buildRefreshCockpitWorkflow() {
  return `name: Refresh Factory Cockpit (Trunk)

on:
  push:
    branches: [main]
    paths:
      - 'docs/cockpit/pr-notes/**'
      - 'skills/**'
      - 'src/**'
      - 'scripts/**'
      - 'PSP.md'

permissions:
  contents: write

concurrency:
  group: refresh-cockpit-main
  cancel-in-progress: false

jobs:
  refresh-cockpit:
    if: "!contains(github.event.head_commit.message, '[skip ci]')"
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: "3.12"

      - name: Refresh code map and embedded cockpit payload
        run: |
          echo "Configure your gather_facts.py / build_cockpit.py paths here to auto-sync docs/code-map.md and docs/factory-cockpit.html on main."
`;
}

function writeManagedFile(targetPath, content, { dryRun, force, executable = false }, log) {
  const existed = existsSync(targetPath);
  if (existed && !force) {
    log.push({ action: "skip", path: targetPath });
    return;
  }
  log.push({ action: existed ? "overwrite" : "create", path: targetPath });
  if (dryRun) return;
  mkdirSync(dirname(targetPath), { recursive: true });
  writeFileSync(targetPath, content, "utf8");
  if (executable) chmodSync(targetPath, 0o755);
}

export function initRepo({ repoDir, mode = "lite", name = "", dryRun = false, force = false }) {
  const absRepo = resolve(repoDir || process.cwd());
  const slug = slugify(name || basename(absRepo));
  const todayIso = new Date().toISOString().slice(0, 10);
  const log = [];

  // Lite Gate 0 files (minimum mandatory bootstrap)
  writeManagedFile(join(absRepo, "PSP.md"), buildPspTemplate(slug), { dryRun, force }, log);
  writeManagedFile(join(absRepo, "AGENTS.md"), buildAgentsTemplate(slug, mode), { dryRun, force }, log);
  writeManagedFile(join(absRepo, ".agents", "skills", `verify-${slug}`, "SKILL.md"), buildVerifySkill(slug), { dryRun, force }, log);
  writeManagedFile(
    join(absRepo, ".agents", "skills", `verify-${slug}`, "scripts", "doctor.sh"),
    buildDoctorScript(slug),
    { dryRun, force, executable: true },
    log
  );
  writeManagedFile(join(absRepo, ".agents", "skills", `verify-${slug}`, "features", "README.md"), buildFeaturesReadme(slug), { dryRun, force }, log);
  writeManagedFile(join(absRepo, ".agents", "skills", `verify-${slug}`, "features", "smoke-check.md"), buildSmokeFeature(slug), { dryRun, force }, log);

  if (mode === "full") {
    const ctxContent = existsSync(CONTEXT_TEMPLATE)
      ? readFileSync(CONTEXT_TEMPLATE, "utf8")
      : `# System Context & Runtime Profile (${slug})\n\nDocument current scale, runtime topology, and non-negotiable invariants here.\n`;
    writeManagedFile(join(absRepo, "docs", "system-context.md"), ctxContent, { dryRun, force }, log);
    writeManagedFile(join(absRepo, "docs", "cockpit", "pr-notes", "000-bootstrap.json"), buildBootstrapPrNote(slug, todayIso), { dryRun, force }, log);
    writeManagedFile(join(absRepo, "docs", "factory-cockpit.html"), buildStarterCockpitHtml(slug, todayIso), { dryRun, force }, log);
    writeManagedFile(join(absRepo, ".github", "workflows", "refresh-cockpit.yml"), buildRefreshCockpitWorkflow(), { dryRun, force }, log);

    const codemapPath = join(absRepo, "docs", "code-map.md");
    if (!existsSync(codemapPath) || force) {
      log.push({ action: existsSync(codemapPath) ? "overwrite" : "create", path: codemapPath });
      if (!dryRun && existsSync(GATHER_FACTS)) {
        mkdirSync(dirname(codemapPath), { recursive: true });
        execFileSync("python3", ["-B", GATHER_FACTS, "--repo", absRepo, "--mode", "codemap", "--out", codemapPath], { stdio: "pipe" });
      }
    } else {
      log.push({ action: "skip", path: codemapPath });
    }
  }

  return { repo: absRepo, slug, mode, dryRun, log };
}

function runSelfTest() {
  const base = mkdtempSync(join(tmpdir(), "jstack-init-test-"));
  try {
    // 1. Dry-run creates nothing
    const dryDir = join(base, "dry-app");
    mkdirSync(dryDir, { recursive: true });
    const dryRes = initRepo({ repoDir: dryDir, mode: "lite", dryRun: true });
    if (dryRes.log.length < 6 || existsSync(join(dryDir, "PSP.md"))) {
      throw new Error("dry-run should report planned writes without creating files");
    }

    // 2. Lite mode creates 6 files, doctor.sh passes, and second run is idempotent
    const liteDir = join(base, "lite-app");
    mkdirSync(liteDir, { recursive: true });
    const r1 = initRepo({ repoDir: liteDir, mode: "lite" });
    if (!r1.log.every((x) => x.action === "create")) throw new Error("lite first run should create all files");
    execFileSync("bash", [join(liteDir, ".agents/skills/verify-lite-app/scripts/doctor.sh")], { stdio: "pipe" });
    const r2 = initRepo({ repoDir: liteDir, mode: "lite" });
    if (!r2.log.every((x) => x.action === "skip")) throw new Error("lite second run must be idempotent (all skip)");

    // 3. Full mode creates context, code-map, pr-notes, starter cockpit, and trunk workflow
    const fullDir = join(base, "full-app");
    mkdirSync(fullDir, { recursive: true });
    initRepo({ repoDir: fullDir, mode: "full" });
    for (const rel of [
      "PSP.md",
      "AGENTS.md",
      ".agents/skills/verify-full-app/scripts/doctor.sh",
      "docs/system-context.md",
      "docs/code-map.md",
      "docs/cockpit/pr-notes/000-bootstrap.json",
      "docs/factory-cockpit.html",
      ".github/workflows/refresh-cockpit.yml",
    ]) {
      if (!existsSync(join(fullDir, rel))) throw new Error(`full mode missing ${rel}`);
    }
    execFileSync("bash", [join(fullDir, ".agents/skills/verify-full-app/scripts/doctor.sh")], { stdio: "pipe" });
    console.log("SELF-TEST PASS: dry-run, lite (idempotent + doctor PASS), and full (with code-map & pr-notes) verified.");
  } finally {
    rmSync(base, { recursive: true, force: true });
  }
}

function parseCli(argv) {
  const opts = { repoDir: process.cwd(), mode: "lite", name: "", dryRun: false, force: false, selfTest: false };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === "--help" || a === "-h") { console.log(USAGE); process.exit(0); }
    else if (a === "--self-test") opts.selfTest = true;
    else if (a === "--dry-run") opts.dryRun = true;
    else if (a === "--force") opts.force = true;
    else if (a === "--repo") opts.repoDir = argv[++i] || "";
    else if (a === "--name") opts.name = argv[++i] || "";
    else if (a === "--mode") {
      const m = (argv[++i] || "").toLowerCase();
      if (m !== "lite" && m !== "full") {
        console.error(`Invalid --mode "${m}" (expected lite or full)`);
        process.exit(1);
      }
      opts.mode = m;
    } else {
      console.error(`Unknown argument: ${a}`);
      process.exit(1);
    }
  }
  return opts;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const opts = parseCli(process.argv.slice(2));
  if (opts.selfTest) {
    runSelfTest();
  } else {
    const res = initRepo(opts);
    for (const item of res.log) {
      console.log(`${item.action.toUpperCase().padEnd(9)} ${item.path}`);
    }
    console.log(`\nDONE (${res.mode}${res.dryRun ? ", dry-run" : ""}): ${res.slug} at ${res.repo}`);
  }
}
