#!/usr/bin/env bash
set -euo pipefail

# One-line bootstrapper to download and apply this skill group to any workspace.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/<user>/<repo>/main/scripts/bootstrap.sh \
#     | bash -s -- https://github.com/<user>/<repo>.git [TARGET_WORKSPACE] [BRANCH]
#
# Or locally:
#   bash /path/to/agent-skills/scripts/bootstrap.sh https://github.com/<user>/<repo>.git /path/to/workspace main

REPO_URL="${1:-}"
TARGET_WS="${2:-$(pwd)}"
BRANCH="${3:-main}"
CACHE_ROOT="${AGENT_SKILLS_CACHE:-$HOME/.cache/agent-skills}"

if [ -z "$REPO_URL" ]; then
  echo "Usage: bootstrap.sh <git-repo-url-or-local-path> [target-workspace] [branch]" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required." >&2
  exit 1
fi

if [ -d "$REPO_URL" ] && [ -f "$REPO_URL/scripts/skillctl.py" ]; then
  exec python3 "$REPO_URL/scripts/skillctl.py" apply "$TARGET_WS" --source "$REPO_URL" --branch "$BRANCH"
fi

if ! command -v git >/dev/null 2>&1; then
  echo "Error: git is required to clone $REPO_URL." >&2
  exit 1
fi

mkdir -p "$CACHE_ROOT"
BOOTSTRAP_CLONE="$CACHE_ROOT/_bootstrap"

if [ -d "$BOOTSTRAP_CLONE/.git" ]; then
  git -C "$BOOTSTRAP_CLONE" remote set-url origin "$REPO_URL"
  git -C "$BOOTSTRAP_CLONE" fetch origin "$BRANCH"
  git -C "$BOOTSTRAP_CLONE" checkout "$BRANCH"
  git -C "$BOOTSTRAP_CLONE" pull --ff-only origin "$BRANCH"
else
  git clone --branch "$BRANCH" --single-branch "$REPO_URL" "$BOOTSTRAP_CLONE"
fi

exec python3 "$BOOTSTRAP_CLONE/scripts/skillctl.py" apply "$TARGET_WS" --source "$REPO_URL" --branch "$BRANCH" --cache-dir "$CACHE_ROOT"
