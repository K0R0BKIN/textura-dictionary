import json
import os
import sqlite3
from contextlib import closing
from itertools import groupby
from operator import itemgetter

import boto3

from .wiktionary import normalize


def publish(conn: sqlite3.Connection, client) -> None:
    """Upload one JSON array of normalized entries per exact spelling."""
    rows = conn.execute(
        "SELECT word, data FROM entries ORDER BY word, rowid"
    )

    for word, group in groupby(rows, key=itemgetter(0)):
        entries = [json.loads(data) for _, data in group]

        for entry in entries:
            normalize(entry)

        client.put_object(
            Bucket="wiktionary",
            Key=f"{word}.json",
            Body=json.dumps(
                entries,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode(),
            ContentType="application/json",
        )


def main() -> None:
    client = boto3.client(
        "s3",
        region_name=os.environ["AWS_REGION"],
        endpoint_url=os.environ["AWS_ENDPOINT_URL_S3"],
    )

    uri = "file:data/interim/wiktionary.sqlite?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        publish(conn, client)


if __name__ == "__main__":
    main()
