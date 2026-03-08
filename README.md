# AI Team Shared Context System

A Git-based, file-first platform that lets multiple AI agents share project knowledge, memory, and skills.

## Installation

```bash
pip install -e ".[dev]"
# or with uv:
uv sync --dev
```

## Quick Start

```bash
# Initialize ai/ directory in your repo
ai-team init

# Load full project context (JSON output)
ai-team load --json

# Register an agent
ai-team agent add --name architect --role "System design" --skills "design-system,review-pr" --memory-scope "read_all,write_architecture"

# Add a memory entry
ai-team memory add --type decision --agent architect --tags "auth,jwt" --content "Use RS256 for JWT signing"

# List memory entries
ai-team memory list
```

## Scripts

```bash
# Sync agent profiles from CC_Doc/agents/ to .claude/agents/
./scripts/sync-agents.sh

# Initialize ai/ directory (wrapper for ai-team init)
./scripts/init-ai-dir.sh
```

## Development

```bash
uv sync --dev          # install all dependencies
pytest tests/unit/     # run unit tests
ruff check src/        # lint
```
