import json
import sqlite3
from contextlib import closing
from unittest.mock import Mock

from textura_dictionary.publish import publish


def test_publish_uploads_normalized_entries_by_exact_spelling():
    entries = [
        {"word": "Polish", "pos": "noun", "lang": "English", "senses": []},
        {"word": "polish", "pos": "verb", "senses": []},
        {"word": "Polish", "pos": "adj", "lang": "English", "senses": []},
        {"word": "café", "senses": []},
        {"word": "and/or", "senses": []},
    ]
    client = Mock(spec_set=["put_object"])

    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE entries (word TEXT, data TEXT)")
        conn.executemany(
            "INSERT INTO entries (word, data) VALUES (?, ?)",
            [(entry["word"], json.dumps(entry)) for entry in entries],
        )

        publish(conn, client)

    uploads = client.put_object.call_args_list
    assert len(uploads) == 4

    objects = {}
    for upload in uploads:
        params = upload.kwargs
        assert params["Bucket"] == "wiktionary"
        assert params["ContentType"] == "application/json"
        objects[params["Key"]] = json.loads(params["Body"].decode("utf-8"))

    assert objects == {
        "Polish.json": [
            {"word": "Polish", "pos": "noun", "senses": []},
            {"word": "Polish", "pos": "adj", "senses": []},
        ],
        "polish.json": [{"word": "polish", "pos": "verb", "senses": []}],
        "café.json": [{"word": "café", "senses": []}],
        "and/or.json": [{"word": "and/or", "senses": []}],
    }
