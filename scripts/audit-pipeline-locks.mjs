#!/usr/bin/env node
/**
 * audit-pipeline-locks.mjs — Reusable CI pipeline & Terraform lock linter.
 *
 * Enforces merge-and-deploy-safety.md §3 mechanically across any target repo:
 *   1. Deploy workflows must declare concurrency with `cancel-in-progress: false`
 *      and must not trigger on untrusted `pull_request` events.
 *   2. External GitHub Actions `uses:` references must be pinned to 40-char commit SHAs.
 *   3. Zero occurrences of Terraform/OpenTofu `-lock=false` or CI `backend "local"`.
 *   4. Zero occurrences of destructive `--set-env-vars`, `--clear-env-vars`, or
 *      bare `git push --force` / `git push -f` (without `--force-with-lease`).
 *
 * Usage:
 *   node scripts/audit-pipeline-locks.mjs --repo .
 *   node scripts/audit-pipeline-locks.mjs --repo /path/to/repo --json
 *   node scripts/audit-pipeline-locks.mjs --self-test
 */

import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const USAGE = `audit-pipeline-locks.mjs — CI Pipeline & Terraform Lock Linter

Usage:
  node scripts/audit-pipeline-locks.mjs [--repo <dir>] [--json]
  node scripts/audit-pipeline-locks.mjs --self-test
  node scripts/audit-pipeline-locks.mjs --help

Exit codes:
  0  All pipeline lock and supply-chain checks passed
  1  One or more violations found (with file:line diagnostics)`;

const PINNED_SHA_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+(?:\/[^\s@#]+)?@[0-9a-f]{40}$/;
const DEPLOY_FILE_RE = /(?:^|[-_.])(?:deploy|release|prod|production)(?:[-_.]|$)/i;
const DEPLOY_CMD_RE = /\b(?:gcloud\s+run\s+deploy|wrangler\s+deploy|kubectl\s+apply|helm\s+(?:upgrade|install)|(?:terraform|tofu)\s+apply|flyctl?\s+deploy)\b/;
const LOCK_BYPASS_RE = /(?:^|\s)-lock=false(?:\s|$|["';|&])/;
const DESTRUCTIVE_ENV_RE = /(?:^|\s)--(?:set|clear)-env-vars(?:\s|=|$)/;
const FORCE_PUSH_RE = /\bgit\s+push\b[^\n]*(?:\s--force\b|\s-f\b)/;

function walk(dir, skip = new Set([".git", "node_modules", ".terraform", "__pycache__"])) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const name of readdirSync(dir)) {
    if (skip.has(name) || name === ".DS_Store") continue;
    const full = join(dir, name);
    const st = statSync(full);
    if (st.isDirectory()) out.push(...walk(full, skip));
    else out.push(full);
  }
  return out;
}

function stripYamlComment(line) {
  let inSingle = false;
  let inDouble = false;
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === "'" && !inDouble) inSingle = !inSingle;
    else if (ch === '"' && !inSingle && line[i - 1] !== "\\") inDouble = !inDouble;
    else if (ch === "#" && !inSingle && !inDouble) {
      if (i === 0 || /\s/.test(line[i - 1])) return line.slice(0, i);
    }
  }
  return line;
}

