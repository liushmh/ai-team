"""AI Team CLI — entry point for all ai-team commands."""

import sys

import click

from ai_team import __version__
from ai_team.exceptions import ContextLoadError, SchemaValidationError
from ai_team.loader import find_repo_root, init_ai_directory, load_context
from ai_team.memory import add as memory_add
from ai_team.memory import archive as memory_archive
from ai_team.memory import list_entries as memory_list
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
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    ctx = load_context(repo_root)

    if as_json:
        click.echo(ctx.model_dump_json(indent=2))
    else:
        click.echo(f"Repository: {repo_root}")
        click.echo(f"Agents:     {len(ctx.agents)}")
        click.echo(f"Memory:     {len(ctx.memory)} active entries")
        click.echo(f"Docs:       requirements, architecture, api-design, db-schema, coding-standards")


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


@memory_group.command("add")
@click.option("--type", "entry_type", required=True,
              type=click.Choice(["decision", "bug", "incident", "lesson", "pattern"]),
              help="Memory entry type")
@click.option("--agent", required=True, help="Agent name writing this memory")
@click.option("--content", required=True, help="Memory content (Markdown)")
@click.option("--tags", default="", help="Comma-separated tags")
def memory_add_cmd(entry_type: str, agent: str, content: str, tags: str) -> None:
    """Add a new long-term memory entry."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    entry = memory_add(repo_root, entry_type, agent, content, tag_list)
    click.echo(f"✓ Memory entry added [{entry.type}] by {entry.agent}")


@memory_group.command("list")
@click.option("--type", "entry_type", default=None,
              type=click.Choice(["decision", "bug", "incident", "lesson", "pattern"]),
              help="Filter by type")
@click.option("--tag", default=None, help="Filter by tag")
def memory_list_cmd(entry_type: str | None, tag: str | None) -> None:
    """List non-archived memory entries."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    entries = memory_list(repo_root, type=entry_type, tag=tag)
    if not entries:
        click.echo("No memory entries found.")
        return
    for entry in entries:
        tags_str = f" [{', '.join(entry.tags)}]" if entry.tags else ""
        click.echo(f"  [{entry.type}] {entry.agent}{tags_str}")
        preview = entry.content[:80].replace("\n", " ")
        click.echo(f"    {preview}")


@memory_group.command("archive")
@click.argument("slug")
def memory_archive_cmd(slug: str) -> None:
    """Archive a memory entry (sets archived=true, file is kept)."""
    try:
        repo_root = find_repo_root()
    except ContextLoadError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    try:
        memory_archive(repo_root, slug)
        click.echo(f"✓ Memory entry '{slug}' archived.")
    except KeyError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
