#!/usr/bin/env node
/**
 * validate-jstack.mjs — Structural validator for the jstack repository.
 *
 * Checks:
 *  1. Every skill under skills/ has valid YAML frontmatter (name matches folder, kebab-case <=64 chars, non-empty description) and SKILL.md <= 180 lines
 *  2. Full manifest parity across plugin.json, .cursor-plugin/plugin.json, .claude-plugin/plugin.json (including SemVer)
 *  3. All internal relative Markdown links and #heading anchors across README.md, PSP.md, AGENTS.md, .agents/, agents/, docs/, and skills/ resolve
 *  4. Structural contracts: playbook/principle indexing, live cross-doc count parity, unified docs/factory-cockpit.html + embedded JSON + PR notes schema, core assets, and verify-jstack harness
 *  5. Zero leftover pstack/poteto/Cursor-only leaks in skills/, agents/, and package.json files
 *  6. Syntax check on bundled Python, JS, MJS, and Bash scripts & zero real linter bypasses
 */

import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKILLS_DIR = join(ROOT, "skills");
const MAX_SKILL_LINES = 180;
const SKILL_NAME_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const SEMVER_RE = /^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$/;
const MD_LINK_RE = /(?<!!)\[[^\]]*\]\(([^)\s]+)\)/g;

const LEAK_PATTERNS = [
  { label: "legacy poteto reference", re: /\bpoteto-(?:mode|agent|help)\b/i },
  { label: "legacy setup-pstack", re: /\bsetup-pstack\b/i },
  { label: "Cursor-only pstack-models.mdc", re: /pstack-models\.mdc/ },
  { label: "Cursor-scoped package name", re: /@cursor-skill\// },
  { label: "external cursor-team-kit dependency", re: /\bcursor-team-kit\b/ },
  { label: "hardcoded Cursor model slug", re: /\b(?:claude-opus-5-5|claude-fable-5-2|gemini-4-neon)\b/ },
  { label: "Cursor Automations webhook API", re: /api2\.cursor\.sh/ },
  { label: "Cursor SendToUser card", re: /\bSendToUser\b/ },
  { label: "Cursor-specific generalPurpose subagent", re: /subagent_type:\s*["']?generalPurpose["']?/ },
  { label: "Cursor-specific AskQuestion tool", re: /\bAskQuestion\b/ },
];

const errors = [];
const warnings = [];

function walk(dir, skip = new Set([".git", "node_modules", "__pycache__"])) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const name of readdirSync(dir)) {
    if (skip.has(name) || name === ".DS_Store") continue;
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) out.push(...walk(p, skip));
    else out.push(p);
  }
  return out;
}

function stripCodeFences(md) {
  const lines = md.split(/\r?\n/);
  const out = [];
  let fenceChar = null;
  let fenceLen = 0;

  for (const line of lines) {
    const match = line.match(/^\s{0,3}(`{3,}|~{3,})(.*)$/);
    if (!fenceChar) {
      if (match) {
        const marker = match[1];
        const info = match[2];
        if (marker[0] !== "`" || !info.includes("`")) {
          fenceChar = marker[0];
          fenceLen = marker.length;
          continue;
        }
      }
      out.push(line);
    } else {
      const closeMatch = line.match(/^\s{0,3}(`{3,}|~{3,})\s*$/);
      if (closeMatch && closeMatch[1][0] === fenceChar && closeMatch[1].length >= fenceLen) {
        fenceChar = null;
        fenceLen = 0;
      }
    }
  }
  return out.join("\n");
}

