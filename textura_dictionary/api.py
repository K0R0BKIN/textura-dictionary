from collections.abc import Iterator
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException

from . import db
from .models import Article
from .queries import find_article

app = FastAPI(title="Textura Dictionary API")


def get_connection() -> Iterator[psycopg.Connection]:
    with db.connect() as conn:
        yield conn


@app.get(
    "/articles/{language}/{word}",
    responses={404: {"description": "Article not found"}},
)
def get_article(
    language: str,
    word: str,
    conn: Annotated[psycopg.Connection, Depends(get_connection)],
) -> Article:
    article = find_article(conn, word, language)
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    return article
