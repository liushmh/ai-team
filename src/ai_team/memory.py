"""Long-term memory system (append-only) for AI Team Shared Context System."""

from __future__ import annotations

import hashlib
import os
from datetime import UTC, datetime
from pathlib import Path

import frontmatter
from pydantic import ValidationError

from ai_team.exceptions import SchemaValidationError
from ai_team.schema import MemoryEntry


def _memory_dir(repo_root: Path) -> Path:
    return repo_root / "ai" / "memory" / "long-term"


def _make_slug(type: str, agent: str, created_at: datetime) -> str:
    """Generate a unique filename slug: YYYY-MM-DD-{type}-{agent}-{hash6}."""
    date_str = created_at.strftime("%Y-%m-%d")
    raw = f"{date_str}-{type}-{agent}-{created_at.isoformat()}"
    hash6 = hashlib.sha256(raw.encode()).hexdigest()[:6]
    return f"{date_str}-{type}-{agent}-{hash6}"


def _read_entry(path: Path) -> MemoryEntry:
    """Parse a memory file and validate through MemoryEntry schema."""
    try:
        post = frontmatter.load(str(path))
    except Exception as e:
        raise SchemaValidationError(f"Failed to parse frontmatter in {path}: {e}") from e
    try:
        return MemoryEntry(content=post.content, **post.metadata)
    except (ValidationError, TypeError) as e:
        raise SchemaValidationError(f"Schema validation failed for {path}: {e}") from e


def _write_entry(path: Path, entry: MemoryEntry) -> None:
    """Atomically write a memory entry to disk."""
    metadata = entry.model_dump(mode="json", exclude={"content"})
    post = frontmatter.Post(entry.content, **metadata)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(frontmatter.dumps(post), encoding="utf-8")
    os.rename(tmp, path)


def add(
    repo_root: Path,
    type: str,
    agent: str,
    content: str,
    tags: list[str] | None = None,
) -> MemoryEntry:
    """Create a new memory entry. Always creates a new file — never overwrites."""
    mem_dir = _memory_dir(repo_root)
    mem_dir.mkdir(parents=True, exist_ok=True)

    created_at = datetime.now(UTC)
    entry = MemoryEntry(
        type=type,  # type: ignore[arg-type]
        agent=agent,
        content=content,
        tags=tags or [],
        created_at=created_at,
        archived=False,
    )
    slug = _make_slug(type, agent, created_at)
    path = mem_dir / f"{slug}.md"
    _write_entry(path, entry)
    return entry


def get(repo_root: Path, slug: str) -> MemoryEntry:
    """Retrieve a memory entry by slug. Raises KeyError if not found."""
    path = _memory_dir(repo_root) / f"{slug}.md"
    if not path.exists():
        raise KeyError(f"Memory entry '{slug}' not found.")
    return _read_entry(path)


def list_entries(
    repo_root: Path,
    type: str | None = None,
    tag: str | None = None,
) -> list[MemoryEntry]:
    """Return all non-archived memory entries, optionally filtered by type and/or tag."""
    mem_dir = _memory_dir(repo_root)
    if not mem_dir.exists():
        return []

    entries = []
    for path in sorted(mem_dir.glob("*.md")):
        try:
            entry = _read_entry(path)
        except SchemaValidationError:
            continue  # skip malformed files rather than crashing the whole list
        if entry.archived:
            continue
        if type is not None and entry.type != type:
            continue
        if tag is not None and tag not in entry.tags:
            continue
        entries.append(entry)
    return entries


def archive(repo_root: Path, slug: str) -> None:
    """Set archived=True on a memory entry. The file is kept — never deleted."""
    path = _memory_dir(repo_root) / f"{slug}.md"
    if not path.exists():
        raise KeyError(f"Memory entry '{slug}' not found.")
    entry = _read_entry(path)
    archived_entry = entry.model_copy(update={"archived": True})
    _write_entry(path, archived_entry)


def delete(repo_root: Path, slug: str) -> None:
    """Not implemented — memory is append-only. Use archive() instead."""
    raise NotImplementedError(
        "Memory is append-only. Use archive() to retire an entry instead of deleting it."
    )
