# Sprint 1 — Foundation: Issue List

**Created**: 2026-03-08 | **Owner**: Project Manager
**Sprint Goal**: `ai-team init`, `ai-team load`, `ai-team agent add/list`, `ai-team memory add/list` all work. Full context loads in < 2s.

---

## Issue List

### #1 — [OPS] Initialize Python package, pyproject.toml, and CI pipeline
**Assigned**: ops-dev | **Priority**: 🔴 Critical | **Effort**: S | **Depends on**: none
**Sprint**: 1 | **Labels**: ops, p0-critical, sprint-1, infra

**What**: Set up the `ai-team` Python package structure, pyproject.toml, ruff config, and GitHub Actions CI.

**Why**: All other issues depend on an installable package and passing CI.

**Acceptance Criteria**:
- [ ] `pyproject.toml` defines `ai-team` package with Click, Pydantic v2, PyYAML, python-frontmatter dependencies
- [ ] `uv sync --dev` installs all dev dependencies cleanly
- [ ] `ai-team --help` works after `pip install -e .`
- [ ] GitHub Actions CI runs `ruff check` + `pytest tests/unit/` on every PR
- [ ] `.gitignore` includes `ai/.vectordb/`, `__pycache__/`, `dist/`, `.venv/`
- [ ] `src/ai_team/__init__.py` and `src/ai_team/cli.py` exist (stubs OK)

**Files**: `pyproject.toml`, `.github/workflows/ci.yml`, `.gitignore`, `src/ai_team/__init__.py`, `src/ai_team/cli.py`
**Business Rules**: CI must pass without `OPENAI_API_KEY`

---

### #2 — [BE] Define Pydantic schemas for all core data types
**Assigned**: backend-dev | **Priority**: 🔴 Critical | **Effort**: S | **Depends on**: #1
**Sprint**: 1 | **Labels**: backend, p0-critical, sprint-1, feature

**What**: Implement `schema.py` with Pydantic v2 models for `AgentEntry`, `MemoryEntry`, `SkillDefinition`, and `ProjectContext`.

**Why**: All other backend modules depend on validated schemas — this is the foundation.

**Acceptance Criteria**:
- [ ] `AgentEntry`, `MemoryEntry`, `SkillDefinition`, `ProjectContext` all defined in `src/ai_team/schema.py`
- [ ] `MemoryEntry.type` is a `Literal["decision", "bug", "incident", "lesson", "pattern"]`
- [ ] `MemoryEntry.archived` defaults to `False`
- [ ] Pydantic validation rejects missing required fields with clear error message
- [ ] Unit tests in `tests/unit/test_schema.py` cover valid + invalid inputs for each model

**Files**: `src/ai_team/schema.py`, `tests/unit/test_schema.py`
**Business Rules**: Agent-agnostic schema (no Claude-specific fields)

---

### #3 — [BE] Bootstrap `ai/` directory structure (`ai-team init`)
**Assigned**: backend-dev | **Priority**: 🔴 Critical | **Effort**: S | **Depends on**: #2
**Sprint**: 1 | **Labels**: backend, p0-critical, sprint-1, feature

**What**: Implement `ai-team init` CLI command that creates the canonical `ai/` directory scaffold.

**Why**: Teams need a correct starting structure — wrong structure breaks the context loader.

**Acceptance Criteria**:
- [ ] `ai-team init` creates: `ai/requirements.md`, `ai/architecture.md`, `ai/api-design.md`, `ai/db-schema.md`, `ai/coding-standards.md`, `ai/agents/`, `ai/skills/`, `ai/memory/long-term/`, `ai/memory/short-term/`
- [ ] Each created file has a placeholder header (not empty)
- [ ] Running `ai-team init` twice is idempotent — does not overwrite existing files
- [ ] Unit tests verify directory structure and idempotency

**Files**: `src/ai_team/cli.py`, `src/ai_team/loader.py` (find_repo_root), `tests/unit/test_init.py`
**Business Rules**: Git is source of truth — all created files must be Git-trackable plain text

---

