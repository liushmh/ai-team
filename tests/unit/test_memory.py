"""Unit tests for memory.py — long-term memory (append-only)."""

import pytest

from ai_team.exceptions import SchemaValidationError
from ai_team.memory import add, archive, delete, get, list_entries


@pytest.fixture
def repo(tmp_path):
    (tmp_path / ".git").mkdir()
    return tmp_path


class TestAdd:
    def test_creates_md_file(self, repo):
        entry = add(repo, "decision", "architect", "Use RS256 for JWT")
        mem_dir = repo / "ai" / "memory" / "long-term"
        files = list(mem_dir.glob("*.md"))
        assert len(files) == 1
        assert entry.type == "decision"
        assert entry.agent == "architect"
        assert entry.archived is False

    def test_with_tags(self, repo):
        entry = add(repo, "bug", "qa", "Found null pointer", tags=["auth", "jwt"])
        assert entry.tags == ["auth", "jwt"]

    def test_no_tmp_file_remains(self, repo):
        add(repo, "decision", "architect", "test")
        mem_dir = repo / "ai" / "memory" / "long-term"
        assert not any(mem_dir.glob("*.tmp"))

    def test_creates_memory_dir_if_missing(self, tmp_path):
        (tmp_path / ".git").mkdir()
        entry = add(tmp_path, "lesson", "qa", "Always test edge cases")
        assert entry.content == "Always test edge cases"

    def test_multiple_adds_create_separate_files(self, repo):
        add(repo, "decision", "architect", "First decision")
        add(repo, "decision", "architect", "Second decision")
        mem_dir = repo / "ai" / "memory" / "long-term"
        assert len(list(mem_dir.glob("*.md"))) == 2


class TestGet:
    def test_returns_entry_by_slug(self, repo):
        add(repo, "decision", "architect", "content")
        mem_dir = repo / "ai" / "memory" / "long-term"
        slug = list(mem_dir.glob("*.md"))[0].stem
        entry = get(repo, slug)
        assert entry.type == "decision"

    def test_raises_key_error_for_missing(self, repo):
        with pytest.raises(KeyError, match="not found"):
            get(repo, "nonexistent-slug")


class TestListEntries:
    def test_returns_non_archived(self, repo):
        add(repo, "decision", "architect", "active")
        entries = list_entries(repo)
        assert len(entries) == 1

    def test_excludes_archived(self, repo):
        add(repo, "decision", "architect", "active")
        add(repo, "bug", "qa", "bug entry")
        # Archive all bug entries
        mem_dir = repo / "ai" / "memory" / "long-term"
        bug_slugs = [f.stem for f in sorted(mem_dir.glob("*-bug-*.md"))]
        for slug in bug_slugs:
            archive(repo, slug)

        entries = list_entries(repo)
        assert len(entries) == 1
        assert entries[0].type == "decision"

    def test_filter_by_type(self, repo):
        add(repo, "decision", "architect", "a decision")
        add(repo, "bug", "qa", "a bug")
        entries = list_entries(repo, type="decision")
        assert len(entries) == 1
        assert entries[0].type == "decision"

    def test_filter_by_tag(self, repo):
        add(repo, "decision", "architect", "tagged", tags=["auth"])
        add(repo, "lesson", "qa", "untagged")
        entries = list_entries(repo, tag="auth")
        assert len(entries) == 1
        assert entries[0].tags == ["auth"]

    def test_empty_when_no_memory_dir(self, repo):
        assert list_entries(repo) == []


class TestArchive:
    def test_sets_archived_true(self, repo):
        add(repo, "decision", "architect", "to archive")
        mem_dir = repo / "ai" / "memory" / "long-term"
        slug = list(mem_dir.glob("*.md"))[0].stem

        archive(repo, slug)
        entry = get(repo, slug)
        assert entry.archived is True

    def test_file_still_exists_after_archive(self, repo):
        add(repo, "decision", "architect", "to archive")
        mem_dir = repo / "ai" / "memory" / "long-term"
        slug = list(mem_dir.glob("*.md"))[0].stem
        archive(repo, slug)
        assert (mem_dir / f"{slug}.md").exists()

    def test_raises_for_missing_slug(self, repo):
        with pytest.raises(KeyError):
            archive(repo, "nonexistent")


class TestDelete:
    def test_memory_no_delete(self, repo):
        """Business rule: memory.delete() must raise NotImplementedError."""
        with pytest.raises(NotImplementedError, match="append-only"):
            delete(repo, "any-slug")


class TestSchemaValidation:
    def test_malformed_frontmatter_raises_schema_error(self, repo):
        mem_dir = repo / "ai" / "memory" / "long-term"
        mem_dir.mkdir(parents=True)
        bad = mem_dir / "2026-01-01-bad-entry-abc123.md"
        bad.write_text("---\ntype: [unclosed\n---\ncontent", encoding="utf-8")
        with pytest.raises(SchemaValidationError):
            get(repo, "2026-01-01-bad-entry-abc123")
