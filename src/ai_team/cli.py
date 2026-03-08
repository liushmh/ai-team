"""AI Team CLI — entry point for all ai-team commands."""

import click

from ai_team import __version__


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
    click.echo("Not yet implemented — coming in #3")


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
