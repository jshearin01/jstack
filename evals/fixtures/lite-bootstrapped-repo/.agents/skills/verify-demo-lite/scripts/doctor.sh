#!/usr/bin/env bash
set -euo pipefail
test -f PSP.md && test -f AGENTS.md && test -f src/invoice.js
echo "DOCTOR PASS: demo-lite ready."