function slugifyGithubHeading(heading) {
  const codeSpans = [];
  let text = heading
    .trim()
    .replace(/`([^`]+)`/g, (_, inner) => {
      const idx = codeSpans.push(inner) - 1;
      return `CODESPAN${idx}END`;
    })
    .replace(/!\[([^\]]*)\]\([^)]+\)/g, "$1")
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/<[^>]+>/g, "")
    .replace(/CODESPAN(\d+)END/g, (_, idx) => codeSpans[Number(idx)]);

  return text
    .toLowerCase()
    .trim()
    .replace(/[^\p{L}\p{N}\p{M} _-]/gu, "")
    .replace(/ /g, "-");
}

const headingAnchorCache = new Map();
function getMarkdownAnchors(filePath) {
  if (headingAnchorCache.has(filePath)) return headingAnchorCache.get(filePath);
  const cleaned = stripCodeFences(readFileSync(filePath, "utf8"));
  const anchors = new Set();
  const counts = new Map();

  for (const line of cleaned.split("\n")) {
    const headingMatch = line.match(/^#{1,6}\s+(.+?)\s*#*$/);
    if (headingMatch) {
      const base = slugifyGithubHeading(headingMatch[1]);
      if (base) {
        const seen = counts.get(base) || 0;
        counts.set(base, seen + 1);
        anchors.add(seen === 0 ? base : `${base}-${seen}`);
      }
    }
    for (const [, htmlId] of line.matchAll(/<a\s+[^>]*(?:id|name)=["']([^"']+)["'][^>]*>/gi)) {
      anchors.add(htmlId.toLowerCase());
    }
  }

  headingAnchorCache.set(filePath, anchors);
  return anchors;
}

// 1. Validate skills frontmatter and <= 180-line progressive-disclosure budget
const skillDirs = readdirSync(SKILLS_DIR)
  .filter((name) => statSync(join(SKILLS_DIR, name)).isDirectory())
  .sort();

if (skillDirs.length === 0) {
  errors.push("No skills found in skills/");
}

for (const skill of skillDirs) {
  const skillMd = join(SKILLS_DIR, skill, "SKILL.md");
  if (!existsSync(skillMd)) {
    errors.push(`skills/${skill}/ is missing SKILL.md`);
    continue;
  }
  if (!SKILL_NAME_RE.test(skill) || skill.length > 64) {
    errors.push(`skills/${skill} is not valid kebab-case <= 64 chars`);
  }
  const text = readFileSync(skillMd, "utf8");
  const lineCount = text.split(/\r?\n/).length - (text.endsWith("\n") ? 1 : 0);
  if (lineCount > MAX_SKILL_LINES) {
    errors.push(`skills/${skill}/SKILL.md is ${lineCount} lines (exceeds ${MAX_SKILL_LINES}-line progressive-disclosure budget; move deep detail into references/*.md)`);
  }
  const fmMatch = text.match(/^---\n([\s\S]*?)\n---/);
  if (!fmMatch) {
    errors.push(`skills/${skill}/SKILL.md is missing YAML frontmatter`);
    continue;
  }
  const fm = fmMatch[1];
  const nameMatch = fm.match(/^name:\s*(.+)$/m);
  const nameVal = nameMatch ? nameMatch[1].trim().replace(/^["']|["']$/g, "") : "";
  if (nameVal !== skill) {
    errors.push(`skills/${skill}/SKILL.md frontmatter name=${JSON.stringify(nameVal)} != folder ${JSON.stringify(skill)}`);
  }
  if (!/^description:\s*\S+/m.test(fm)) {
    errors.push(`skills/${skill}/SKILL.md frontmatter is missing a description`);
  }
}

// 2. Validate full plugin manifest parity across all 3 manifests
const manifestPaths = [
  "plugin.json",
  ".cursor-plugin/plugin.json",
  ".claude-plugin/plugin.json",
];
const manifests = [];
for (const rel of manifestPaths) {
  const full = join(ROOT, rel);
  if (!existsSync(full)) {
    errors.push(`Missing manifest: ${rel}`);
    continue;
  }
  try {
    const data = JSON.parse(readFileSync(full, "utf8"));
    manifests.push({ rel, data });
    if (data.name !== "jstack") errors.push(`${rel}: name must be "jstack", got ${JSON.stringify(data.name)}`);
    if (!SEMVER_RE.test(String(data.version || ""))) errors.push(`${rel}: invalid SemVer version ${JSON.stringify(data.version)}`);
    if (data.skills !== "./skills/") errors.push(`${rel}: skills must be "./skills/", got ${JSON.stringify(data.skills)}`);
    if (data.agents !== "./agents/") errors.push(`${rel}: agents must be "./agents/", got ${JSON.stringify(data.agents)}`);
  } catch (err) {
    errors.push(`${rel}: invalid JSON (${err.message})`);
  }
}
if (manifests.length > 1) {
  const sharedFields = [
    ["version", (m) => m.version],
    ["description", (m) => m.description],
    ["author.name", (m) => m.author?.name],
    ["homepage", (m) => m.homepage],
    ["repository", (m) => m.repository],
    ["license", (m) => m.license],
  ];
  for (const [label, getter] of sharedFields) {
    const vals = new Set(manifests.map((m) => getter(m.data)));
    if (vals.size > 1) {
      errors.push(`Manifest ${label} disagrees: ${manifests.map((m) => `${m.rel}=${JSON.stringify(getter(m.data))}`).join(", ")}`);
    }
  }
}

// 3. Validate relative Markdown links and #heading anchors
const mdFiles = [
  join(ROOT, "README.md"),
  ...(existsSync(join(ROOT, "PSP.md")) ? [join(ROOT, "PSP.md")] : []),
  ...(existsSync(join(ROOT, "AGENTS.md")) ? [join(ROOT, "AGENTS.md")] : []),
  ...(existsSync(join(ROOT, "CHANGELOG.md")) ? [join(ROOT, "CHANGELOG.md")] : []),
  ...walk(join(ROOT, ".agents")).filter((p) => p.endsWith(".md")),
  ...walk(join(ROOT, "agents")).filter((p) => p.endsWith(".md")),
  ...walk(join(ROOT, "docs")).filter((p) => p.endsWith(".md")),
  ...walk(join(ROOT, "evals")).filter((p) => p.endsWith(".md") && !p.includes("/fixtures/")),
  ...walk(SKILLS_DIR).filter((p) => p.endsWith(".md") && !p.includes("/scripts/test/")),
];

let anchorsValidated = 0;
for (const file of mdFiles) {
  const cleaned = stripCodeFences(readFileSync(file, "utf8"));
  for (const [, rawHref] of cleaned.matchAll(MD_LINK_RE)) {
    if (/^[a-z][a-z0-9+.-]*:/i.test(rawHref)) continue;
    const hashIdx = rawHref.indexOf("#");
    const pathPart = (hashIdx === -1 ? rawHref : rawHref.slice(0, hashIdx)).replace(/\?.*$/, "");
    const rawAnchor = hashIdx === -1 ? "" : rawHref.slice(hashIdx + 1);

    if (!pathPart && !rawAnchor) continue;
    const target = pathPart ? resolve(dirname(file), pathPart) : file;
    if (pathPart && !existsSync(target)) {
      errors.push(`Broken link in ${relative(ROOT, file)}: ${rawHref}`);
      continue;
    }

    if (rawAnchor && existsSync(target) && statSync(target).isFile() && target.endsWith(".md")) {
      anchorsValidated += 1;
      let decodedAnchor = rawAnchor;
      try {
        decodedAnchor = decodeURIComponent(rawAnchor);
      } catch {
        // Keep rawAnchor if percent-encoding is malformed
      }
      const anchors = getMarkdownAnchors(target);
      if (!anchors.has(decodedAnchor.toLowerCase())) {
        errors.push(`Broken anchor in ${relative(ROOT, file)}: ${rawHref} (no heading matching #${decodedAnchor} in ${relative(ROOT, target)})`);
      }
    }
  }
}

// 4. Structural contracts: index parity, live count integrity, unified cockpit + PR notes, core assets, verify-jstack
const modePath = join(SKILLS_DIR, "jstack-mode", "SKILL.md");
const playbookFiles = readdirSync(join(SKILLS_DIR, "jstack-mode", "playbooks")).filter((f) => f.endsWith(".md")).sort();
const principleFiles = readdirSync(join(SKILLS_DIR, "jstack-mode", "principles")).filter((f) => f.endsWith(".md")).sort();
let principleCount = 0;
for (const pf of principleFiles) {
  const txt = readFileSync(join(SKILLS_DIR, "jstack-mode", "principles", pf), "utf8");
  principleCount += (txt.match(/^\d+\.\s+\*\*[^*]+\*\*/gm) || []).length;
}

