# Architect Review — 2026-03-08

**Reviewer**: 🏗️ Architect Agent
**Sprint**: 1 — Foundation
**Status**: Complete

---

## Per-Issue Analysis

---

### Issue #1: [OPS] Initialize Python package, pyproject.toml, and CI pipeline

**Feasibility**: ✅ Clear

**Affected files**:
- `pyproject.toml` — package metadata, deps, ruff config
- `.github/workflows/ci.yml` — CI pipeline
- `.gitignore` — exclusions
- `src/ai_team/__init__.py` — package stub
- `src/ai_team/cli.py` — CLI entry point stub (Click app)

**Conflict risk**: ✅ None — first issue, no dependencies

**Code change scope**: Small

**Sub-issue recommendations**:
- [ ] Stub out Click command groups in `cli.py` (`agent`, `memory`, `load`) so #4, #5, #6 can add subcommands cleanly without merge conflicts
- [ ] Set `python-frontmatter` version constraint (needs 1.x, not 0.x API)
- [ ] CI must pass with no `OPENAI_API_KEY` — verify `pytest tests/unit/` is scoped, not `tests/`

**Recommended assignee**: 🚀 Ops Dev
**Can parallelize**: No (all others depend on it)

---

### Issue #2: [BE] Define Pydantic schemas

**Feasibility**: ✅ Clear

**Affected files**:
- `src/ai_team/schema.py` — all 4 Pydantic models
- `tests/unit/test_schema.py` — validation tests

**Conflict risk**: ✅ None after #1. But: `schema.py` is imported by ALL other modules — must be stable before #3–#6 begin. Treat as a frozen interface once #3 starts.

**Code change scope**: Small

**Sub-issue recommendations**:
- [ ] Define `SchemaValidationError`, `ContextLoadError`, `PermissionDeniedError` in `schema.py` or a dedicated `exceptions.py` — must be importable by all other modules
- [ ] `MemoryEntry.tags` should default to `[]` not required, for CLI convenience
- [ ] `AgentEntry.created_at` and `MemoryEntry.created_at` — use `datetime.date` vs `datetime.datetime` consistently

