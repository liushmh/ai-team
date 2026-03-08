"""AI Team CLI — entry point for all ai-team commands."""

import sys

import click

from ai_team import __version__
from ai_team.exceptions import ContextLoadError
from ai_team.loader import find_repo_root, init_ai_directory


@click.group()
@click.version_option(__version__, prog_name="ai-team")
def cli() -> None:
    """AI Team Shared Context System.

    Manage shared project context for AI agent teams.
    """


@cli.command("init")
@click.option("--path", default=".", help="Target directory (default: current directory)")
def init_cmd(path: str) -> None:
    """Initialize the ai/ directory scaffold in a repository."""
    try:
        repo_root = find_repo_root(start=None)
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    results = init_ai_directory(repo_root)
    created = [p for p, was_created in results.items() if was_created]
    skipped = [p for p, was_created in results.items() if not was_created]

    if created:
        click.echo(f"✓ Initialized ai/ in {repo_root}")
        for p in sorted(created):
            click.echo(f"  created: {p}")
    if skipped:
        click.echo("  skipped (already exist):")
        for p in sorted(skipped):
            click.echo(f"    {p}")


@cli.command("load")
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON")
def load_cmd(as_json: bool) -> None:
    """Load full project context and output to stdout."""
    click.echo("Not yet implemented — coming in #6")


@cli.group("agent")
def agent_group() -> None:
    """Manage AI agents registered in this repository."""


@cli.group("memory")
def memory_group() -> None:
    """Manage long-term memory entries."""


if __name__ == "__main__":
    cli()
