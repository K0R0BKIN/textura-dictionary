import json
import os
import sqlite3
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import groupby
from operator import itemgetter

import boto3
from botocore.config import Config
from tqdm import tqdm

from .wiktionary import normalize

MAX_WORKERS = 256


def _objects_from_entries(
    conn: sqlite3.Connection,
) -> Iterator[tuple[str, bytes]]:
    rows = conn.execute(
        "SELECT word, data FROM entries ORDER BY word, rowid"
    )

    for word, group in groupby(rows, key=itemgetter(0)):
        entries = [json.loads(data) for _, data in group]

        for entry in entries:
            normalize(entry)

        body = json.dumps(
            entries, ensure_ascii=False, separators=(",", ":")
        ).encode()

        yield f"{word}.json", body


def publish(conn: sqlite3.Connection, client) -> None:
    """Upload one JSON array of normalized entries per exact spelling."""

    def upload(obj: tuple[str, bytes]) -> None:
        key, body = obj
        client.put_object(
            Bucket="wiktionary",
            Key=key,
            Body=body,
            ContentType="application/json",
        )

    total = conn.execute(
        "SELECT COUNT(DISTINCT word) FROM entries"
    ).fetchone()[0]

    with (
        ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor,
        tqdm(
            total=total,
            desc="Publishing",
            unit="obj",
            disable=None,
        ) as progress,
    ):
        results = executor.map(
            upload, _objects_from_entries(conn), buffersize=2 * MAX_WORKERS
        )

        for _ in results:
            progress.update()


def main() -> None:
    client = boto3.client(
        "s3",
        region_name=os.environ["AWS_REGION"],
        endpoint_url=os.environ["AWS_ENDPOINT_URL_S3"],
        config=Config(max_pool_connections=MAX_WORKERS),
    )

    uri = "file:data/interim/wiktionary.sqlite?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        publish(conn, client)


if __name__ == "__main__":
    main()
