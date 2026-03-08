"""Shared pytest fixtures for AI Team tests."""

import shutil
from pathlib import Path

import pytest


@pytest.fixture
def sample_ai_dir(tmp_path) -> Path:
    """Copy the sample_ai fixture into a tmp_path git repo for testing.

    Returns the repo root (tmp_path), not the ai/ subdirectory.
    """
    fixture_src = Path(__file__).parent / "fixtures" / "sample_ai"
    dest = tmp_path / "ai"
    shutil.copytree(fixture_src, dest)
    (tmp_path / ".git").mkdir()  # fake git root
    return tmp_path