**Recommended assignee**: ⚙️ Backend Dev
**Can parallelize**: No (needed by #3+)

---

### Issue #3: [BE] Bootstrap `ai/` directory (`ai-team init`)

**Feasibility**: ✅ Clear

**Affected files**:
- `src/ai_team/loader.py` — `find_repo_root()` helper (critical shared utility)
- `src/ai_team/cli.py` — `init` command + stub `agent`/`memory`/`load` command groups
- `tests/unit/test_init.py` — idempotency tests

**Conflict risk**: ⚠️ `cli.py` will be modified again by #4, #5, #6. **Mitigation**: In #3, create Click groups as stubs (`@cli.group('agent')`, `@cli.group('memory')`) so #4 and #5 can add subcommands by appending — no edits to existing code.

**Code change scope**: Small

**Sub-issue recommendations**:
- [ ] `find_repo_root()` must handle `.git` as both a directory AND a file (git worktrees/submodules) — check both cases
- [ ] `ai-team init` idempotency: use `exist_ok=True` on dirs, check file existence before writing

**Recommended assignee**: ⚙️ Backend Dev
**Can parallelize**: No (gating for #4, #5, #7)

---

### Issue #4: [BE] Implement agent registry CRUD

**Feasibility**: ✅ Clear

**Affected files**:
- `src/ai_team/registry.py` — `add_agent()`, `get_agent()`, `list_agents()`, `update_agent()`
- `src/ai_team/cli.py` — add subcommands to existing `agent` group
- `tests/unit/test_registry.py` — CRUD + duplicate-add tests

**Conflict risk**: ⚠️ `cli.py` also touched by #5 (memory commands) and #6 (load command). **Mitigation**: Each issue appends to its own command group — no edits to other groups' code. Risk is LOW if #3 stubs groups correctly.

**Code change scope**: Medium

**Sub-issue recommendations**:
- [ ] Atomic write: use `Path.with_suffix('.tmp')` then `os.rename()` — not open/write directly
- [ ] Slug = agent name (lowercased, alphanumeric + hyphen only) — validate on input
- [ ] `update_agent()` should be partial update (only specified fields), not full overwrite

**Recommended assignee**: ⚙️ Backend Dev
**Can parallelize**: ✅ with #5 and #7

---

### Issue #5: [BE] Implement long-term memory system (append-only)

**Feasibility**: ✅ Clear

**Affected files**:
- `src/ai_team/memory.py` — `add()`, `list()`, `archive()`, `get()`, `delete()` (raises NotImplementedError)
- `src/ai_team/cli.py` — add subcommands to existing `memory` group
- `tests/unit/test_memory.py` — including `test_memory_no_delete`

**Conflict risk**: ⚠️ Same `cli.py` as #4 and #6. Low risk if #3 groups are stubs.

**Code change scope**: Medium

**Sub-issue recommendations**:
- [ ] Filename slug format: `YYYY-MM-DD-{type}-{agent}-{hash6}.md` — include hash to prevent collisions on same-day/same-type entries
- [ ] `memory.list()` must filter `archived: false` at read time, not post-hoc — important for large dirs
- [ ] `archive()` must use atomic write (read → modify frontmatter → write .tmp → rename)
- [ ] `delete()`: raise `NotImplementedError("Memory is append-only. Use archive() instead.")` — explicit message

**Recommended assignee**: ⚙️ Backend Dev
**Can parallelize**: ✅ with #4 and #7

---

### Issue #6: [BE] Implement context auto-loader (`ai-team load`)

**Feasibility**: ✅ Clear — depends on #4 and #5 being complete

**Affected files**:
- `src/ai_team/loader.py` — `load_context()` function (extends file from #3)
- `src/ai_team/cli.py` — `load` command
- `tests/unit/test_loader.py` — including `test_loader_works_without_vectordb`

**Conflict risk**: ⚠️ `loader.py` already has `find_repo_root()` from #3 — must add `load_context()` without breaking existing function. Low risk (additive).

**Code change scope**: Medium

**Performance risk**: ⚠️ Known risk — globbing `ai/memory/long-term/*.md` with 50 entries needs to complete in < 2s total. Use `sorted(path.glob(...))` — avoid recursive glob. Pre-filter `archived: true` in frontmatter before full parse.

**Sub-issue recommendations**:
- [ ] `ai/.vectordb/` absence must be graceful no-op (`try: import chromadb; except ImportError: pass` or existence check)
- [ ] `--json` flag: output `ProjectContext.model_dump_json()`, default: human summary
- [ ] Load order: docs first, then agents, then memory (allows early-exit on doc failures)

**Recommended assignee**: ⚙️ Backend Dev
**Can parallelize**: No (needs #4+#5 complete)

---

### Issue #7: [OPS] Git sync scripts + .gitignore

**Feasibility**: ✅ Clear

**Affected files**:
- `scripts/sync-agents.sh` — copy CC_Doc/agents → .claude/agents
- `scripts/init-ai-dir.sh` — wrapper for `ai-team init`
- `.gitignore` — verify `ai/.vectordb/` exclusion
- `README.md` — document both scripts

**Conflict risk**: ✅ None — fully independent of all BE issues

**Code change scope**: Small

**Sub-issue recommendations**:
- [ ] `sync-agents.sh`: verify `.claude/agents/` exists before copying; create if missing
- [ ] Both scripts: `set -euo pipefail` (not just `set -e`) for robust error handling
- [ ] README: document `ai-team` CLI installation alongside scripts

**Recommended assignee**: 🚀 Ops Dev
**Can parallelize**: ✅ with #4 and #5

---

### Issue #8: [QA] Write Sprint 1 tests

**Feasibility**: ✅ Clear — depends on #4, #5, #6 all complete

**Affected files**:
- `tests/fixtures/sample_ai/` — minimal `ai/` directory fixture
- `tests/unit/test_schema.py` — may already exist from #2; coordinate
- `tests/unit/test_init.py` — may already exist from #3; coordinate
- `tests/unit/test_registry.py`, `test_memory.py`, `test_loader.py`
- `tests/benchmarks/test_load_perf.py` — < 2s load benchmark

**Conflict risk**: ⚠️ Tests written in #2 and #3 may overlap with #8's scope. Recommendation: #2 and #3 write minimal happy-path tests; #8 focuses on edge cases, business rules, and benchmarks.

**Code change scope**: Medium

**Sub-issue recommendations**:
- [ ] Benchmark test: use `pytest-benchmark` or `time.perf_counter()` — avoid absolute 2s threshold in CI (use relative or skip on slow machines via `@pytest.mark.slow`)
- [ ] `tests/conftest.py`: shared `tmp_path`-based `sample_ai_dir` fixture
- [ ] All tests must use `tmp_path`, not real `ai/` directory

**Recommended assignee**: 🧪 QA Engineer
**Can parallelize**: No (needs #6 complete)

---

## Conflict Matrix

| | #1 | #2 | #3 | #4 | #5 | #6 | #7 | #8 |
|---|---|---|---|---|---|---|---|---|
| **#1** | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **#2** | ✅ | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **#3** | ✅ | ✅ | — | ⚠️ cli.py | ⚠️ cli.py | ⚠️ loader.py | ✅ | ✅ |
| **#4** | ✅ | ✅ | ⚠️ | — | ⚠️ cli.py | ✅ | ✅ | ✅ |
| **#5** | ✅ | ✅ | ⚠️ | ⚠️ | — | ✅ | ✅ | ✅ |
| **#6** | ✅ | ✅ | ⚠️ | ✅ | ✅ | — | ✅ | ✅ |
| **#7** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — | ✅ |
| **#8** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |

**Conflict notes**:
- `cli.py` touched by #3, #4, #5, #6 — mitigated by #3 creating stub command groups (append-only pattern)
- `loader.py` touched by #3 and #6 — mitigated by #6 adding new function, not modifying existing

**Recommended execution order**: `#1 → #2 → #3 → (#4 ‖ #5 ‖ #7) → #6 → #8`

---

## Key Architectural Decisions for This Sprint

1. **`exceptions.py` or `schema.py`**: Define all custom exceptions in #2 so every module can import them cleanly.
2. **Click group stubs in #3**: Create `@cli.group('agent')` and `@cli.group('memory')` as empty groups in #3 — #4 and #5 register subcommands via `group.command()` without touching each other's code.
3. **Atomic writes everywhere**: `.tmp` + `os.rename()` pattern enforced in #4 and #5.
4. **Benchmark pragmatism**: Use `time.perf_counter()` with a 2s threshold but mark as `@pytest.mark.slow` to allow CI skip on slow machines.
