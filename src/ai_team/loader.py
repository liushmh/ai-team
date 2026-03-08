"""Context loader for AI Team Shared Context System."""

from __future__ import annotations

from pathlib import Path

from ai_team.exceptions import ContextLoadError
from ai_team.schema import ProjectContext

# Files created by `ai-team init` under ai/
_SCAFFOLD_DOCS = {
    "requirements.md": "# Requirements\n\n<!-- Add project requirements here -->\n",
    "architecture.md": "# Architecture\n\n<!-- Add architecture decisions here -->\n",
    "api-design.md": "# API Design\n\n<!-- Add API design docs here -->\n",
    "db-schema.md": "# Database Schema\n\n<!-- Add database schema here -->\n",
    "coding-standards.md": "# Coding Standards\n\n<!-- Add coding standards here -->\n",
}

_SCAFFOLD_DIRS = [
    "agents",
    "skills",
    "memory/long-term",
    "memory/short-term",
]


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up from `start` (default: cwd) until a .git marker is found.

    Handles both .git as a directory (normal repos) and .git as a file (worktrees/submodules).

    Raises:
        ContextLoadError: if no .git marker found up to filesystem root.
    """
    current = (start or Path.cwd()).resolve()
    for directory in [current, *current.parents]:
        git_marker = directory / ".git"
        if git_marker.exists():  # True for both file and directory
            return directory
    raise ContextLoadError(
        f"No Git repository found. Searched from {current} to filesystem root."
    )


def init_ai_directory(repo_root: Path) -> dict[str, bool]:
    """Create the canonical ai/ scaffold under repo_root.

    Idempotent: existing files and directories are not overwritten.

    Returns:
        dict mapping created path (relative to repo_root) → True if created, False if skipped.
    """
    ai_root = repo_root / "ai"
    results: dict[str, bool] = {}

    # Create directories
    for dir_path in _SCAFFOLD_DIRS:
        target = ai_root / dir_path
        target.mkdir(parents=True, exist_ok=True)

    # Create doc files (only if they don't exist)
    for filename, placeholder in _SCAFFOLD_DOCS.items():
        target = ai_root / filename
        rel = str(target.relative_to(repo_root))
        if target.exists():
            results[rel] = False
        else:
            target.write_text(placeholder, encoding="utf-8")
            results[rel] = True

    return results


def _read_doc(path: Path) -> str:
    """Read a markdown doc file, returning empty string if missing."""
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def load_context(repo_root: Path) -> ProjectContext:
    """Load the full project context from ai/ directory.

    Reads docs, agents, and non-archived memory entries. Gracefully handles
    missing ai/ directory or ai/.vectordb/ — neither is an error.

    Raises:
        ContextLoadError: if repo_root is not a valid directory.
    """
    if not repo_root.is_dir():
        raise ContextLoadError(f"Repository root not found: {repo_root}")

    ai_root = repo_root / "ai"

    # Load doc files
    requirements = _read_doc(ai_root / "requirements.md")
    architecture = _read_doc(ai_root / "architecture.md")
    api_design = _read_doc(ai_root / "api-design.md")
    db_schema = _read_doc(ai_root / "db-schema.md")
    standards = _read_doc(ai_root / "coding-standards.md")

    # Load agents (empty list if ai/agents/ missing)
    from ai_team.registry import list_agents
    agents = list_agents(repo_root)

    # Load non-archived memory (empty list if ai/memory/ missing)
    from ai_team.memory import list_entries
    memory = list_entries(repo_root)

    # ai/.vectordb/ absence is not an error — vector DB is optional
    return ProjectContext(
        requirements=requirements,
        architecture=architecture,
        api_design=api_design,
        db_schema=db_schema,
        standards=standards,
        agents=agents,
        memory=memory,
    )
