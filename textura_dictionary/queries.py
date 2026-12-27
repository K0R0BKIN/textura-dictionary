import psycopg
from psycopg.rows import class_row

from .models import Word


def find_word(
    conn: psycopg.Connection, word: str, language: str
) -> Word | None:
    with conn.cursor(row_factory=class_row(Word)) as cur:
        cur.execute(
            "SELECT id, word, language FROM words WHERE word = %s AND language = %s",
            (word, language),
        )
        return cur.fetchone()
