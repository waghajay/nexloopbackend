"""Core API router: health check + JWT whoami probe."""
from __future__ import annotations

from django.db import connection
from django.http import HttpRequest
from ninja import Router

import redis as redis_lib

from config import settings as _unused  # noqa: F401  (ensures settings loaded)
from django.conf import settings

router = Router(tags=["core"])


@router.get("/health/", auth=None)
def health(request: HttpRequest):
    """Liveness + readiness probe.

    Checks the PostgreSQL connection and the Redis broker. Returns HTTP 200
    with per-dependency status. Never raises on dependency failure — the
    status field carries the result so orchestrators can react.
    """
    db_status = "ok"
    try:
        connection.ensure_connection()
        with connection.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
    except Exception:
        db_status = "error"

    redis_status = "ok"
    try:
        client = redis_lib.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        client.ping()
    except Exception:
        redis_status = "error"

    overall = "ok" if db_status == "ok" and redis_status == "ok" else "error"
    return {
        "status": overall,
        "database": db_status,
        "redis": redis_status,
        "version": "0.1.0-phase1",
    }


@router.get("/auth/whoami/")
def whoami(request: HttpRequest):
    """Protected probe used by JWT integration tests.

    Requires a valid Bearer access token. Returns the authenticated user's
    id and email so tests can assert identity round-tripping.
    """
    user = request.auth
    return {"id": user.pk, "email": user.email or user.username}