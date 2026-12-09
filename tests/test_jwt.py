"""JWT integration tests (Django Ninja + Simple JWT)."""
from datetime import timedelta

from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


def _auth_header(token: str) -> dict:
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


def test_valid_token_authenticates(client, user, access_token):
    resp = client.get("/api/v1/auth/whoami/", **_auth_header(access_token))
    assert resp.status_code == 200
    assert resp.json()["email"] == user.email


def test_missing_header_returns_401(client, db):
    resp = client.get("/api/v1/auth/whoami/")
    assert resp.status_code == 401


def test_malformed_token_returns_401(client, db):
    resp = client.get("/api/v1/auth/whoami/", **_auth_header("not-a-jwt"))
    assert resp.status_code == 401


def test_expired_token_returns_401(client, user):
    token = AccessToken.for_user(user)
    token.set_exp(lifetime=timedelta(seconds=-1))
    resp = client.get("/api/v1/auth/whoami/", **_auth_header(str(token)))
    assert resp.status_code == 401


def test_inactive_user_token_returns_401(client, user):
    token = AccessToken.for_user(user)
    user.is_active = False
    user.save(update_fields=["is_active"])
    resp = client.get("/api/v1/auth/whoami/", **_auth_header(str(token)))
    assert resp.status_code == 401


def test_refresh_produces_new_access_token(user, refresh_token):
    refresh = RefreshToken(refresh_token)
    new_access = refresh.access_token
    assert AccessToken(str(new_access))["user_id"] == str(user.pk)