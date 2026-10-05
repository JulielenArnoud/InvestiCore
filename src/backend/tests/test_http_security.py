from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.http_security import configure_http_security


def _app(enforce_https: bool) -> FastAPI:
    application = FastAPI()
    configure_http_security(application, enforce_https)

    @application.get("/ping")
    def ping():
        return {"ok": True}

    return application


def test_http_is_redirected_to_https_when_enforced():
    client = TestClient(_app(True), base_url="http://testserver")
    response = client.get("/ping", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"].startswith("https://")


def test_https_request_gets_hsts_header_when_enforced():
    client = TestClient(_app(True), base_url="https://testserver")
    response = client.get("/ping")

    assert response.status_code == 200
    assert "max-age" in response.headers["strict-transport-security"]
    assert response.headers["x-content-type-options"] == "nosniff"


def test_http_is_allowed_in_local_development():
    client = TestClient(_app(False), base_url="http://testserver")
    response = client.get("/ping", follow_redirects=False)

    assert response.status_code == 200
    assert "strict-transport-security" not in response.headers
    assert response.headers["x-content-type-options"] == "nosniff"
