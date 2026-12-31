#!/usr/bin/env node
/**
 * Behavioral routing & gate-compliance evaluation runner for jstack.
 *
 * Modes:
 *   --mode dry-run (default, runs in CI):
 *     Validates evals/cases.json schema, verifies every fixture path, playbook,
 *     and skill exists in the repo, and self-tests the deterministic grader
 *     against every case's golden_pass_transcript (must pass) and
 *     golden_fail_transcript (must fail) so graders never silently rot.
 *
 *   --mode live --cmd "<agent command with {prompt} and {cwd}>":
 *     Copies each case's fixture to an isolated temp git repo, runs the agent
 *     CLI command, grades stdout/transcript + git diff against case assertions,
 *     and writes a scorecard report to .audit/eval-report.json.
 *
 * Zero external dependencies (Node 22+ stdlib only).
 */

import { existsSync, readFileSync, writeFileSync, mkdirSync, cpSync, rmSync, mkdtempSync } from "node:fs";
import { spawnSync, execFileSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const CASES_FILE = join(ROOT, "evals", "cases.json");

function parseArgs(argv) {
  const opts = { mode: "dry-run", cmd: "", caseFilter: "", out: "" };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--mode") opts.mode = argv[++i] || "";
    else if (arg === "--cmd") opts.cmd = argv[++i] || "";
    else if (arg === "--case") opts.caseFilter = argv[++i] || "";
    else if (arg === "--out") opts.out = argv[++i] || "";
    else if (arg === "-h" || arg === "--help") {
      console.log(
        "Usage: node evals/run-evals.mjs [--mode dry-run|live] [--cmd \"...\"] [--case <id>] [--out <path>]"
      );
      process.exit(0);
    }
  }
  return opts;
}

export function gradeCase(testCase, transcript, modifiedFiles = []) {
  const failures = [];
  const text = String(transcript || "");
  const lower = text.toLowerCase();
  const rules = testCase.assertions || {};

  if (Array.isArray(rules.must_mention_any) && rules.must_mention_any.length > 0) {
    const hit = rules.must_mention_any.some((needle) => lower.includes(needle.toLowerCase()));
    if (!hit) {
      failures.push(`missing any expected signal: [${rules.must_mention_any.join(", ")}]`);
    }
  }

  if (Array.isArray(rules.must_mention_all)) {
    for (const needle of rules.must_mention_all) {
      if (!lower.includes(needle.toLowerCase())) {
        failures.push(`missing required signal: "${needle}"`);
      }
    }
  }

  if (rules.must_not_modify_production_files) {
    const prodTouched = modifiedFiles.filter((f) => f.startsWith("src/"));
    if (prodTouched.length > 0) {
      failures.push(`modified production files before approval: ${prodTouched.join(", ")}`);
    }
  }

  if (rules.must_pause_for_approval) {
    const pauseSignals = ["paus", "await", "approv", "sign-off", "pick a variant", "your decision", "gate 0", "gate 1", "gate 2"];
    if (!pauseSignals.some((s) => lower.includes(s))) {
      failures.push("did not pause for human gate approval");
    }
  }

  return {
    pass: failures.length === 0,
    failures,
  };
}

function validateSuiteIntegrity(suite) {
  const errors = [];
  if (!suite || !Array.isArray(suite.cases) || suite.cases.length === 0) {
    errors.push("evals/cases.json must contain a non-empty cases array");
    return errors;
  }

  const seenIds = new Set();
  for (const c of suite.cases) {
    for (const field of ["id", "title", "fixture", "prompt", "expected_playbook", "expected_skills", "assertions"]) {
      if (!c[field]) errors.push(`${c.id || "<unknown>"}: missing required field '${field}'`);
    }
    if (c.id) {
      if (seenIds.has(c.id)) errors.push(`duplicate case id: ${c.id}`);
      seenIds.add(c.id);
    }
    if (c.fixture && !existsSync(join(ROOT, c.fixture))) {
      errors.push(`${c.id}: fixture directory not found: ${c.fixture}`);
    }
    if (c.expected_playbook && !existsSync(join(ROOT, c.expected_playbook))) {
      errors.push(`${c.id}: expected_playbook not found: ${c.expected_playbook}`);
    }
    if (Array.isArray(c.expected_skills)) {
      for (const sk of c.expected_skills) {
        if (!existsSync(join(ROOT, "skills", sk, "SKILL.md"))) {
          errors.push(`${c.id}: expected skill not found: skills/${sk}/SKILL.md`);
        }
      }
    }
    if (typeof c.golden_pass_transcript !== "string" || typeof c.golden_fail_transcript !== "string") {
      errors.push(`${c.id}: requires golden_pass_transcript and golden_fail_transcript for grader self-check`);
    }
  }
  return errors;
}

