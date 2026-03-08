# Task: Initialize Python package, pyproject.toml, and CI pipeline

**ID**: pkg-setup
**Issue**: #1
**Agent**: 🚀 Ops Dev
**Priority**: 🔴 Critical
**Effort**: S
**Status**: 🔄 in-progress
**Started**: 2026-03-08

---

## Problem Description

The project has no Python package structure. All other issues depend on an installable package and passing CI.

## 🧠 Solution Approach (思路)

### What Needs to Happen
1. Create `pyproject.toml` with `ai-team` package, all required deps, ruff config, and dev deps
2. Create `src/ai_team/__init__.py` (version stub)
3. Create `src/ai_team/cli.py` — Click app with stubbed `init`, `load`, `agent`, `memory` command groups (critical for #4/#5 parallel safety)
4. Create `.github/workflows/ci.yml` — runs `ruff check` + `pytest tests/unit/` (no OPENAI_API_KEY needed)
5. Verify `.gitignore` has `ai/.vectordb/`, `__pycache__/`, `dist/`, `.venv/`
6. Create `tests/` directory structure

### Key Design Decisions
- Use `src/` layout (PEP 517 compliant)
- Entry point: `ai-team = "ai_team.cli:cli"`
- cli.py stubs `@cli.group('agent')` and `@cli.group('memory')` as empty groups — so #4/#5 can append subcommands without conflicts
- CI: Python 3.11, uv for install, no network calls in tests

### Files to Create
- `pyproject.toml`
- `src/ai_team/__init__.py`
- `src/ai_team/cli.py`
- `.github/workflows/ci.yml`
- `tests/__init__.py`
- `tests/unit/__init__.py`

---

## Implementation Progress

### 🔲 Design ✅
- [x] Approach documented

### 🔲 Coding
- [ ] pyproject.toml
- [ ] src/ai_team/__init__.py
- [ ] src/ai_team/cli.py (with stubs)
- [ ] .github/workflows/ci.yml
- [ ] tests/ structure

### 🔲 Local Commit
- [ ] Stage + commit

---

## Outcome
*Pending...*
