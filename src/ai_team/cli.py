"""AI Team CLI — entry point for all ai-team commands."""

import sys

import click

from ai_team import __version__
from ai_team.exceptions import ContextLoadError, SchemaValidationError
from ai_team.loader import find_repo_root, init_ai_directory
from ai_team.registry import add_agent, get_agent, list_agents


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


@agent_group.command("add")
@click.option("--name", required=True, help="Agent name (unique identifier)")
@click.option("--role", required=True, help="Agent role description")
@click.option("--skills", default="", help="Comma-separated skill names")
@click.option("--prompt-file", default="", help="Path to agent prompt file")
@click.option("--memory-scope", default="", help="Memory access scope")
def agent_add(name: str, role: str, skills: str, prompt_file: str, memory_scope: str) -> None:
    """Register a new AI agent."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    skill_list = [s.strip() for s in skills.split(",") if s.strip()]
    try:
        agent = add_agent(repo_root, name, role, skill_list, prompt_file, memory_scope)
        click.echo(f"✓ Agent '{agent.name}' registered.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except SchemaValidationError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@agent_group.command("list")
def agent_list() -> None:
    """List all registered AI agents."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    agents = list_agents(repo_root)
    if not agents:
        click.echo("No agents registered. Use 'ai-team agent add' to register one.")
        return
    for agent in agents:
        skills_str = ", ".join(agent.skills) if agent.skills else "—"
        click.echo(f"  {agent.name:<20} {agent.role}")
        click.echo(f"    skills: {skills_str}")
        click.echo(f"    scope:  {agent.memory_scope or '—'}")


@agent_group.command("get")
@click.argument("name")
def agent_get(name: str) -> None:
    """Show details for a registered agent."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    try:
        agent = get_agent(repo_root, name)
    except KeyError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    click.echo(f"Name:         {agent.name}")
    click.echo(f"Role:         {agent.role}")
    click.echo(f"Skills:       {', '.join(agent.skills) or '—'}")
    click.echo(f"Prompt file:  {agent.prompt_file or '—'}")
    click.echo(f"Memory scope: {agent.memory_scope or '—'}")
    click.echo(f"Created:      {agent.created_at}")


@cli.group("memory")
def memory_group() -> None:
    """Manage long-term memory entries."""


if __name__ == "__main__":
    cli()
