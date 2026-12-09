"""Phase 1 environment sanity tests."""
import os

import django
import pytest
from django.conf import settings


def test_django_settings_configured():
    assert settings.configured is True


def test_django_version_is_5():
    major = int(django.get_version().split(".")[0])
    assert major == 5


def test_uses_postgresql():
    assert settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"


def test_secret_key_present():
    assert settings.SECRET_KEY


def test_jwt_lifetimes():
    assert settings.SIMPLE_JWT["ALGORITHM"] == "HS256"
    assert settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds() == 30 * 60
    assert settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds() == 7 * 24 * 3600


def test_frontend_url_placeholder():
    assert settings.FRONTEND_URL == os.environ.get(
        "FRONTEND_URL", "http://localhost:3000"
    )


def test_celery_configured():
    assert settings.CELERY_BROKER_URL
    assert settings.CELERY_RESULT_BACKEND