if (existsSync(modePath)) {
  const modeText = readFileSync(modePath, "utf8");
  for (const pb of playbookFiles) {
    if (!modeText.includes(`playbooks/${pb}`)) {
      errors.push(`Playbook skills/jstack-mode/playbooks/${pb} is not indexed in skills/jstack-mode/SKILL.md`);
    }
  }
  for (const pr of principleFiles) {
    if (!modeText.includes(`principles/${pr}`)) {
      errors.push(`Principle file skills/jstack-mode/principles/${pr} is not indexed in skills/jstack-mode/SKILL.md`);
    }
  }
} else {
  errors.push("Missing skills/jstack-mode/SKILL.md");
}

// Verify live cross-doc count integrity for playbooks and principles (prevent stale counts like "23 playbooks")
const countCheckedDocs = [
  "README.md",
  "AGENTS.md",
  "docs/system-context.md",
  "docs/system-architecture.md",
  "skills/jstack-mode/SKILL.md",
];
for (const relDoc of countCheckedDocs) {
  const full = join(ROOT, relDoc);
  if (!existsSync(full)) continue;
  const txt = stripCodeFences(readFileSync(full, "utf8"));
  for (const [, numStr] of txt.matchAll(/\b(\d+)\s+playbooks\b/gi)) {
    const n = Number(numStr);
    if (n !== playbookFiles.length && n >= 10) {
      errors.push(`Stale playbook count in ${relDoc}: found "${numStr} playbooks", repo has ${playbookFiles.length}`);
    }
  }
  for (const [, numStr] of txt.matchAll(/\b(\d+)\s+principles\b/gi)) {
    const n = Number(numStr);
    if (n !== principleCount && n >= 15) {
      errors.push(`Stale principle count in ${relDoc}: found "${numStr} principles", repo has ${principleCount}`);
    }
  }
}