function auditWorkflow(filePath, repoRoot) {
  const rel = relative(repoRoot, filePath);
  const raw = readFileSync(filePath, "utf8");
  const lines = raw.split(/\r?\n/);
  const findings = [];

  const fileName = basename(filePath);
  let isDeployWorkflow = DEPLOY_FILE_RE.test(fileName);
  let hasConcurrency = false;
  let cancelInProgressFalse = false;
  let cancelInProgressTrueLine = null;
  let inOnBlock = false;
  let onIndent = 0;
  let pullRequestTriggerLine = null;

  for (let i = 0; i < lines.length; i += 1) {
    const lineNum = i + 1;
    const code = stripYamlComment(lines[i]);
    const trimmed = code.trim();
    if (!trimmed) continue;

    // Track `on:` block to detect pull_request triggers on deploy workflows
    const indent = code.match(/^\s*/)[0].length;
    if (/^on\s*:/.test(trimmed) && indent === 0) {
      inOnBlock = true;
      onIndent = indent;
      if (/\bpull_request\b/.test(trimmed)) pullRequestTriggerLine = lineNum;
    } else if (inOnBlock) {
      if (indent <= onIndent && !trimmed.startsWith("-")) {
        inOnBlock = false;
      } else if (/^(?:-\s*)?pull_request(?:_target)?\b/.test(trimmed)) {
        pullRequestTriggerLine = lineNum;
      }
    }

    // Track concurrency settings
    if (/^concurrency\s*:/.test(trimmed)) {
      hasConcurrency = true;
    }
    if (/^cancel-in-progress\s*:\s*false\b/.test(trimmed)) {
      cancelInProgressFalse = true;
    } else if (/^cancel-in-progress\s*:\s*true\b/.test(trimmed)) {
      cancelInProgressTrueLine = lineNum;
    }

    // Detect deploy commands in steps
    if (DEPLOY_CMD_RE.test(code)) {
      isDeployWorkflow = true;
    }

    // Check pinned GitHub Action SHAs
    const usesMatch = trimmed.match(/^(?:-\s*)?uses\s*:\s*["']?([^"'\s]+)["']?/);
    if (usesMatch) {
      const ref = usesMatch[1];
      const isLocal = ref.startsWith("./") || ref.startsWith("../");
      const isDocker = ref.startsWith("docker://");
      if (!isLocal && !isDocker && !PINNED_SHA_RE.test(ref)) {
        findings.push({
          rule: "unpinned-action-sha",
          file: rel,
          line: lineNum,
          message: `Action "${ref}" is not pinned to a 40-char commit SHA (expected owner/repo@<40-hex>).`,
        });
      }
    }

    // Check Terraform/OpenTofu -lock=false
    if (LOCK_BYPASS_RE.test(code)) {
      findings.push({
        rule: "terraform-lock-bypass",
        file: rel,
        line: lineNum,
        message: "Forbidden Terraform/OpenTofu state lock bypass (`-lock=false`) detected.",
      });
    }

    // Check destructive env-var replace flags
    if (DESTRUCTIVE_ENV_RE.test(code)) {
      findings.push({
        rule: "unsafe-deploy-flag",
        file: rel,
        line: lineNum,
        message: "Destructive replace-all env flag (`--set-env-vars` / `--clear-env-vars`) detected; use additive `--update-env-vars`.",
      });
    }

    // Check bare git push --force / -f without --force-with-lease
    if (FORCE_PUSH_RE.test(code) && !/--force-with-lease\b/.test(code)) {
      findings.push({
        rule: "unsafe-deploy-flag",
        file: rel,
        line: lineNum,
        message: "Bare `git push --force` / `-f` detected without `--force-with-lease`.",
      });
    }
  }

  if (isDeployWorkflow) {
    if (!hasConcurrency || !cancelInProgressFalse) {
      findings.push({
        rule: "deploy-concurrency-lock",
        file: rel,
        line: cancelInProgressTrueLine || 1,
        message: "Deploy workflow must declare `concurrency:` with `cancel-in-progress: false` to serialize production mutations.",
      });
    }
    if (pullRequestTriggerLine !== null) {
      findings.push({
        rule: "deploy-pr-trigger",
        file: rel,
        line: pullRequestTriggerLine,
        message: "Deploy workflow must not trigger on `pull_request`; restrict to `main`, release tags, or gated `workflow_dispatch`.",
      });
    }
  }

  return findings;
}

