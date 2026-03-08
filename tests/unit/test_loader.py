"""Unit tests for loader.py — context loader."""

import pytest

from ai_team.exceptions import ContextLoadError
from ai_team.loader import load_context
from ai_team.memory import add as memory_add
from ai_team.registry import add_agent


@pytest.fixture
def ai_repo(tmp_path):
    """A repo with full ai/ scaffold."""
    (tmp_path / ".git").mkdir()
    ai = tmp_path / "ai"
    ai.mkdir()
    (ai / "requirements.md").write_text("# Requirements\nUse Python 3.11+", encoding="utf-8")
    (ai / "architecture.md").write_text("# Architecture\nFile-based", encoding="utf-8")
    (ai / "api-design.md").write_text("# API Design", encoding="utf-8")
    (ai / "db-schema.md").write_text("# DB Schema", encoding="utf-8")
    (ai / "coding-standards.md").write_text("# Standards", encoding="utf-8")
    (ai / "agents").mkdir()
    (ai / "skills").mkdir()
    (ai / "memory" / "long-term").mkdir(parents=True)
    (ai / "memory" / "short-term").mkdir()
    return tmp_path


class TestLoadContext:
    def test_loads_doc_files(self, ai_repo):
        ctx = load_context(ai_repo)
        assert "Python 3.11+" in ctx.requirements
        assert "File-based" in ctx.architecture

    def test_loads_agents(self, ai_repo):
        add_agent(ai_repo, "architect", "System design")
        ctx = load_context(ai_repo)
        assert len(ctx.agents) == 1
        assert ctx.agents[0].name == "architect"

    def test_loads_memory(self, ai_repo):
        memory_add(ai_repo, "decision", "architect", "Use RS256")
        ctx = load_context(ai_repo)
        assert len(ctx.memory) == 1
        assert ctx.memory[0].content == "Use RS256"

    def test_excludes_archived_memory(self, ai_repo):
        from ai_team.memory import archive
        memory_add(ai_repo, "decision", "architect", "active")
        memory_add(ai_repo, "bug", "qa", "to archive")
        mem_dir = ai_repo / "ai" / "memory" / "long-term"
        bug_slugs = [f.stem for f in sorted(mem_dir.glob("*-bug-*.md"))]
        for slug in bug_slugs:
            archive(ai_repo, slug)

        ctx = load_context(ai_repo)
        assert len(ctx.memory) == 1
        assert ctx.memory[0].type == "decision"

    def test_loader_works_without_vectordb(self, ai_repo):
        """Business rule: ai/.vectordb/ absence must not raise an error."""
        assert not (ai_repo / "ai" / ".vectordb").exists()
        ctx = load_context(ai_repo)  # must not raise
        assert ctx is not None

    def test_loader_works_without_ai_dir(self, tmp_path):
        """Missing ai/ dir returns empty context, not an error."""
        (tmp_path / ".git").mkdir()
        ctx = load_context(tmp_path)
        assert ctx.requirements == ""
        assert ctx.agents == []
        assert ctx.memory == []

    def test_returns_project_context_schema(self, ai_repo):
        from ai_team.schema import ProjectContext
        ctx = load_context(ai_repo)
        assert isinstance(ctx, ProjectContext)

    def test_raises_for_invalid_repo_root(self, tmp_path):
        invalid = tmp_path / "nonexistent"
        with pytest.raises(ContextLoadError):
            load_context(invalid)

    def test_json_serializable(self, ai_repo):
        import json
        ctx = load_context(ai_repo)
        data = json.loads(ctx.model_dump_json())
        assert "requirements" in data
        assert "agents" in data
        assert "memory" in data
