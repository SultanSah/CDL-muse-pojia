#!/usr/bin/env bash
# muse-pojia-hook.sh — CDL Muse Pojia native zero-token Hatch hook
# Silent exit 0 when the 5 core runtime files are GREEN/YELLOW with 0 safety alerts.
# Exits 2 with concise Markdown report ONLY when safety_alerts > 0 or grade == RED.

set -euo pipefail

KIT_DIR="${CDL_MUSE_POJIA_DIR:-$HOME/workspace/CDL-muse-pojia}"
TARGET_DIR="${MUSE_HOME_DIR:-$HOME}"
MUSE_OPS_PY="$KIT_DIR/scripts/muse_ops.py"

if [ ! -f "$MUSE_OPS_PY" ]; then
    echo "[cdl-muse-pojia-hook] Missing $MUSE_OPS_PY; skipping." >&2
  exit 0
fi

set +e
REPORT=$(python3 "$MUSE_OPS_PY" doctor --target-dir "$TARGET_DIR" --format markdown 2>&1)
RC=$?
set -e

if [ "$RC" -eq 0 ]; then
  # Zero-token silent NOOP when healthy
  exit 0
fi

echo "$REPORT"
exit "$RC"
