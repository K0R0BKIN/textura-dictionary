from time import perf_counter

from fastapi import FastAPI, HTTPException, Request, Response
from starlette.middleware.base import RequestResponseEndpoint

from . import db
from .models import Article
from .queries import find_article

app = FastAPI(title="Textura Dictionary API")


@app.middleware("http")
async def server_timing(request: Request, call_next: RequestResponseEndpoint) -> Response:
    start = perf_counter()
    response = await call_next(request)
    elapsed = (perf_counter() - start) * 1000
    metrics = response.headers.getlist("Server-Timing")
    metrics.append(f"app;dur={elapsed:.2f}")
    response.headers["Server-Timing"] = ", ".join(metrics)
    return response


@app.get(
    "/articles/{language}/{word}",
    responses={404: {"description": "Article not found"}},
)
def get_article(language: str, word: str, response: Response) -> Article:
    start = perf_counter()
    with db.connect() as conn:
        connected = perf_counter()
        article = find_article(conn, word, language)
        finished = perf_counter()

    timing = (
        f"connect;dur={(connected - start) * 1000:.2f}, "
        f"query;dur={(finished - connected) * 1000:.2f}"
    )
    if article is None:
        raise HTTPException(
            status_code=404, detail="Article not found", headers={"Server-Timing": timing}
        )
    response.headers["Server-Timing"] = timing
    return article
