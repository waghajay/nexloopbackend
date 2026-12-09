"""Health endpoint tests."""
from unittest import mock


def test_health_returns_200_and_ok(client, db):
    with mock.patch("apps.core.api.redis_lib.from_url") as mocked:
        mocked.return_value.ping.return_value = True
        resp = client.get("/api/v1/health/")
    
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["redis"] == "ok"
    assert body["version"] == "0.1.0-phase1"


def test_health_reports_db_error(client, db):
    with mock.patch("apps.core.api.connection.ensure_connection", side_effect=Exception("boom")):
        resp = client.get("/api/v1/health/")
    assert resp.status_code == 200
    assert resp.json()["database"] == "error"
    assert resp.json()["status"] == "error"


def test_health_reports_redis_error(client, db):
    with mock.patch("apps.core.api.redis_lib.from_url") as mocked:
        mocked.return_value.ping.side_effect = Exception("boom")
        resp = client.get("/api/v1/health/")
    assert resp.status_code == 200
    assert resp.json()["redis"] == "error"
    assert resp.json()["status"] == "error"


def test_openapi_json_available(client):
    resp = client.get("/api/v1/openapi.json")
    assert resp.status_code == 200
    assert resp.json()["info"]["title"] == "NEXLOOP EduTech API"
    
    
    
def test_swagger_ui_available(client):
    # Ninja's default docs URL has no trailing slash
    resp = client.get("/api/v1/docs")
    assert resp.status_code == 200


def test_openapi_json_available(client):
    resp = client.get("/api/v1/openapi.json")
    assert resp.status_code == 200
    assert resp.json()["info"]["title"] == "NEXLOOP EduTech API"