import os

import psycopg


class DatabaseConfigError(Exception):
    """Invalid database configuration."""


def connect() -> psycopg.Connection:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise DatabaseConfigError("DATABASE_URL is not set.")

    return psycopg.connect(database_url, autocommit=True)
