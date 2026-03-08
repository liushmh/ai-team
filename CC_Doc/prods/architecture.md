# AI Team Shared Context System — Architecture

**Version**: 1.0 | **Created**: 2026-03-08 | **Owner**: Architect

---

## Tech Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Primary storage | Markdown + YAML files in Git | Git as source of truth; agent-agnostic; human-readable |
| Schema format | YAML frontmatter + Markdown body | Structured metadata (frontmatter) + rich content (body) |
| Context loader | Python 3.11+ CLI (Click) | Cross-platform; fast file I/O; rich YAML/Markdown ecosystem |
| Vector storage | ChromaDB (local, file-based) | Embedded, no server; persistent; fast for 100K entries |
| Embeddings | OpenAI text-embedding-3-small (local fallback: nomic-embed-text) | Fast, cheap; local fallback for air-gapped teams |
| Access control | File system permissions + Python enforcer layer | Simple; Git-enforced; no external auth for v1 |
| Testing | pytest + pytest-tmp-path | Isolated file system tests; no external dependencies |
| CI | GitHub Actions | Linting (ruff), tests (pytest), schema validation on every PR |
| Package | pip / pyproject.toml (uv) | Modern Python packaging |

---

## Deployment Model

**File-based embedded tool** — not a server, not a SaaS.

Teams install the `ai-team` Python package locally. All data lives in their Git repo.
No hosted infrastructure required for MVP.

Optional: ChromaDB vector index stored at `ai/.vectordb/` (Git-ignored or LFS).

---

## System Components

```
┌─────────────────────────────────────────────────────────┐
│                    ai-team CLI                           │
│  ai-team load | ai-team memory | ai-team agent | ...    │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────▼────────────────┐
        │     Context Loader          │
        │  reads ai/ → structured     │
        │  context dict for agents    │
        └──────┬──────────────────────┘
               │
   ┌───────────▼──────────┐    ┌──────────────────────┐
   │   File Storage        │    │   Vector Storage      │
   │   ai/                 │    │   ai/.vectordb/       │
   │   ├── requirements.md │    │   (ChromaDB)          │
   │   ├── architecture.md │    │   memory entries      │
   │   ├── api-design.md   │    │   decisions           │
   │   ├── db-schema.md    │    │   incidents           │
   │   ├── standards.md    │    └──────────────────────┘
   │   ├── agents/         │
   │   │   └── *.yaml      │
   │   ├── skills/         │
   │   │   └── *.yaml      │
   │   └── memory/         │
   │       ├── long-term/  │
   │       └── short-term/ │
   └──────────────────────┘
```

---

## Data Models (Canonical Schemas)

### AgentEntry — `ai/agents/<agent-name>.yaml`
```yaml
name: architect
role: System design and architecture decisions
skills:
  - design-system
  - review-pr
  - analyze-conflicts
prompt_file: ai/agents/architect-prompt.md
memory_scope: read_all, write_architecture
created_at: 2026-03-08
```

### MemoryEntry — `ai/memory/long-term/<YYYY-MM-DD>-<slug>.md`
```yaml
---
type: decision | bug | incident | lesson | pattern
agent: architect | builder | qa | ops
tags: [auth, performance, database]
created_at: 2026-03-08T10:00:00Z
archived: false
---
# Memory content here (Markdown)
```

### SkillDefinition — `ai/skills/<skill-name>.yaml`
```yaml
name: generate-db-schema
description: Generate a normalized database schema from entity descriptions
input_schema:
  entities: list[str]
  relationships: list[str]
output_schema:
  schema_sql: str
  schema_md: str
usable_by: [architect, builder]
```

### ProjectContext (in-memory, loaded by loader.py)
```python
ProjectContext {
  requirements: str        # content of ai/requirements.md
  architecture: str        # content of ai/architecture.md
  api_design: str          # content of ai/api-design.md
  db_schema: str           # content of ai/db-schema.md
  standards: str           # content of ai/coding-standards.md
  agents: list[AgentEntry]
  skills: list[SkillDefinition]
  memory: list[MemoryEntry]  # long-term entries, not archived
}
```

