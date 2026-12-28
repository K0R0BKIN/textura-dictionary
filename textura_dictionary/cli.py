import os

import click
import psycopg

from .generate import generate_article
from .queries import find_word, save_article


@click.group()
def cli() -> None:
    """Manage the Textura dictionary."""


@cli.command()
@click.argument("word")
@click.option("--language", default="en", show_default=True)
def generate(word: str, language: str) -> None:
    """Generate a dictionary article.

    Overwrite the existing article if one exists.
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise click.ClickException("DATABASE_URL is not set.")

    with psycopg.connect(database_url, autocommit=True) as conn:
        target = find_word(conn, word, language)
        if target is None:
            raise click.ClickException(f"Word not found: {word}")

        article = generate_article(target)
        save_article(conn, target.id, article)

    click.echo(f"Generated article for {word}.")