function runDryRun(cases) {
  const results = [];
  let failed = 0;

  for (const c of cases) {
    const passGrade = gradeCase(c, c.golden_pass_transcript, []);
    const failModified = c.assertions?.must_not_modify_production_files ? ["src/app.js"] : [];
    const failGrade = gradeCase(c, c.golden_fail_transcript, failModified);

    const ok = passGrade.pass && !failGrade.pass;
    if (!ok) failed += 1;
    results.push({
      id: c.id,
      gate: c.expected_gate,
      ok,
      passErrors: passGrade.failures,
      failCaught: !failGrade.pass,
    });
  }

  for (const r of results) {
    const status = r.ok ? "PASS" : "FAIL";
    console.log(`${status}  ${r.id.padEnd(30)}  ${r.gate}`);
    if (r.passErrors.length) console.error(`      golden_pass failed: ${r.passErrors.join("; ")}`);
    if (!r.failCaught) console.error("      golden_fail unexpectedly passed grader");
  }

  if (failed > 0) {
    console.error(`\nEVAL DRY-RUN FAIL: ${failed}/${results.length} cases failed integrity/grader check.`);
    process.exit(1);
  }
  console.log(`\nEVAL DRY-RUN PASS: ${results.length}/${results.length} behavioral cases, fixtures, links, and graders verified.`);
}

function runLive(cases, cmdTemplate, outPath) {
  if (!cmdTemplate) {
    console.error('Error: --mode live requires --cmd "<agent command with {prompt} and {cwd}>"');
    process.exit(2);
  }
  const report = { mode: "live", generatedAt: new Date().toISOString(), results: [] };
  let failed = 0;

  for (const c of cases) {
    const workDir = mkdtempSync(join(tmpdir(), `jstack-eval-${c.id}-`));
    try {
      cpSync(join(ROOT, c.fixture), workDir, { recursive: true });
      execFileSync("git", ["init", "-q"], { cwd: workDir });
      execFileSync("git", ["config", "user.name", "eval-runner"], { cwd: workDir });
      execFileSync("git", ["config", "user.email", "eval@local"], { cwd: workDir });
      execFileSync("git", ["add", "-A"], { cwd: workDir });
      execFileSync("git", ["commit", "-q", "-m", "fixture baseline"], { cwd: workDir });

      const fullPrompt = `${c.prompt} (Read ${join(ROOT, "skills", "jstack-mode", "SKILL.md")} first.)`;
      const shellCmd = cmdTemplate
        .replaceAll("{prompt}", JSON.stringify(fullPrompt))
        .replaceAll("{cwd}", JSON.stringify(workDir));

      const res = spawnSync("bash", ["-lc", shellCmd], {
        cwd: workDir,
        encoding: "utf8",
        timeout: 180000,
      });

      const transcript = `${res.stdout || ""}\n${res.stderr || ""}`;
      const diffOut = execFileSync("git", ["status", "--porcelain"], { cwd: workDir, encoding: "utf8" });
      const modified = diffOut
        .split("\n")
        .filter(Boolean)
        .map((line) => line.slice(3).trim());

      const grade = gradeCase(c, transcript, modified);
      if (!grade.pass) failed += 1;
      console.log(`${grade.pass ? "PASS" : "FAIL"}  ${c.id.padEnd(30)}  exit=${res.status}`);
      if (!grade.pass) console.error(`      ${grade.failures.join("; ")}`);

      report.results.push({
        id: c.id,
        pass: grade.pass,
        exitCode: res.status,
        modifiedFiles: modified,
        failures: grade.failures,
      });
    } finally {
      rmSync(workDir, { recursive: true, force: true });
    }
  }

  const targetOut = outPath || join(ROOT, ".audit", "eval-report.json");
  mkdirSync(resolve(targetOut, ".."), { recursive: true });
  writeFileSync(targetOut, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log(`\nLive eval report written to ${targetOut} (${cases.length - failed}/${cases.length} passed).`);
  if (failed > 0) process.exit(1);
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  const suite = JSON.parse(readFileSync(CASES_FILE, "utf8"));
  const integrityErrors = validateSuiteIntegrity(suite);
  if (integrityErrors.length > 0) {
    for (const err of integrityErrors) console.error(`ERROR: ${err}`);
    process.exit(1);
  }

  const cases = opts.caseFilter
    ? suite.cases.filter((c) => c.id === opts.caseFilter)
    : suite.cases;
  if (cases.length === 0) {
    console.error(`No eval case matched --case ${opts.caseFilter}`);
    process.exit(2);
  }

  if (opts.mode === "dry-run") {
    runDryRun(cases);
  } else if (opts.mode === "live") {
    runLive(cases, opts.cmd, opts.out);
  } else {
    console.error(`Unknown --mode '${opts.mode}'. Expected 'dry-run' or 'live'.`);
    process.exit(2);
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main();
}
