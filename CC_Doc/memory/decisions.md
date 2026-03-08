# Decision Log — AI Team Shared Context System

> All architecture and product decisions are recorded here.
> Format: DEC-NNN | Made by agent | Date | Status

---

## DEC-001: Git-first, file-based storage (no primary database)

**Made by**: Architect Agent (project-init)
**Date**: 2026-03-08
**Status**: ✅ Accepted

### Context
Need to enable multiple AI agents (Claude, Cursor, Copilot, custom) to share project context.
The solution must work without a hosted server and must be version-controlled.

### Options Considered
1. **File-based Git storage** — Markdown/YAML files in `ai/` directory, Git-tracked
2. **SQLite database** — embedded DB, single file, Git-trackable but not human-readable
3. **Hosted API** — REST service, requires infrastructure, not team-local

### Decision
All persistent state lives in Git-tracked Markdown/YAML files under `ai/`. No primary database.

### Rationale
- Git tracking gives version history for free
- Human-readable files work with any agent type without special tooling
- Zero infrastructure — works in any team's existing repo
- Aligns with the "Git is source of truth" business rule

### Consequences
- ✅ Portable, version-controlled, agent-agnostic
- ✅ No ops overhead
- ⚠️ No real-time queries — context loaded at session start (acceptable for the use case)
- ⚠️ Large memory sets need careful file organization to keep load time < 2s

**Affected files**: `src/ai_team/loader.py`, `src/ai_team/memory.py`, `ai/` directory structure

---

## DEC-002: Python CLI as primary interface (not a server or VS Code extension)

**Made by**: Architect Agent (project-init)
**Date**: 2026-03-08
**Status**: ✅ Accepted

### Context
Teams need a way to interact with the context system. Options range from a simple CLI to
a full web app or IDE extension.

### Options Considered
1. **Python CLI package** — `ai-team` CLI installed via pip, runs locally
2. **REST API server** — HTTP server, requires running a process
3. **VS Code extension** — rich UI but tool-specific, locks out non-VS Code users

### Decision
`ai-team` Python package with Click CLI. Installed locally per project via pip/uv.

### Rationale
- Zero infrastructure — no server to run or manage
- Works with any terminal, any OS, any agent
- Scriptable — can be called from agent startup scripts
- Aligns with agent-agnostic principle

### Consequences
- ✅ Zero ops overhead, universal compatibility
- ✅ Easy to script agent startup: `eval $(ai-team load --json)`
- ⚠️ No web UI (explicitly out of scope for MVP)

**Affected files**: `src/ai_team/cli.py`, `pyproject.toml`

---

## DEC-003: ChromaDB (embedded) for vector storage

**Made by**: Architect Agent (project-init)
**Date**: 2026-03-08
**Status**: ✅ Accepted

### Context
Sprint 2 requires semantic search over 100K+ memory entries. Need a vector DB that works
without a server and is persistent across sessions.

### Options Considered
1. **ChromaDB embedded** — persistent local file-based vector DB, no server
2. **Pinecone hosted** — managed service, requires API key and internet
3. **pgvector** — PostgreSQL extension, requires running Postgres
4. **Plain text search** — `grep`-based, no semantic capability

### Decision
ChromaDB with persistent local storage at `ai/.vectordb/`. Git-ignored by default.
Provide `ai-team vector rebuild` to reconstruct from Markdown files.

### Rationale
- No server required — embedded like SQLite
- Persistent across sessions
- Fast enough for 100K entries
- Rebuildable from source — aligns with "Git is source of truth" (Markdown files are canonical)

### Consequences
- ✅ No ops overhead, fast local queries
- ✅ Rebuildable — vector index is derived, not canonical
- ⚠️ `ai/.vectordb/` must be Git-ignored (too large); must be rebuilt after `git clone`
- ⚠️ Multi-machine concurrent writes not supported (acceptable — `git pull` before session)

**Affected files**: `src/ai_team/vector.py`, `.gitignore`

---

## DEC-004: Pydantic v2 for all schema validation

**Made by**: Architect Agent (project-init)
**Date**: 2026-03-08
**Status**: ✅ Accepted

### Context
Multiple data formats (agent YAML, memory Markdown frontmatter, skills YAML) need consistent
validation. Raw dict access leads to runtime errors and unclear error messages.

### Options Considered
1. **Pydantic v2** — fast, type-safe, self-documenting models
2. **dataclasses + marshmallow** — more verbose, two libraries to maintain
3. **TypedDict only** — no runtime validation, just type hints

### Decision
All file reads go through Pydantic models defined in `schema.py`. No raw dict access anywhere
in the codebase.

### Rationale
- Single source of truth for data shape (one file: `schema.py`)
- Runtime validation with clear error messages (not raw `KeyError`)
- Pydantic v2 is fast — negligible overhead vs. 2s load budget
- Self-documenting — new engineers read `schema.py` to understand data shapes

### Consequences
- ✅ Type-safe, validated, clear errors
- ✅ One place to update when schema changes
- ⚠️ Schema changes require all consumers to update — communicate breaking changes via ADR

**Affected files**: `src/ai_team/schema.py`, all modules that read files
