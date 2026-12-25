#!/usr/bin/env bash
# Render a project's MASTER.md from its system.yaml using the folded engine.
# The "ai_dir" is skills/config/ (stacks/, core.md, templates/ live there).
# Usage: scripts/render.sh <system.yaml> [out-path]
# Not dead code: nothing in this repo calls it, but System Controller does
# (lib/sync.sh, lib/commands.sh, lib/doctor.sh, setup/post-env-settings.sh).
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
yaml="${1:?usage: render.sh <system.yaml> [out-path]}"
out="${2:-$REPO/config/MASTER.md}"
python3 "$REPO/render/render.py" "$yaml" --ai-dir "$REPO/config" --out "$out"