---

## File Structure

```
src/
├── ai_team/
│   ├── cli.py          ← Click CLI entry points (ai-team load, agent, memory, skills)
│   ├── loader.py       ← Context loading logic (reads ai/ → ProjectContext)
│   ├── registry.py     ← Agent registry CRUD
│   ├── memory.py       ← Memory read/write/archive/search
│   ├── skills.py       ← Skills library CRUD
│   ├── vector.py       ← ChromaDB integration (embed + search)
│   ├── access.py       ← Permission enforcement (agent_scope → allowed paths)
│   └── schema.py       ← Pydantic models for AgentEntry, MemoryEntry, SkillDefinition, ProjectContext
tests/
├── unit/
├── integration/
└── fixtures/           ← Sample ai/ directory for tests
```

---

## Code Conventions

### Mandatory Patterns

- **Schema validation**: All file reads use Pydantic models from `schema.py`. No raw dict access anywhere.
- **Error handling**: Raise typed exceptions (`ContextLoadError`, `PermissionDeniedError`, `SchemaValidationError`). Never swallow exceptions silently.
- **File writes**: Always atomic — write to `.tmp` file, then `os.rename()`. Never partial writes.
- **Memory append-only**: `memory.add()` only. No `memory.delete()`. Use `memory.archive(slug)` to retire entries.
- **CLI output**: Human-readable default; `--json` flag for structured output. All errors to stderr with exit code 1.
- **Path resolution**: Always resolve file paths relative to repo root using `find_repo_root()`. No hardcoded paths.

### Prohibited Anti-Patterns

- ❌ Raw `open()` without Pydantic validation on the parsed result
- ❌ Hardcoded file paths — always use `find_repo_root()` + relative paths
- ❌ Direct ChromaDB calls outside `vector.py`
- ❌ Any network calls in context loader (must work offline)
- ❌ Mutable global state
- ❌ `memory.delete()` — use `memory.archive()` instead

---

## ADRs

### ADR-001: Git-first, file-based storage (no primary database)
- **Status**: ✅ Accepted
- **Context**: Need agent-agnostic context sharing that works across tools (Claude, Cursor, Copilot)
- **Options considered**: (A) File-based Git storage, (B) SQLite database, (C) Hosted API
- **Decision**: All persistent state in Git-tracked Markdown/YAML files. No primary database.
- **Consequences**: Simple, portable, version-controlled. Trade-off: no real-time queries (acceptable — context loads at session start).

### ADR-002: Python CLI as primary interface (not a server/API)
- **Status**: ✅ Accepted
- **Context**: Must work in any team's environment without hosted infrastructure
- **Options considered**: (A) Python CLI package, (B) REST API server, (C) VS Code extension
- **Decision**: `ai-team` Python package with Click CLI. Installed locally per repo.
- **Consequences**: Zero ops overhead. Trade-off: no web UI (out of scope for MVP).

### ADR-003: ChromaDB for vector storage (embedded, file-based)
- **Status**: ✅ Accepted
- **Context**: Need semantic search over 100K memory entries. Must work without a server.
- **Options considered**: (A) ChromaDB embedded, (B) Pinecone hosted, (C) pgvector, (D) plain text search
- **Decision**: ChromaDB with persistent local storage at `ai/.vectordb/`.
- **Consequences**: No server to manage. Trade-off: not suitable for multi-machine concurrent writes (acceptable — `git pull` before session).

### ADR-004: Pydantic for all schema validation
- **Status**: ✅ Accepted
- **Context**: Multiple data formats (agent YAML, memory MD, skills YAML) need consistent validation
- **Options considered**: (A) Pydantic v2, (B) dataclasses + marshmallow, (C) TypedDict only
- **Decision**: All file reads go through Pydantic models in `schema.py`.
- **Consequences**: Type-safe, self-documenting schemas. Trade-off: slightly slower reads (negligible vs. 2s budget).
