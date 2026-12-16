import pytest

from app.core import config
from app.core.config import DEFAULT_SECRET_KEY, ensure_secret_key_is_safe, settings


def test_default_secret_key_is_rejected_when_https_is_enforced(monkeypatch):
    monkeypatch.setattr(settings, "ENFORCE_HTTPS", True)
    monkeypatch.setattr(settings, "SECRET_KEY", DEFAULT_SECRET_KEY)

    with pytest.raises(RuntimeError):
        ensure_secret_key_is_safe()


def test_default_secret_key_is_tolerated_in_local_development(monkeypatch):
    monkeypatch.setattr(settings, "ENFORCE_HTTPS", False)
    monkeypatch.setattr(settings, "SECRET_KEY", DEFAULT_SECRET_KEY)

    ensure_secret_key_is_safe()


def test_custom_secret_key_is_accepted_when_https_is_enforced(monkeypatch):
    monkeypatch.setattr(settings, "ENFORCE_HTTPS", True)
    monkeypatch.setattr(settings, "SECRET_KEY", "a-long-random-value-for-the-test")

    ensure_secret_key_is_safe()
    assert config.settings is settings
