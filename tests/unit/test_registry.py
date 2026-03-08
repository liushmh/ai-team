"""Unit tests for registry.py agent CRUD."""

import pytest

from ai_team.exceptions import SchemaValidationError
from ai_team.registry import add_agent, get_agent, list_agents, update_agent


@pytest.fixture
def repo(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / "ai" / "agents").mkdir(parents=True)
    return tmp_path


class TestAddAgent:
    def test_creates_yaml_file(self, repo):
        agent = add_agent(repo, "architect", "System design")
        assert (repo / "ai" / "agents" / "architect.yaml").exists()
        assert agent.name == "architect"

    def test_with_all_fields(self, repo):
        agent = add_agent(
            repo,
            name="backend-dev",
            role="CLI development",
            skills=["design-system", "review-pr"],
            prompt_file="CC_Doc/agents/backend-dev.md",
            memory_scope="read_all,write_architecture",
        )
        assert agent.skills == ["design-system", "review-pr"]
        assert agent.memory_scope == "read_all,write_architecture"

    def test_duplicate_raises_value_error(self, repo):
        add_agent(repo, "architect", "System design")
        with pytest.raises(ValueError, match="already exists"):
            add_agent(repo, "architect", "Different role")

    def test_atomic_write(self, repo):
        # After add, no .tmp file should remain
        add_agent(repo, "architect", "System design")
        assert not (repo / "ai" / "agents" / "architect.tmp").exists()

    def test_creates_agents_dir_if_missing(self, tmp_path):
        (tmp_path / ".git").mkdir()
        # No ai/agents dir — should be created automatically
        agent = add_agent(tmp_path, "architect", "System design")
        assert (tmp_path / "ai" / "agents" / "architect.yaml").exists()
        assert agent.name == "architect"


class TestGetAgent:
    def test_returns_agent(self, repo):
        add_agent(repo, "architect", "System design", skills=["review"])
        agent = get_agent(repo, "architect")
        assert agent.name == "architect"
        assert agent.skills == ["review"]

    def test_raises_key_error_for_missing(self, repo):
        with pytest.raises(KeyError, match="not found"):
            get_agent(repo, "nonexistent")


class TestListAgents:
    def test_empty_when_no_agents(self, repo):
        assert list_agents(repo) == []

    def test_lists_all_agents(self, repo):
        add_agent(repo, "architect", "System design")
        add_agent(repo, "backend-dev", "CLI development")
        agents = list_agents(repo)
        assert len(agents) == 2
        names = [a.name for a in agents]
        assert "architect" in names
        assert "backend-dev" in names

    def test_returns_empty_if_no_ai_dir(self, tmp_path):
        (tmp_path / ".git").mkdir()
        assert list_agents(tmp_path) == []

    def test_sorted_by_name(self, repo):
        add_agent(repo, "zz-agent", "role z")
        add_agent(repo, "aa-agent", "role a")
        agents = list_agents(repo)
        assert agents[0].name == "aa-agent"
        assert agents[1].name == "zz-agent"


class TestUpdateAgent:
    def test_partial_update(self, repo):
        add_agent(repo, "architect", "System design", skills=["review"])
        updated = update_agent(repo, "architect", role="Lead architect")
        assert updated.role == "Lead architect"
        assert updated.skills == ["review"]  # unchanged

    def test_raises_for_missing_agent(self, repo):
        with pytest.raises(KeyError):
            update_agent(repo, "nonexistent", role="new role")


class TestSchemaValidation:
    def test_malformed_yaml_raises_schema_error(self, repo):
        bad_file = repo / "ai" / "agents" / "broken.yaml"
        bad_file.write_text("name: architect\nrole: [unclosed", encoding="utf-8")
        with pytest.raises(SchemaValidationError):
            get_agent(repo, "broken")

    def test_missing_required_field_raises_schema_error(self, repo):
        import yaml
        bad_file = repo / "ai" / "agents" / "bad.yaml"
        bad_file.write_text(yaml.dump({"name": "bad"}), encoding="utf-8")
        with pytest.raises(SchemaValidationError):
            get_agent(repo, "bad")
