from dataclasses import asdict

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from .models import Article, Entry, Word


def find_word(
    conn: psycopg.Connection, word: str, language: str
) -> Word | None:
    with conn.cursor(row_factory=class_row(Word)) as cur:
        cur.execute(
            "SELECT id, word, language FROM words WHERE word = %s AND language = %s",
            (word, language),
        )
        return cur.fetchone()


def find_article(
    conn: psycopg.Connection, word: str, language: str
) -> Article | None:
    row = conn.execute(
        """
        SELECT w.word, w.language, a.data
        FROM words AS w
        JOIN articles AS a ON a.word_id = w.id
        WHERE w.word = %s AND w.language = %s
        """,
        (word, language),
    ).fetchone()

    if row is None:
        return None

    word, language, data = row
    return Article(
        word=word,
        language=language,
        entries=[Entry(**entry) for entry in data["entries"]],
    )


def save_article(
    conn: psycopg.Connection, word_id: int, article: Article
) -> None:
    data = {"entries": [asdict(entry) for entry in article.entries]}

    conn.execute(
        """
        INSERT INTO articles (word_id, data)
        VALUES (%s, %s)
        ON CONFLICT (word_id) DO UPDATE
        SET data = EXCLUDED.data
        """,
        (word_id, Jsonb(data)),
    )
