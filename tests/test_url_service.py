from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.models.schemas import URLCreate
from app.services import url_service


def test_url_create_accepts_https_url():
    request = URLCreate(original_url="https://example.com/page")

    assert str(request.original_url) == "https://example.com/page"


def test_url_create_rejects_non_http_scheme():
    with pytest.raises(ValidationError):
        URLCreate(original_url="ftp://example.com/file")


def test_url_create_allows_http_in_development(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")

    request = URLCreate(original_url="http://example.com/page")

    assert str(request.original_url) == "http://example.com/page"


def test_url_create_rejects_http_outside_development(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)

    with pytest.raises(ValidationError, match="Only HTTPS URLs"):
        URLCreate(original_url="http://example.com/page")


def test_generate_short_code_has_eight_alphanumeric_characters():
    code = url_service.generate_short_code()

    assert len(code) == 8
    assert code.isalnum()


def test_generate_short_code_uses_requested_length():
    code = url_service.generate_short_code(length=12)

    assert len(code) == 12
    assert code.isalnum()


def test_create_short_url_saves_generated_code(monkeypatch):
    expected_row = ("id", "https://example.com/page", "Ab12Cd34", "created")
    saved_values = []

    monkeypatch.setattr(url_service, "generate_short_code", lambda: "Ab12Cd34")

    def fake_save_url(original_url, short_code):
        saved_values.append((original_url, short_code))
        return expected_row

    monkeypatch.setattr(url_service, "save_url", fake_save_url)

    result = url_service.create_short_url("https://example.com/page")

    assert result == expected_row
    assert saved_values == [("https://example.com/page", "Ab12Cd34")]


def test_create_short_url_retries_a_short_code_collision(monkeypatch):
    class FakeUniqueViolation(Exception):
        def __init__(self, constraint_name):
            self.diag = SimpleNamespace(constraint_name=constraint_name)

    monkeypatch.setattr(url_service, "UniqueViolation", FakeUniqueViolation)
    codes = iter(["duplicate", "unused"])
    monkeypatch.setattr(url_service, "generate_short_code", lambda: next(codes))
    saved_codes = []

    def fake_save_url(original_url, short_code):
        saved_codes.append(short_code)
        if short_code == "duplicate":
            raise FakeUniqueViolation("urls_short_code_key")
        return ("id", original_url, short_code, "created")

    monkeypatch.setattr(url_service, "save_url", fake_save_url)

    result = url_service.create_short_url("https://example.com/page")

    assert saved_codes == ["duplicate", "unused"]
    assert result[2] == "unused"


def test_create_short_url_stops_after_maximum_collisions(monkeypatch):
    class FakeUniqueViolation(Exception):
        def __init__(self):
            self.diag = SimpleNamespace(constraint_name="urls_short_code_key")

    monkeypatch.setattr(url_service, "UniqueViolation", FakeUniqueViolation)
    monkeypatch.setattr(url_service, "generate_short_code", lambda: "duplicate")
    attempts = 0

    def fake_save_url(original_url, short_code):
        nonlocal attempts
        attempts += 1
        raise FakeUniqueViolation()

    monkeypatch.setattr(url_service, "save_url", fake_save_url)

    with pytest.raises(RuntimeError, match="5 attempts"):
        url_service.create_short_url("https://example.com/page")

    assert attempts == url_service.MAX_CODE_ATTEMPTS


def test_create_short_url_reraises_other_unique_constraint_errors(monkeypatch):
    class FakeUniqueViolation(Exception):
        def __init__(self):
            self.diag = SimpleNamespace(constraint_name="some_other_constraint")

    monkeypatch.setattr(url_service, "UniqueViolation", FakeUniqueViolation)
    monkeypatch.setattr(url_service, "generate_short_code", lambda: "Ab12Cd34")

    def fake_save_url(original_url, short_code):
        raise FakeUniqueViolation()

    monkeypatch.setattr(url_service, "save_url", fake_save_url)

    with pytest.raises(FakeUniqueViolation):
        url_service.create_short_url("https://example.com/page")
