#!/usr/bin/env bash
set -euo pipefail

# Read-only cold-start readiness check for jshearin01/jstack verification runs.
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$REPO_ROOT"

fail_count=0

check_cmd() {
  local cmd="$1"
  local required="$2"
  if command -v "$cmd" >/dev/null 2>&1; then
    local ver
    case "$cmd" in
      node) ver="$(node --version)" ;;
      python3) ver="$(python3 --version)" ;;
      git) ver="$(git --version)" ;;
      bun) ver="$(bun --version)" ;;
      *) ver="available" ;;
    esac
    echo "OK   runtime:${cmd} (${ver})"
  else
    if [[ "$required" == "required" ]]; then
      echo "FAIL runtime:${cmd} missing" >&2
      fail_count=$((fail_count + 1))
    else
      echo "WARN runtime:${cmd} missing (optional; watch-pr tests require bun)"
    fi
  fi
}

check_file() {
  local path="$1"
  if [[ -f "$path" ]]; then
    echo "OK   file:${path}"
  else
    echo "FAIL file:${path} missing" >&2
    fail_count=$((fail_count + 1))
  fi
}

echo "=== verify-jstack doctor ==="
echo "INFO repo:${REPO_ROOT}"
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  branch="$(git rev-parse --abbrev-ref HEAD)"
  sha="$(git rev-parse --short HEAD)"
  dirty="$(git status --porcelain | wc -l | tr -d ' ')"
  echo "INFO git:branch=${branch} head=${sha} dirty_entries=${dirty}"
fi

check_cmd node required
check_cmd python3 required
check_cmd git required
check_cmd bun optional

check_file "PSP.md"
check_file "AGENTS.md"
check_file "scripts/validate-jstack.mjs"
check_file "scripts/audit-pipeline-locks.mjs"
check_file "scripts/init-repo.mjs"
check_file "skills/system-atlas/scripts/gather_facts.py"
check_file "skills/system-atlas/scripts/build_cockpit.py"
check_file "skills/ux-design/scripts/design_audit.py"
check_file "skills/unslop/scripts/css-audit.js"
check_file "skills/unslop/scripts/text-scanner.js"
check_file ".unslop-allowlist"
check_file "docs/factory-cockpit.html"
check_file ".agents/skills/verify-jstack/features/README.md"

if [[ "$fail_count" -gt 0 ]]; then
  echo "DOCTOR FAIL: ${fail_count} required check(s) missing." >&2
  exit 1
fi

echo "DOCTOR PASS: jstack environment is ready to verify."
