"""Test ingestion endpoints."""
import pytest
from app.models import IngestionRun, IngestionStatus


def test_start_ingestion_requires_admin(client, auth_headers):
    """Test starting ingestion requires admin role."""
    response = client.post(
        "/api/v1/ingestions",
        json={"contextId": "ctx_test123"},
        headers=auth_headers
    )
    assert response.status_code == 403


def test_start_ingestion_no_auth(client):
    """Test starting ingestion requires authentication."""
    response = client.post(
        "/api/v1/ingestions",
        json={"contextId": "ctx_test123"}
    )
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_start_ingestion_success(client, admin_headers, db):
    """Test admin can start ingestion."""
    response = client.post(
        "/api/v1/ingestions",
        json={"contextId": "ctx_test123", "sourceLocator": "s3://bucket/key"},
        headers=admin_headers
    )
    assert response.status_code == 202
    data = response.json()
    assert data["contextId"] == "ctx_test123"
    assert "runId" in data
    assert data["status"] in ["pending", "running", "completed"]


def test_get_ingestion_requires_auth(client):
    """Test getting ingestion status requires authentication."""
    response = client.get("/api/v1/ingestions/run-123")
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_get_ingestion_not_found(client, auth_headers):
    """Test getting non-existent ingestion returns 404."""
    response = client.get("/api/v1/ingestions/nonexistent-run", headers=auth_headers)
    assert response.status_code == 404


def test_get_ingestion_success(client, auth_headers, db):
    """Test getting existing ingestion returns data."""
    # Create test ingestion
    ingestion = IngestionRun(
        run_id="run-test-001",
        context_id="ctx_test123",
        status=IngestionStatus.COMPLETED,
        source_version="v1.0"
    )
    db.add(ingestion)
    db.commit()
    
    response = client.get("/api/v1/ingestions/run-test-001", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["runId"] == "run-test-001"
    assert data["contextId"] == "ctx_test123"
    assert data["status"] == "completed"