### #4 — [BE] Implement agent registry CRUD
**Assigned**: backend-dev | **Priority**: 🔴 Critical | **Effort**: M | **Depends on**: #3
**Sprint**: 1 | **Labels**: backend, p0-critical, sprint-1, feature

**What**: Implement `registry.py` with `add_agent()`, `get_agent()`, `list_agents()`, `update_agent()` and CLI commands `ai-team agent add`, `ai-team agent list`, `ai-team agent get`.

**Why**: Teams need to register their AI agents so the system knows who participates.

**Acceptance Criteria**:
- [ ] `ai-team agent add --name architect --role "System design" --skills "design-system,review-pr" --memory-scope "read_all,write_architecture"` creates `ai/agents/architect.yaml`
- [ ] `ai-team agent list` prints all registered agents
- [ ] `ai-team agent get architect` prints the agent's details
- [ ] File writes are atomic (write to `.tmp`, then rename)
- [ ] Adding an agent with the same name twice raises a clear error (no silent overwrite)
- [ ] All reads go through `AgentEntry` Pydantic model
- [ ] Unit tests cover add/get/list/duplicate-add

**Files**: `src/ai_team/registry.py`, `src/ai_team/cli.py`, `tests/unit/test_registry.py`
**Business Rules**: No raw dict access; atomic writes; agent-agnostic YAML format

---

### #5 — [BE] Implement long-term memory system (append-only)
**Assigned**: backend-dev | **Priority**: 🔴 Critical | **Effort**: M | **Depends on**: #3
**Sprint**: 1 | **Labels**: backend, p0-critical, sprint-1, feature

**What**: Implement `memory.py` with `add()`, `list()`, `archive()`, `get()` — and explicitly `delete()` that raises `NotImplementedError`. CLI: `ai-team memory add`, `ai-team memory list`, `ai-team memory archive`.

**Why**: Persistent, append-only memory is the core value of the system — decisions and lessons must never be lost.

**Acceptance Criteria**:
- [ ] `ai-team memory add --type decision --agent architect --tags "auth,jwt" --content "..."` creates `ai/memory/long-term/2026-03-08-<slug>.md` with YAML frontmatter
- [ ] `ai-team memory list` returns non-archived entries only
- [ ] `ai-team memory list --type decision --tag auth` filters correctly
- [ ] `ai-team memory archive <slug>` sets `archived: true` in frontmatter; file still exists
- [ ] `memory.delete()` raises `NotImplementedError` (unit test must verify this)
- [ ] All reads go through `MemoryEntry` Pydantic model
- [ ] Malformed frontmatter raises `SchemaValidationError`, not raw exception

