"""Performance benchmark: context load must complete in < 2s on 50-entry fixture."""

import time

import pytest

from ai_team.loader import load_context


@pytest.mark.slow
def test_load_context_under_2s(sample_ai_dir):
    """Business rule: load_context() must complete in < 2s with 50 memory entries."""
    start = time.perf_counter()
    ctx = load_context(sample_ai_dir)
    elapsed = time.perf_counter() - start

    assert len(ctx.memory) == 50, f"Expected 50 memory entries, got {len(ctx.memory)}"
    assert elapsed < 2.0, f"Context load took {elapsed:.3f}s — must be < 2s"
