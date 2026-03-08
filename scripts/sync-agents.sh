#!/bin/bash
# Sync CC_Doc/agents/ → .claude/agents/
# Run after any agent profile is created or updated.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

mkdir -p "$REPO_ROOT/.claude/agents"

COUNT=0
for src in "$REPO_ROOT/CC_Doc/agents/"*.md; do
  name=$(basename "$src")
  target="$REPO_ROOT/.claude/agents/$name"
  if ! cmp -s "$src" "$target" 2>/dev/null; then
    cp "$src" "$target"
    echo "  🔄 $name synced"
    ((COUNT++)) || true
  fi
done

echo "✅ Done: $COUNT agent(s) updated in .claude/agents/"
