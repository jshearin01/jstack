#!/usr/bin/env bash
set -euo pipefail
test -f PSP.md && test -f AGENTS.md && test -f docs/system-context.md && test -f src/billing.js
echo "DOCTOR PASS: demo-full ready."
