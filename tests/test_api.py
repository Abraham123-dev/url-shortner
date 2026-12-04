from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.routes import urls as url_routes


client = TestClient(app, follow_redirects=False)


def test_root_returns_welcome_message():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the URL shortener!"}


def test_local_frontend_origin_can_make_api_request():
    response = client.options(
        "/urls",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_unlisted_origin_is_not_allowed():
    response = client.options(
        "/urls",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_create_url_returns_saved_url_and_short_link(monkeypatch):
    url_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def fake_create_short_url(original_url):
        return (
            url_id,
            original_url,
            "Ab12Cd34",
            created_at,
        )

    monkeypatch.setattr(url_routes, "create_short_url", fake_create_short_url)

    response = client.post(
        "/urls",
        json={"original_url": "https://example.com/page"},
    )

    assert response.status_code == 201
    assert response.json()["id"] == str(url_id)
    assert response.json()["original_url"] == "https://example.com/page"
    assert response.json()["short_code"] == "Ab12Cd34"
    assert response.json()["short_url"] == "http://testserver/Ab12Cd34"


def test_create_url_rejects_invalid_input_without_calling_service(monkeypatch):
    def unexpected_service_call(original_url):
        raise AssertionError("Service should not run for invalid input")

    monkeypatch.setattr(url_routes, "create_short_url", unexpected_service_call)

    response = client.post(
        "/urls",
        json={"original_url": "ftp://example.com/file"},
    )

    assert response.status_code == 422


def test_create_url_rejects_http_outside_development(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")

    def unexpected_service_call(original_url):
        raise AssertionError("Service should not run for HTTP input")

    monkeypatch.setattr(url_routes, "create_short_url", unexpected_service_call)

    response = client.post(
        "/urls",
        json={"original_url": "http://example.com/page"},
    )

    assert response.status_code == 422


def test_redirect_returns_302_to_saved_destination(monkeypatch):
    monkeypatch.setattr(
        url_routes,
        "find_original_url",
        lambda short_code: "https://example.com/page",
    )

    response = client.get("/Ab12Cd34")

    assert response.status_code == 302
    assert response.headers["location"] == "https://example.com/page"


def test_redirect_returns_404_for_unknown_code(monkeypatch):
    monkeypatch.setattr(url_routes, "find_original_url", lambda short_code: None)

    response = client.get("/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail": "Short URL not found"}


def test_redirect_blocks_previously_saved_http_url_outside_development(
    monkeypatch,
):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setattr(
        url_routes,
        "find_original_url",
        lambda short_code: "http://example.com/old-link",
    )

    response = client.get("/Ab12Cd34")

    assert response.status_code == 410
    assert response.json() == {
        "detail": "This short URL no longer points to an HTTPS destination."
    }


def test_create_then_redirect_flow(monkeypatch):
    saved_urls = {}

    def fake_create_short_url(original_url):
        short_code = "Cd34Ef56"
        saved_urls[short_code] = original_url
        return (uuid4(), original_url, short_code, datetime.now(timezone.utc))

    monkeypatch.setattr(url_routes, "create_short_url", fake_create_short_url)
    monkeypatch.setattr(
        url_routes,
        "find_original_url",
        lambda short_code: saved_urls.get(short_code),
    )

    create_response = client.post(
        "/urls",
        json={"original_url": "https://example.com/learn"},
    )
    short_code = create_response.json()["short_code"]
    redirect_response = client.get(f"/{short_code}")

    assert create_response.status_code == 201
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"] == "https://example.com/learn"
