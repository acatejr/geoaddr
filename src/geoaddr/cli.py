"""Command line interface: uv run geoaddr <command>."""

import click
from geoaddr.db import migrate as db_migrate


@click.group()
def cli() -> None:
    """geoaddr command line tools."""


@cli.command()
def hello() -> None:
    """Print "Hello, World!" (example command)."""
    click.echo("Hello, World!")

@cli.command()
def migrate() -> None:
    """Run database migrations."""
    
    click.echo("Running database migrations...")
    db_migrate()

# Entry point named in pyproject.toml: [project.scripts] geoaddr = "geoaddr.cli:main"
main = cli

if __name__ == "__main__":
    main()
