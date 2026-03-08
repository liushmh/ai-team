"""Agent registry CRUD for AI Team Shared Context System."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import ValidationError

from ai_team.exceptions import SchemaValidationError
from ai_team.schema import AgentEntry


def _agents_dir(repo_root: Path) -> Path:
    return repo_root / "ai" / "agents"


def _agent_path(repo_root: Path, name: str) -> Path:
    return _agents_dir(repo_root) / f"{name}.yaml"


def _read_agent(path: Path) -> AgentEntry:
    """Read and validate an agent YAML file."""
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise SchemaValidationError(f"Invalid YAML in {path}: {e}") from e
    try:
        return AgentEntry(**raw)
    except (ValidationError, TypeError) as e:
        raise SchemaValidationError(f"Schema validation failed for {path}: {e}") from e


def _write_agent(repo_root: Path, agent: AgentEntry) -> None:
    """Atomically write an agent to ai/agents/<name>.yaml."""
    agents_dir = _agents_dir(repo_root)
    agents_dir.mkdir(parents=True, exist_ok=True)

    target = _agent_path(repo_root, agent.name)
    tmp = target.with_suffix(".tmp")
    data = agent.model_dump(mode="json")
    tmp.write_text(yaml.dump(data, allow_unicode=True, sort_keys=True), encoding="utf-8")
    os.rename(tmp, target)


def add_agent(
    repo_root: Path,
    name: str,
    role: str,
    skills: list[str] | None = None,
    prompt_file: str = "",
    memory_scope: str = "",
) -> AgentEntry:
    """Register a new agent. Raises ValueError if agent already exists."""
    target = _agent_path(repo_root, name)
    if target.exists():
        raise ValueError(f"Agent '{name}' already exists at {target}. Use update_agent() to modify.")

    agent = AgentEntry(
        name=name,
        role=role,
        skills=skills or [],
        prompt_file=prompt_file,
        memory_scope=memory_scope,
    )
    _write_agent(repo_root, agent)
    return agent


def get_agent(repo_root: Path, name: str) -> AgentEntry:
    """Retrieve a registered agent by name. Raises KeyError if not found."""
    path = _agent_path(repo_root, name)
    if not path.exists():
        raise KeyError(f"Agent '{name}' not found. Run 'ai-team agent list' to see registered agents.")
    return _read_agent(path)


def list_agents(repo_root: Path) -> list[AgentEntry]:
    """Return all registered agents, sorted by name."""
    agents_dir = _agents_dir(repo_root)
    if not agents_dir.exists():
        return []
    agents = []
    for path in sorted(agents_dir.glob("*.yaml")):
        agents.append(_read_agent(path))
    return agents


def update_agent(repo_root: Path, name: str, **fields: object) -> AgentEntry:
    """Partially update an existing agent. Raises KeyError if not found."""
    agent = get_agent(repo_root, name)
    updated = agent.model_copy(update=fields)
    _write_agent(repo_root, updated)
    return updated
