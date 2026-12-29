import click

from . import db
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
    try:
        conn = db.connect()
    except db.DatabaseConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    with conn:
        target = find_word(conn, word, language)
        if target is None:
            raise click.ClickException(f"Word not found: {word}")

        article = generate_article(target)
        save_article(conn, target.id, article)

    click.echo(f"Generated article for {word}.")
