# AI Team Shared Context System — Project Brain

**Version**: 1.0 | **Initialized**: 2026-03-08
**Status**: Sprint 1 ready — no code written yet

---

## Product

**What it is**: A Git-based, file-first platform that lets multiple AI agents in a development
team share project knowledge, memory, and skills. All state lives in `ai/` under the repo root,
tracked by Git, readable by any agent type (Claude, Cursor, Copilot, custom).

**Core value**: Any AI agent starts a session and immediately has full project context — no
manual re-briefing, no lost knowledge.

**Primary users**: Dev teams using 2+ AI coding agents simultaneously.

---

## Business Rules (Never Violate)

| # | Rule | Code Implication |
|---|------|-----------------|
| 1 | **Git is source of truth** | All persistent state in Git-tracked files under `ai/`. No database writes that bypass Git. |
| 2 | **Memory is append-only** | `memory.add()` creates new file. `memory.archive()` sets `archived: true`. `memory.delete()` raises `NotImplementedError`. |
| 3 | **Agent-agnostic schema** | Files under `ai/` use plain YAML frontmatter + Markdown. No Claude/Cursor-specific syntax. |
| 4 | **Context load < 2s** | `loader.load_context()` completes in < 2s. Anything slower must be async/deferred. |
| 5 | **Builder cannot modify architecture** | `access.check_write_permission(agent, path)` raises `PermissionDeniedError` if agent's `memory_scope` doesn't cover target path. |

---

## Core Entities

```python
AgentEntry {
  name: str               # unique identifier, also the YAML filename
  role: str               # human description of what this agent does
  skills: list[str]       # skill names from ai/skills/*.yaml
  prompt_file: str        # path to agent's prompt MD, relative to repo root
  memory_scope: str       # e.g. "read_all, write_architecture"
  created_at: date
}

MemoryEntry {
  type: "decision" | "bug" | "incident" | "lesson" | "pattern"
  agent: str              # who wrote this
  tags: list[str]         # for filtering
  created_at: datetime
  archived: bool          # false = active, true = retired (NEVER deleted)
  content: str            # Markdown body
}

SkillDefinition {
  name: str
  description: str
  input_schema: dict[str, str]
  output_schema: dict[str, str]
  usable_by: list[str]    # agent names
}

ProjectContext {           # in-memory only, returned by loader.load_context()
  requirements: str
  architecture: str
  api_design: str
  db_schema: str
  standards: str
  agents: list[AgentEntry]
  skills: list[SkillDefinition]
  memory: list[MemoryEntry]   # non-archived only
}
```

---

## Architecture Conventions

### File Structure
```
src/ai_team/
├── cli.py       ← Click CLI entry points
├── loader.py    ← load_context(), find_repo_root()
├── registry.py  ← agent CRUD
├── memory.py    ← memory add/list/archive (NO delete)
├── skills.py    ← skills CRUD
├── vector.py    ← ChromaDB, EmbeddingProvider, embed/search/rebuild
├── access.py    ← permission enforcement
└── schema.py    ← all Pydantic models
```

### Key Interfaces
- `loader.load_context(repo_root: Path) -> ProjectContext` — core agent startup call
- `memory.add(repo_root, type, agent, tags, content) -> MemoryEntry` — write memory
- `memory.archive(repo_root, slug) -> None` — retire memory (never delete)
- `vector.embed_and_store(entry: MemoryEntry) -> None` — graceful no-op if vector DB absent
- `vector.search(query: str, top_k: int) -> list[SearchResult]` — semantic search
- `access.check_write_permission(agent_name, target_path, repo_root) -> bool` — raises PermissionDeniedError

### Tech Stack
- Python 3.11+, Click 8, Pydantic v2, PyYAML, python-frontmatter
- ChromaDB (embedded, `ai/.vectordb/`), OpenAI text-embedding-3-small + nomic-embed-text fallback
- pytest + pytest-cov + pytest-benchmark, ruff
- GitHub Actions CI, uv + pyproject.toml, PyPI release

---

## Agent Team

| Wave | Agent | File | Expertise |
|------|-------|------|-----------|
| 1 | 👩‍💼 PM | `product-manager.md` | Feature scope, business rules, sprint scope |
| 1 | 🏗️ Arch | `architect.md` | System design, ADRs, code conventions, conflict analysis |
| 1 | 📋 PjM | `project-manager.md` | Sprint planning, issue creation, dependency tracking |
| 2 | ⚙️ BE | `backend-dev.md` | CLI, loader, registry, memory, skills, access |
| 2 | 🤖 AI | `ai-dev.md` | ChromaDB, embeddings, vector search, log ingestion |
| 2 | 🧪 QA | `qa-engineer.md` | pytest, business rule tests, performance benchmarks |
| 2 | 🚀 Ops | `ops-dev.md` | pyproject.toml, CI/CD, PyPI, scripts |

---

## Decision Summary

| ADR | Decision | Status |
|-----|----------|--------|
| ADR-001 | Git-first file-based storage (no primary DB) | ✅ Accepted |
| ADR-002 | Python CLI as primary interface (not server/API) | ✅ Accepted |
| ADR-003 | ChromaDB embedded for vector storage | ✅ Accepted |
| ADR-004 | Pydantic v2 for all schema validation | ✅ Accepted |

---

## Known Issues / Risks

| Area | Risk | Mitigation |
|------|------|-----------|
| Memory list performance | 100K files in `ai/memory/long-term/` slow to glob | Filter archived early; add `--limit` flag |
| ChromaDB rebuild cost | Embedding 100K entries = slow + expensive | Batch in 100s; skip already-indexed; show progress |
| Path resolution | `.git` as file (submodule) vs directory | Handle both cases in `find_repo_root()` |
| Benchmark flakiness in CI | Slow CI machines → 2s threshold fails | Use relative benchmark, not absolute |

---

## Sprint Status

- **Sprint 1**: ✅ COMPLETE — 8/8 issues done. 74 tests, 85% coverage, load < 2s. Not yet pushed to remote.
  - Key files: `src/ai_team/{schema,exceptions,loader,registry,memory,cli}.py`
- **Sprint 2**: Scope defined in sprint-plan.md. Issues not yet broken down.
- **Sprint 3**: Scope defined in sprint-plan.md. Issues not yet broken down.
