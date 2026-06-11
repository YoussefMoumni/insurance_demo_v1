"""Test export endpoints."""
import pytest
from app.models import Product, ProductStatus


def test_export_requires_admin(client, auth_headers):
    """Test exporting products requires admin role."""
    response = client.post(
        "/api/v1/exports",
        json={"productIds": ["prod-001", "prod-002"]},
        headers=auth_headers
    )
    assert response.status_code == 403


def test_export_no_auth(client):
    """Test exporting products requires authentication."""
    response = client.post(
        "/api/v1/exports",
        json={"productIds": ["prod-001", "prod-002"]}
    )
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_export_success(client, admin_headers, db):
    """Test admin can export approved products."""
    # Create approved products
    product1 = Product(
        product_id="prod-001",
        product_name="Product 1",
        status=ProductStatus.APPROVED,
        evidence_count=3
    )
    product2 = Product(
        product_id="prod-002",
        product_name="Product 2",
        status=ProductStatus.APPROVED,
        evidence_count=5
    )
    db.add_all([product1, product2])
    db.commit()
    
    response = client.post(
        "/api/v1/exports",
        json={"productIds": ["prod-001", "prod-002"]},
        headers=admin_headers
    )
    assert response.status_code == 202
    data = response.json()
    assert "jobId" in data
    assert data["productCount"] == 2


def test_export_empty_list(client, admin_headers):
    """Test exporting empty product list."""
    response = client.post(
        "/api/v1/exports",
        json={"productIds": []},
        headers=admin_headers
    )
    assert response.status_code == 202
    data = response.json()
    assert data["productCount"] == 0
