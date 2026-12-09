"""JWT authentication class integrating Simple JWT with Django Ninja.

IMPORTANT: DRF's authentication classes do not work with Ninja. This class is
implemented and tested explicitly (see tests/test_jwt.py) per the master prompt.
"""
from __future__ import annotations

from typing import Any

from django.contrib.auth import get_user_model
from ninja.security import HttpBearer
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

User = get_user_model()


class JWTAuth(HttpBearer):
    """Validate a Simple JWT access token from the Authorization header.

    On success returns the authenticated User instance (Django Ninja attaches
    it to request.auth). On failure returns None → Ninja responds 401.
    """

    def authenticate(self, request, token: str) -> Any | None:
        try:
            validated = AccessToken(token)
            user_id = validated["user_id"]
        except (TokenError, KeyError):
            return None

        try:
            user = User.objects.get(pk=user_id, is_active=True)
        except User.DoesNotExist:
            return None

        return user