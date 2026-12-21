import json
import sqlite3
from contextlib import closing, contextmanager
from threading import Barrier
from unittest.mock import Mock

import pytest

from textura_dictionary.publish import publish


@contextmanager
def entries_db(entries):
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE entries (word TEXT, data TEXT)")
        conn.executemany(
            "INSERT INTO entries (word, data) VALUES (?, ?)",
            ((entry["word"], json.dumps(entry)) for entry in entries),
        )
        yield conn


def test_publish_uploads_normalized_entries_by_exact_spelling():
    entries = [
        {"word": "Polish", "pos": "noun", "lang": "English", "senses": []},
        {"word": "polish", "pos": "verb", "senses": []},
        {"word": "Polish", "pos": "adj", "lang": "English", "senses": []},
        {"word": "café", "senses": []},
        {"word": "and/or", "senses": []},
    ]
    client = Mock(spec_set=["put_object"])

    with entries_db(entries) as conn:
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


def test_publish_propagates_upload_errors():
    def put_object(**kwargs):
        if kwargs["Key"] == "word-099.json":
            raise RuntimeError("Upload failed")

    entries = [{"word": f"word-{i:03}", "senses": []} for i in range(100)]
    client = Mock(spec_set=["put_object"])
    client.put_object.side_effect = put_object

    with entries_db(entries) as conn:
        with pytest.raises(RuntimeError, match="Upload failed"):
            publish(conn, client)


def test_publish_uploads_objects_concurrently():
    barrier = Barrier(2, timeout=2)

    def put_object(**kwargs):
        barrier.wait()

    entries = [{"word": word, "senses": []} for word in ("apple", "bank")]
    client = Mock(spec_set=["put_object"])
    client.put_object.side_effect = put_object

    with entries_db(entries) as conn:
        publish(conn, client)

    assert client.put_object.call_count == 2
