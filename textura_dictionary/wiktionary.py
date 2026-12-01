import json
import sqlite3
from typing import Any


def lookup(
    conn: sqlite3.Connection, word: str
) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT data FROM entries WHERE word = ?",
        (word,),
    )
    return [json.loads(data) for (data,) in rows]
