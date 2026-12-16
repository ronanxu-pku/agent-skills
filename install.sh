#!/usr/bin/env bash
set -euo pipefail

# One-command installer for any workspace after `git clone`.
# Usage:
#   /path/to/agent-skills/install.sh [TARGET_WORKSPACE] [extra skillctl flags...]
# Example:
#   ~/agent-skills/install.sh .
#   ~/agent-skills/install.sh /path/to/new-workspace

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_WS="${1:-$(pwd)}"
if [ "$#" -gt 0 ]; then
  shift
fi

exec python3 "$SCRIPT_DIR/scripts/skillctl.py" apply "$TARGET_WS" --source "$SCRIPT_DIR" "$@"