function auditTerraform(filePath, repoRoot) {
  const rel = relative(repoRoot, filePath);
  const lines = readFileSync(filePath, "utf8").split(/\r?\n/);
  const findings = [];

  for (let i = 0; i < lines.length; i += 1) {
    const lineNum = i + 1;
    const raw = lines[i];
    const trimmed = raw.trim();
    if (!trimmed || trimmed.startsWith("#") || trimmed.startsWith("//")) continue;

    if (LOCK_BYPASS_RE.test(raw)) {
      findings.push({
        rule: "terraform-lock-bypass",
        file: rel,
        line: lineNum,
        message: "Forbidden Terraform/OpenTofu `-lock=false` flag found in infrastructure file.",
      });
    }

    if (/\bbackend\s+"local"\s*\{/.test(trimmed)) {
      findings.push({
        rule: "terraform-local-state",
        file: rel,
        line: lineNum,
        message: 'Local Terraform state backend (`backend "local"`) lacks remote locking; use a locking remote backend.',
      });
    }
  }

  return findings;
}

export function auditRepo(repoRoot) {
  const root = resolve(repoRoot);
  const findings = [];

  const workflowDir = join(root, ".github", "workflows");
  const workflows = walk(workflowDir).filter((p) => /\.(?:ya?ml)$/i.test(p)).sort();
  for (const wf of workflows) {
    findings.push(...auditWorkflow(wf, root));
  }

  const infraDir = join(root, "infra");
  const tfFiles = walk(infraDir).filter((p) => p.endsWith(".tf")).sort();
  for (const tf of tfFiles) {
    findings.push(...auditTerraform(tf, root));
  }

  return {
    repo: root,
    workflowsScanned: workflows.length,
    terraformFilesScanned: tfFiles.length,
    findings,
  };
}

function runSelfTest() {
  const tmp = mkdtempSync(join(tmpdir(), "audit-pipeline-locks-"));
  const failures = [];
  const GOOD_SHA = "11d5960a326750d5838078e36cf38b85af677262";

  try {
    // Case 1: Clean repository with pinned SHAs, locked deploy workflow, and remote tf backend
    const cleanDir = join(tmp, "clean");
    mkdirSync(join(cleanDir, ".github", "workflows"), { recursive: true });
    mkdirSync(join(cleanDir, "infra"), { recursive: true });
    writeFileSync(
      join(cleanDir, ".github", "workflows", "deploy-prod.yml"),
      [
        "name: Deploy Prod",
        "on:",
        "  push:",
        "    branches: [main]",
        "concurrency:",
        "  group: deploy-production",
        "  cancel-in-progress: false",
        "jobs:",
        "  deploy:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        `      - uses: actions/checkout@${GOOD_SHA} # v4`,
        "      - run: gcloud run deploy api --update-env-vars FOO=bar",
      ].join("\n"),
      "utf8"
    );
    writeFileSync(
      join(cleanDir, "infra", "backend.tf"),
      'terraform {\n  backend "gcs" {\n    bucket = "prod-tf-state"\n  }\n}\n',
      "utf8"
    );
    const cleanRes = auditRepo(cleanDir);
    if (cleanRes.findings.length !== 0) {
      failures.push(`clean fixture expected 0 findings, got ${JSON.stringify(cleanRes.findings)}`);
    }

    // Case 2: Violations fixture hitting every rule class
    const badDir = join(tmp, "bad");
    mkdirSync(join(badDir, ".github", "workflows"), { recursive: true });
    mkdirSync(join(badDir, "infra"), { recursive: true });
    writeFileSync(
      join(badDir, ".github", "workflows", "deploy-prod.yml"),
      [
        "name: Broken Deploy",
        "on:",
        "  pull_request:",
        "concurrency:",
        "  group: deploy-production",
        "  cancel-in-progress: true",
        "jobs:",
        "  deploy:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        "      - uses: actions/checkout@v4",
        "      - run: terraform apply -auto-approve -lock=false",
        "      - run: gcloud run deploy api --set-env-vars FOO=bar",
        "      - run: git push --force origin main",
      ].join("\n"),
      "utf8"
    );
    writeFileSync(
      join(badDir, "infra", "main.tf"),
      'terraform {\n  backend "local" {}\n}\n',
      "utf8"
    );

    const badRes = auditRepo(badDir);
    const rulesSeen = new Set(badRes.findings.map((f) => f.rule));
    const expectedRules = [
      "deploy-concurrency-lock",
      "deploy-pr-trigger",
      "unpinned-action-sha",
      "terraform-lock-bypass",
      "unsafe-deploy-flag",
      "terraform-local-state",
    ];
    for (const rule of expectedRules) {
      if (!rulesSeen.has(rule)) {
        failures.push(`bad fixture missed expected rule "${rule}" (saw: ${[...rulesSeen].join(", ")})`);
      }
    }
    const missingLine = badRes.findings.filter((f) => !Number.isInteger(f.line) || f.line < 1);
    if (missingLine.length > 0) {
      failures.push(`findings missing valid line numbers: ${JSON.stringify(missingLine)}`);
    }

    if (failures.length > 0) {
      for (const msg of failures) console.error(`SELF-TEST FAIL: ${msg}`);
      return 1;
    }
    console.log(
      `SELF-TEST PASS: clean fixture (0 findings) and violation fixture (${badRes.findings.length} findings across ${expectedRules.length} rules with file:line diagnostics) verified.`
    );
    return 0;
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

function main() {
  const args = process.argv.slice(2);
  if (args.includes("--help") || args.includes("-h")) {
    console.log(USAGE);
    process.exit(0);
  }
  if (args.includes("--self-test")) {
    process.exit(runSelfTest());
  }

  let repoDir = ".";
  const repoIdx = args.indexOf("--repo");
  if (repoIdx !== -1 && args[repoIdx + 1]) {
    repoDir = args[repoIdx + 1];
  }
  const asJson = args.includes("--json");

  const result = auditRepo(repoDir);
  if (asJson) {
    console.log(JSON.stringify(result, null, 2));
  } else if (result.findings.length > 0) {
    for (const f of result.findings) {
      console.error(`FAIL [${f.rule}] ${f.file}:${f.line} — ${f.message}`);
    }
    console.error(
      `\nPipeline lock audit failed with ${result.findings.length} violation(s) across ${result.workflowsScanned} workflow(s) and ${result.terraformFilesScanned} Terraform file(s).`
    );
  } else {
    console.log(
      `PASS: audited ${result.workflowsScanned} workflow(s) and ${result.terraformFilesScanned} Terraform file(s) with 0 lock or supply-chain violations.`
    );
  }

  process.exit(result.findings.length > 0 ? 1 : 0);
}

const isDirectRun = process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isDirectRun) {
  main();
}