// Single unified Factory Cockpit + merged Visual Explainer contract
const legacyExplainerPath = join(ROOT, "docs", "jstack-visual-explainer.html");
if (existsSync(legacyExplainerPath)) {
  errors.push("docs/jstack-visual-explainer.html must be merged into docs/factory-cockpit.html (single HTML surface)");
}

const cockpitPath = join(ROOT, "docs", "factory-cockpit.html");
if (!existsSync(cockpitPath)) {
  errors.push("Missing unified docs/factory-cockpit.html");
} else {
  const cockpitHtml = readFileSync(cockpitPath, "utf8");
  if (!cockpitHtml.includes("localStorage") || !/Reset\s*\/\s*Clear/i.test(cockpitHtml)) {
    errors.push("docs/factory-cockpit.html must include localStorage persistence and a Reset / Clear control");
  }
  if (!cockpitHtml.includes("<svg") || !cockpitHtml.includes("dep-explorer")) {
    errors.push("docs/factory-cockpit.html must include inline SVG diagrams and #dep-explorer");
  }
  if (!cockpitHtml.includes('role="dialog"') || !cockpitHtml.includes("Copy Agent Prompt")) {
    errors.push('docs/factory-cockpit.html must include an accessible detail modal (role="dialog") with Copy Agent Prompt');
  }
  if (cockpitHtml.includes("\u2014")) {
    errors.push("docs/factory-cockpit.html must not contain em-dash characters (U+2014); use plain punctuation");
  }
  const dataMatch = cockpitHtml.match(/<script\s+id="jstack-cockpit-data"\s+type="application\/json">([\s\S]*?)<\/script>/);
  if (!dataMatch) {
    errors.push('docs/factory-cockpit.html must embed live trunk data in <script id="jstack-cockpit-data" type="application/json">');
  } else {
    try {
      const payload = JSON.parse(dataMatch[1]);
      if (payload.counts?.skills !== skillDirs.length) {
        errors.push(`docs/factory-cockpit.html embedded skills count=${payload.counts?.skills} != ${skillDirs.length}`);
      }
      if (payload.counts?.playbooks !== playbookFiles.length) {
        errors.push(`docs/factory-cockpit.html embedded playbooks count=${payload.counts?.playbooks} != ${playbookFiles.length}`);
      }
      if (payload.counts?.principles !== principleCount) {
        errors.push(`docs/factory-cockpit.html embedded principles count=${payload.counts?.principles} != ${principleCount}`);
      }
      if (!Array.isArray(payload.prNotes) || payload.prNotes.length === 0) {
        errors.push("docs/factory-cockpit.html embedded payload must contain non-empty prNotes from docs/cockpit/pr-notes/");
      }
    } catch (err) {
      errors.push(`Invalid JSON in docs/factory-cockpit.html #jstack-cockpit-data: ${err.message}`);
    }
  }
  const { Script } = await import("node:vm");
  for (const [fullTag, attrs, code] of cockpitHtml.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) {
    if (/type\s*=\s*["']application\/json["']/i.test(attrs)) continue;
    if (code.trim()) {
      try {
        new Script(code, { filename: "docs/factory-cockpit.html" });
      } catch (err) {
        errors.push(`Inline JS syntax error in docs/factory-cockpit.html: ${err.message} (${fullTag.slice(0, 40)})`);
      }
    }
  }
}

// Validate conflict-free append-only PR notes under docs/cockpit/pr-notes/
const prNotesDir = join(ROOT, "docs", "cockpit", "pr-notes");
if (!existsSync(prNotesDir)) {
  errors.push("Missing docs/cockpit/pr-notes/ directory for conflict-free PR notes");
} else {
  const noteFiles = readdirSync(prNotesDir).filter((f) => f.endsWith(".json")).sort();
  if (noteFiles.length === 0) {
    errors.push("docs/cockpit/pr-notes/ must contain at least one PR note JSON file");
  }
  for (const nf of noteFiles) {
    try {
      const data = JSON.parse(readFileSync(join(prNotesDir, nf), "utf8"));
      for (const reqKey of ["pr", "title", "date", "strategy", "changed", "checks", "skills"]) {
        if (!data[reqKey]) errors.push(`docs/cockpit/pr-notes/${nf} missing required field "${reqKey}"`);
      }
    } catch (err) {
      errors.push(`Invalid JSON in docs/cockpit/pr-notes/${nf}: ${err.message}`);
    }
  }
}

// Required core toolkit assets
for (const relAsset of [
  "skills/system-atlas/scripts/gather_facts.py",
  "skills/system-atlas/scripts/build_cockpit.py",
  "skills/system-atlas/references/html-design-system.md",
  "scripts/audit-pipeline-locks.mjs",
  "scripts/init-repo.mjs",
]) {
  if (!existsSync(join(ROOT, relAsset))) {
    errors.push(`Missing required asset: ${relAsset}`);
  }
}

// Dogfooded verify-jstack harness contract
const verifyDir = join(ROOT, ".agents", "skills", "verify-jstack");
const verifySkill = join(verifyDir, "SKILL.md");
const verifyFeaturesDir = join(verifyDir, "features");
const verifyFeaturesReadme = join(verifyFeaturesDir, "README.md");
const verifyDoctor = join(verifyDir, "scripts", "doctor.sh");
if (!existsSync(verifySkill) || !existsSync(verifyFeaturesReadme) || !existsSync(verifyDoctor)) {
  errors.push("Missing dogfooded .agents/skills/verify-jstack/ harness (requires SKILL.md, scripts/doctor.sh, and features/README.md)");
} else {
  const verifySkillText = readFileSync(verifySkill, "utf8");
  if (!/^name:\s*verify-jstack$/m.test(verifySkillText)) {
    errors.push(".agents/skills/verify-jstack/SKILL.md must declare frontmatter name: verify-jstack");
  }
  const featuresIndexText = readFileSync(verifyFeaturesReadme, "utf8");
  const featureFiles = readdirSync(verifyFeaturesDir)
    .filter((f) => f.endsWith(".md") && f !== "README.md")
    .sort();
  if (featureFiles.length < 3) {
    errors.push(`.agents/skills/verify-jstack/features/ must contain at least 3 feature maps (found ${featureFiles.length})`);
  }
  for (const ff of featureFiles) {
    if (!featuresIndexText.includes(ff)) {
      errors.push(`Feature map .agents/skills/verify-jstack/features/${ff} is not indexed in features/README.md`);
    }
    const ffText = readFileSync(join(verifyFeaturesDir, ff), "utf8");
    for (const reqHeading of [/^## Sub-features$/m, /^## How to get to it \(user POV\)$/m, /^## Driving it with /m, /^## Gotchas$/m]) {
      if (!reqHeading.test(ffText)) {
        errors.push(`Feature map .agents/skills/verify-jstack/features/${ff} is missing required heading matching ${reqHeading}`);
      }
    }
  }
}

// 5. Check for legacy pstack / Cursor-only leaks in skills/, agents/, and package.json files
const leakTargets = [
  ...walk(join(ROOT, "agents")).filter((p) => p.endsWith(".md")),
  ...walk(SKILLS_DIR).filter((p) => (p.endsWith(".md") || p.endsWith("package.json")) && !p.includes("/scripts/test/")),
];
for (const file of leakTargets) {
  const text = readFileSync(file, "utf8");
  for (const { label, re } of LEAK_PATTERNS) {
    if (re.test(text)) {
      errors.push(`Leak (${label}) in ${relative(ROOT, file)}`);
    }
  }
}

// 6. Syntax-check bundled Python, JS, MJS, and Bash scripts & ban real linter bypasses
const allFiles = [
  ...walk(SKILLS_DIR),
  ...walk(join(ROOT, "scripts")),
  ...walk(join(ROOT, ".agents")),
  ...walk(join(ROOT, "evals")).filter((p) => !p.includes("/fixtures/")),
];
const pyScripts = allFiles.filter((p) => p.endsWith(".py"));
const jsScripts = allFiles.filter(
  (p) => (p.endsWith(".js") || p.endsWith(".mjs")) && !p.includes("/extension-boilerplate/") && !p.includes("/scripts/test/")
);
const shScripts = allFiles.filter((p) => p.endsWith(".sh"));

const BYPASS_RE = /(eslint-disable|@ts-ignore|@ts-nocheck|#\s*type:\s*ignore|#\s*noqa\b|#\[allow\(|\/\/\s*nolint\b)/i;
const codeTargets = allFiles.filter(
  (p) =>
    /\.(?:py|js|mjs|ts|tsx|sh)$/.test(p) &&
    !p.includes("/scripts/test/") &&
    !p.endsWith("/gather_facts.py") &&
    !p.endsWith("/validate-jstack.mjs")
);
for (const file of codeTargets) {
  const lines = readFileSync(file, "utf8").split("\n");
  for (let i = 0; i < lines.length; i += 1) {
    const match = lines[i].match(BYPASS_RE);
    if (match) {
      errors.push(`Linter bypass (${match[1]}) in ${relative(ROOT, file)}:${i + 1}; fix root cause instead of silencing`);
    }
  }
}

for (const py of pyScripts) {
  try {
    execFileSync(
      "python3",
      ["-B", "-c", "import ast, pathlib, sys; ast.parse(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'), filename=sys.argv[1])", py],
      { stdio: "pipe" }
    );
  } catch (err) {
    errors.push(`Python syntax error in ${relative(ROOT, py)}: ${err.stderr?.toString().trim() || err.message}`);
  }
}

for (const js of jsScripts) {
  try {
    execFileSync("node", ["--check", js], { stdio: "pipe" });
  } catch (err) {
    const msg = err.stderr?.toString() || err.message;
    if (!msg.includes("Cannot use import statement") && !msg.includes("Unexpected token 'export'")) {
      errors.push(`JS syntax error in ${relative(ROOT, js)}: ${msg.trim()}`);
    }
  }
}

for (const sh of shScripts) {
  try {
    execFileSync("bash", ["-n", sh], { stdio: "pipe" });
  } catch (err) {
    errors.push(`Bash syntax error in ${relative(ROOT, sh)}: ${err.stderr?.toString().trim() || err.message}`);
  }
}

if (warnings.length > 0) {
  for (const w of warnings) console.warn(`WARN: ${w}`);
}

if (errors.length > 0) {
  for (const e of errors) console.error(`FAIL: ${e}`);
  console.error(`\nValidation failed with ${errors.length} error(s).`);
  process.exit(1);
}

console.log(
  `PASS: ${skillDirs.length} skills (<=${MAX_SKILL_LINES}L), ${playbookFiles.length} playbooks, ${principleCount} principles, ` +
    `${manifests.length} manifests, ${mdFiles.length} markdown files (${anchorsValidated} anchors), ` +
    `${pyScripts.length} Python / ${jsScripts.length} JS / ${shScripts.length} Bash scripts validated cleanly.`
);