**Files**: `src/ai_team/memory.py`, `src/ai_team/cli.py`, `tests/unit/test_memory.py`
**Business Rules**: Append-only (rule #2); Schema validation at every read (rule implicit in arch)

---

### #6 — [BE] Implement context auto-loader (`ai-team load`)
**Assigned**: backend-dev | **Priority**: 🔴 Critical | **Effort**: M | **Depends on**: #4, #5
**Sprint**: 1 | **Labels**: backend, p0-critical, sprint-1, feature

**What**: Implement `loader.load_context()` that reads all `ai/` files and returns a `ProjectContext`. CLI: `ai-team load` outputs JSON to stdout.

**Why**: This is the core agent startup flow — agents call this to get full project context.

**Acceptance Criteria**:
- [ ] `ai-team load` outputs valid JSON matching `ProjectContext` schema
- [ ] Loads: requirements, architecture, api-design, db-schema, coding-standards, all agents, all non-archived memory entries
- [ ] Works when `ai/.vectordb/` does not exist (vector DB is optional)
- [ ] `--json` flag outputs machine-readable JSON; default output is human-readable summary
- [ ] Load time < 2s on fixture with 50 memory entries (benchmark test in QA)
- [ ] `find_repo_root()` walks up from cwd until `.git` is found; raises `ContextLoadError` if not found

**Files**: `src/ai_team/loader.py`, `src/ai_team/cli.py`, `tests/unit/test_loader.py`
**Business Rules**: Offline-capable (no network in loader); < 2s load time; vector DB absence is not an error

---

### #7 — [OPS] Create Git sync scripts and `ai/` .gitignore rules
**Assigned**: ops-dev | **Priority**: 🟠 High | **Effort**: S | **Depends on**: #3
**Sprint**: 1 | **Labels**: ops, p1-high, sprint-1, infra

**What**: Create `scripts/sync-agents.sh`, `scripts/init-ai-dir.sh`, and verify `.gitignore` correctly excludes `ai/.vectordb/`.

**Why**: Teams need a repeatable way to sync agent profiles and ensure the vector DB doesn't land in Git.

**Acceptance Criteria**:
- [ ] `scripts/sync-agents.sh` copies `CC_Doc/agents/*.md` → `.claude/agents/`; reports count of synced files
- [ ] `scripts/init-ai-dir.sh` creates the `ai/` scaffold (wraps `ai-team init`)
- [ ] Both scripts have `#!/bin/bash` + `set -e` + `chmod +x`
- [ ] `.gitignore` confirmed to include `ai/.vectordb/`
- [ ] README documents both scripts

**Files**: `scripts/sync-agents.sh`, `scripts/init-ai-dir.sh`, `.gitignore`, `README.md`
**Business Rules**: `ai/.vectordb/` must never be committed

---

### #8 — [QA] Write tests for Sprint 1 — loader, registry, memory, business rules
**Assigned**: qa-engineer | **Priority**: 🟠 High | **Effort**: M | **Depends on**: #4, #5, #6
**Sprint**: 1 | **Labels**: qa, p1-high, sprint-1, feature

**What**: Write unit and integration tests for `loader.py`, `registry.py`, `memory.py`, and the 3 core business rules: append-only memory, offline loader, schema validation.

**Why**: Business rules are only real if they're tested — especially the append-only memory constraint.

**Acceptance Criteria**:
- [ ] `tests/fixtures/sample_ai/` contains valid minimal `ai/` directory for tests
- [ ] `tests/unit/test_memory.py` includes `test_memory_no_delete` (verifies `NotImplementedError`)
- [ ] `tests/unit/test_loader.py` includes `test_loader_works_without_vectordb`
- [ ] `tests/unit/test_schema.py` verifies malformed YAML raises `SchemaValidationError`
- [ ] `tests/benchmarks/test_load_perf.py` asserts context load < 2s on 50-entry fixture
- [ ] `pytest --cov=ai_team tests/` shows ≥ 80% coverage on Sprint 1 modules
- [ ] All tests pass with `pytest tests/`

**Files**: `tests/fixtures/`, `tests/unit/test_*.py`, `tests/benchmarks/test_load_perf.py`
**Business Rules**: Tests must use `tmp_path`; no real API calls; must test all 5 business rules

---

## Conflict Analysis

| Issue | Touches | Conflicts With | Can Parallel |
|-------|---------|---------------|-------------|
| #1 OPS scaffolding | `pyproject.toml`, CI, `.gitignore` | none | — |
| #2 BE schemas | `src/ai_team/schema.py` | none after #1 | — |
| #3 BE init/scaffold | `src/ai_team/loader.py`, `cli.py` | none after #2 | — |
| #4 BE registry | `src/ai_team/registry.py`, `cli.py` | conflicts with #5, #6 on `cli.py` | ✅ with #5 if cli.py split cleanly |
| #5 BE memory | `src/ai_team/memory.py`, `cli.py` | conflicts with #4, #6 on `cli.py` | ✅ with #4 if cli.py split cleanly |
| #6 BE loader | `src/ai_team/loader.py`, `cli.py` | needs #4, #5 complete | after #4+#5 |
| #7 OPS scripts | `scripts/`, `.gitignore`, `README.md` | none | ✅ with #4, #5 |
| #8 QA tests | `tests/` | needs #4, #5, #6 | after #6 |

**Execution order**: #1 → #2 → #3 → (#4 ‖ #5 ‖ #7) → #6 → #8
