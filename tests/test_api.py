from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from textura_dictionary.api import app


@pytest.mark.parametrize(
    ("row", "status", "body"),
    [
        (None, 404, {"detail": "Article not found"}),
        (
            ("apple", "en", {"entries": [{"headword": "apple"}]}),
            200,
            {"word": "apple", "language": "en", "entries": [{"headword": "apple"}]},
        ),
    ],
)
def test_article_timing(row, status, body):
    with patch("textura_dictionary.api.db.connect") as connect:
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = row
        response = TestClient(app).get("/articles/en/apple")

    assert response.status_code == status
    assert response.json() == body
    metrics = dict(
        metric.split(";dur=") for metric in response.headers["server-timing"].split(", ")
    )
    assert metrics.keys() == {"connect", "query", "app"}
    assert all(float(duration) >= 0 for duration in metrics.values())
