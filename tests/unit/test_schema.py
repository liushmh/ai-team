"""Unit tests for schema.py Pydantic models."""

import pytest
from pydantic import ValidationError

from ai_team.schema import AgentEntry, MemoryEntry, ProjectContext, SkillDefinition


class TestAgentEntry:
    def test_valid_minimal(self):
        agent = AgentEntry(name="architect", role="System design")
        assert agent.name == "architect"
        assert agent.skills == []
        assert agent.prompt_file == ""

    def test_valid_full(self):
        agent = AgentEntry(
            name="backend-dev",
            role="CLI development",
            skills=["design-system", "review-pr"],
            prompt_file="CC_Doc/agents/backend-dev.md",
            memory_scope="read_all,write_architecture",
        )
        assert len(agent.skills) == 2

    def test_missing_required_name(self):
        with pytest.raises(ValidationError):
            AgentEntry(role="System design")

    def test_missing_required_role(self):
        with pytest.raises(ValidationError):
            AgentEntry(name="architect")


class TestMemoryEntry:
    def test_valid_decision(self):
        entry = MemoryEntry(type="decision", agent="architect", content="Use RS256 for JWT")
        assert entry.archived is False
        assert entry.tags == []

    def test_valid_all_types(self):
        for t in ("decision", "bug", "incident", "lesson", "pattern"):
            entry = MemoryEntry(type=t, agent="architect", content="test")
            assert entry.type == t

    def test_invalid_type(self):
        with pytest.raises(ValidationError):
            MemoryEntry(type="unknown", agent="architect", content="test")

    def test_archived_defaults_false(self):
        entry = MemoryEntry(type="bug", agent="qa", content="Found a bug")
        assert entry.archived is False

    def test_tags_default_empty_list(self):
        entry = MemoryEntry(type="lesson", agent="qa", content="Learned something")
        assert entry.tags == []

    def test_missing_required_agent(self):
        with pytest.raises(ValidationError):
            MemoryEntry(type="decision", content="test")

    def test_missing_required_content(self):
        with pytest.raises(ValidationError):
            MemoryEntry(type="decision", agent="architect")


class TestSkillDefinition:
    def test_valid(self):
        skill = SkillDefinition(name="review-pr", description="Review a pull request")
        assert skill.usable_by == []
        assert skill.input_schema == {}

    def test_missing_required_name(self):
        with pytest.raises(ValidationError):
            SkillDefinition(description="Review a pull request")


class TestProjectContext:
    def test_empty_defaults(self):
        ctx = ProjectContext()
        assert ctx.requirements == ""
        assert ctx.agents == []
        assert ctx.memory == []

    def test_with_agents_and_memory(self):
        agent = AgentEntry(name="architect", role="System design")
        entry = MemoryEntry(type="decision", agent="architect", content="test")
        ctx = ProjectContext(agents=[agent], memory=[entry])
        assert len(ctx.agents) == 1
        assert len(ctx.memory) == 1
