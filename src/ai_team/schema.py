"""Pydantic v2 schemas for all AI Team core data types."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class AgentEntry(BaseModel):
    """An AI agent registered in this repository."""

    name: str
    role: str
    skills: list[str] = Field(default_factory=list)
    prompt_file: str = ""
    memory_scope: str = ""
    created_at: date = Field(default_factory=date.today)


class MemoryEntry(BaseModel):
    """A single long-term memory entry (append-only)."""

    type: Literal["decision", "bug", "incident", "lesson", "pattern"]
    agent: str
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    archived: bool = False
    content: str


class SkillDefinition(BaseModel):
    """A reusable skill that agents can invoke."""

    name: str
    description: str
    input_schema: dict[str, str] = Field(default_factory=dict)
    output_schema: dict[str, str] = Field(default_factory=dict)
    usable_by: list[str] = Field(default_factory=list)


class ProjectContext(BaseModel):
    """Full project context returned by loader.load_context(). In-memory only."""

    requirements: str = ""
    architecture: str = ""
    api_design: str = ""
    db_schema: str = ""
    standards: str = ""
    agents: list[AgentEntry] = Field(default_factory=list)
    skills: list[SkillDefinition] = Field(default_factory=list)
    memory: list[MemoryEntry] = Field(default_factory=list)
