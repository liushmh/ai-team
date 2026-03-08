"""Smoke tests for CLI commands using Click test runner."""

from click.testing import CliRunner

from ai_team.cli import cli


def test_cli_help():
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "agent" in result.output
    assert "memory" in result.output


def test_cli_version():
    result = CliRunner().invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_agent_help():
    result = CliRunner().invoke(cli, ["agent", "--help"])
    assert result.exit_code == 0
    assert "add" in result.output


def test_memory_help():
    result = CliRunner().invoke(cli, ["memory", "--help"])
    assert result.exit_code == 0
    assert "add" in result.output


def test_init_in_git_repo(tmp_path):
    (tmp_path / ".git").mkdir()
    result = CliRunner().invoke(cli, ["init"], catch_exceptions=False)
    assert result.exit_code == 0
    assert "ai/" in result.output


def test_load_in_git_repo(tmp_path):
    (tmp_path / ".git").mkdir()
    result = CliRunner().invoke(cli, ["load"], catch_exceptions=False)
    assert result.exit_code == 0
    assert "Agents:" in result.output


def test_load_json_flag(tmp_path):
    (tmp_path / ".git").mkdir()
    result = CliRunner().invoke(cli, ["load", "--json"], catch_exceptions=False)
    assert result.exit_code == 0
    import json
    data = json.loads(result.output)
    assert "agents" in data


def test_agent_add_and_list(tmp_path):
    (tmp_path / ".git").mkdir()
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        # Need to run from inside the git repo
        pass
    # Use sample_ai_dir approach via env
    from pathlib import Path
    (tmp_path / "ai" / "agents").mkdir(parents=True)
    import os
    orig = os.getcwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["agent", "add", "--name", "architect", "--role", "Design"])
        assert result.exit_code == 0
        assert "architect" in result.output

        result = runner.invoke(cli, ["agent", "list"])
        assert result.exit_code == 0
        assert "architect" in result.output

        result = runner.invoke(cli, ["agent", "get", "architect"])
        assert result.exit_code == 0
        assert "Design" in result.output
    finally:
        os.chdir(orig)


def test_memory_add_and_list(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / "ai" / "memory" / "long-term").mkdir(parents=True)
    import os
    orig = os.getcwd()
    os.chdir(tmp_path)
    runner = CliRunner()
    try:
        result = runner.invoke(cli, [
            "memory", "add",
            "--type", "decision",
            "--agent", "architect",
            "--content", "Use RS256 for JWT",
            "--tags", "auth,jwt",
        ])
        assert result.exit_code == 0

        result = runner.invoke(cli, ["memory", "list"])
        assert result.exit_code == 0
        assert "decision" in result.output
    finally:
        os.chdir(orig)
