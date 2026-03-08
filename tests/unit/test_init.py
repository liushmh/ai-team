"""Unit tests for ai-team init and find_repo_root."""

import pytest

from ai_team.exceptions import ContextLoadError
from ai_team.loader import find_repo_root, init_ai_directory


class TestFindRepoRoot:
    def test_finds_real_repo_root(self, tmp_path):
        # Create a fake .git directory
        (tmp_path / ".git").mkdir()
        subdir = tmp_path / "src" / "deep"
        subdir.mkdir(parents=True)
        assert find_repo_root(start=subdir) == tmp_path

    def test_finds_git_file(self, tmp_path):
        # .git as a file (worktree/submodule case)
        (tmp_path / ".git").write_text("gitdir: ../.git/worktrees/foo")
        subdir = tmp_path / "nested"
        subdir.mkdir()
        assert find_repo_root(start=subdir) == tmp_path

    def test_raises_when_no_git(self, tmp_path):
        with pytest.raises(ContextLoadError, match="No Git repository found"):
            find_repo_root(start=tmp_path)

    def test_finds_root_from_self(self, tmp_path):
        (tmp_path / ".git").mkdir()
        assert find_repo_root(start=tmp_path) == tmp_path


class TestInitAiDirectory:
    def test_creates_all_scaffold_files(self, tmp_path):
        (tmp_path / ".git").mkdir()
        results = init_ai_directory(tmp_path)

        expected_files = {
            "ai/requirements.md",
            "ai/architecture.md",
            "ai/api-design.md",
            "ai/db-schema.md",
            "ai/coding-standards.md",
        }
        assert set(results.keys()) == expected_files
        assert all(created for created in results.values())

    def test_creates_all_scaffold_dirs(self, tmp_path):
        (tmp_path / ".git").mkdir()
        init_ai_directory(tmp_path)

        assert (tmp_path / "ai" / "agents").is_dir()
        assert (tmp_path / "ai" / "skills").is_dir()
        assert (tmp_path / "ai" / "memory" / "long-term").is_dir()
        assert (tmp_path / "ai" / "memory" / "short-term").is_dir()

    def test_files_have_placeholder_content(self, tmp_path):
        (tmp_path / ".git").mkdir()
        init_ai_directory(tmp_path)

        content = (tmp_path / "ai" / "requirements.md").read_text()
        assert content.startswith("# Requirements")

    def test_idempotent_does_not_overwrite(self, tmp_path):
        (tmp_path / ".git").mkdir()
        init_ai_directory(tmp_path)

        # Modify a file, run init again — should not overwrite
        req_file = tmp_path / "ai" / "requirements.md"
        req_file.write_text("# My Custom Requirements\n")
        results = init_ai_directory(tmp_path)

        assert results["ai/requirements.md"] is False  # skipped
        assert req_file.read_text() == "# My Custom Requirements\n"

    def test_idempotent_partial_scaffold(self, tmp_path):
        (tmp_path / ".git").mkdir()
        # Pre-create some dirs and files
        (tmp_path / "ai").mkdir()
        (tmp_path / "ai" / "requirements.md").write_text("existing")

        results = init_ai_directory(tmp_path)
        assert results["ai/requirements.md"] is False  # skipped
        # Other files created
        assert results["ai/architecture.md"] is True
