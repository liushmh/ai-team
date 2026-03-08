#!/bin/bash
# Initialize the ai/ directory scaffold in the current repository.
# Wraps `ai-team init` — idempotent, safe to run multiple times.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$REPO_ROOT"

if ! command -v ai-team &>/dev/null; then
  echo "Error: ai-team CLI not found. Install with: pip install -e '.[dev]'" >&2
  exit 1
fi

echo "Initializing ai/ directory in $REPO_ROOT ..."
ai-team init
echo "Done."
