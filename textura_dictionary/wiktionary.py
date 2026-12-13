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


def normalize(entry: dict[str, Any]) -> None:
    """Normalize a Wiktionary entry in place."""
    entry.pop("lang", None)
    entry.pop("lang_code", None)
    entry.pop("translations", None)
    entry.pop("categories", None)
    entry.pop("etymology_links", None)

    for form in entry.get("forms", []):
        form.pop("links", None)

    for sense in entry["senses"]:
        sense.pop("categories", None)
        sense.pop("links", None)
        for example in sense.get("examples", []):
            example.pop("bold_text_offsets", None)
            example.pop("bold_roman_offsets", None)
            example.pop("bold_translation_offsets", None)
            example.pop("bold_literal_offsets", None)
