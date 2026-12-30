import logging
import time

import pytest
from conftest import SECRET, SITE, signature
from pydantic import ValidationError

from app.settings import Settings


def test_health_answers_without_a_signature_or_database(make_client):
    response = make_client(signed=False).get("/healthz")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


@pytest.mark.parametrize("path", ["/", "/api/v1/nothing", "/docs", "/openapi.json"])
def test_unknown_address_is_problem_details(make_client, path):
    response = make_client().get(path)
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["status"] == 404
    assert len(response.json()["traceId"]) == 16


@pytest.mark.parametrize("path", ["/healthz", "/api/v1/nothing", "/api/v1/status"])
def test_every_answer_has_security_headers(make_client, path):
    headers = make_client().get(path).headers
    assert headers["cache-control"] == "no-store"
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in headers["content-security-policy"]
    assert "max-age=" in headers["strict-transport-security"]


@pytest.mark.parametrize(
    "token",
    [
        None,
        "",
        "not-a-token",
        signature(secret="another-secret-that-is-long-enough"),
        signature(exp=int(time.time()) - 1),
        signature(netlify_id="another-site"),
        signature(iss="someone-else"),
        signature(exp=None),
    ],
    ids=[
        "missing",
        "empty",
        "garbage",
        "wrong-secret",
        "expired",
        "wrong-site",
        "issuer",
        "no-exp",
    ],
)
def test_requests_that_skip_netlify_are_refused(make_client, token):
    client = make_client(signed=False)
    response = client.get("/api/v1/status", headers={"x-nf-sign": token} if token else {})
    assert response.status_code == 403
    assert response.headers["content-type"] == "application/problem+json"


def test_unsigned_token_format_is_refused(make_client):
    header, body, _ = signature().split(".")
    none_header = "eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0"
    client = make_client(signed=False)
    for token in (f"{none_header}.{body}.", f"{header}.{body}."):
        assert client.get("/api/v1/status", headers={"x-nf-sign": token}).status_code == 403


@pytest.mark.parametrize(
    "bad",
    [
        {"netlify_signing_secret": None},
        {"netlify_site_id": None},
        {"netlify_signing_secret": "short"},
    ],
)
def test_production_will_not_start_unprotected(bad):
    with pytest.raises(ValidationError):
        Settings(**{"netlify_signing_secret": SECRET, "netlify_site_id": SITE, **bad})


def test_too_many_requests_from_one_visitor(make_client):
    client = make_client(requests_per_minute=3)
    busy, calm = ({"x-nf-client-connection-ip": ip} for ip in ("192.0.2.1", "192.0.2.2"))
    codes = [client.get("/api/v1/nothing", headers=busy).status_code for _ in range(4)]
    assert codes == [404, 404, 404, 429]
    assert client.get("/api/v1/nothing", headers=calm).status_code == 404
    assert client.get("/api/v1/nothing", headers=busy).headers["retry-after"] == "60"


def test_unexpected_errors_hide_the_reason_everywhere(make_client, caplog):
    client = make_client()

    @client.app.post("/api/v1/broken")
    async def broken(body: dict) -> None:
        raise RuntimeError("secret figure 5.16")

    with caplog.at_level(logging.DEBUG):
        response = client.post("/api/v1/broken", json={})
    assert response.status_code == 500
    assert response.headers["x-frame-options"] == "DENY"
    assert "5.16" not in response.text
    assert response.json()["traceId"] in caplog.text
    assert "5.16" not in caplog.text

    assert client.post("/api/v1/broken", content=b"x" * 1_000_001).status_code == 413
    invalid = client.post("/api/v1/broken", json="private words")
    assert invalid.status_code == 422
    assert invalid.json()["errors"][0]["field"] == ["body"]
    assert "private words" not in invalid.text
