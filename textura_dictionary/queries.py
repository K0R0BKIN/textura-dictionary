from dataclasses import asdict

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from .models import Article, Word


def find_word(
    conn: psycopg.Connection, word: str, language: str
) -> Word | None:
    with conn.cursor(row_factory=class_row(Word)) as cur:
        cur.execute(
            "SELECT id, word, language FROM words WHERE word = %s AND language = %s",
            (word, language),
        )
        return cur.fetchone()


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
