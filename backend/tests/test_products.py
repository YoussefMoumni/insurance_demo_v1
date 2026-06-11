"""Test product endpoints."""
import pytest
from app.models import Product, ProductStatus


def test_list_products_empty(client, auth_headers):
    """Test listing products returns empty list when none exist."""
    response = client.get("/api/v1/products", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []


def test_list_products_requires_auth(client):
    """Test listing products requires authentication."""
    response = client.get("/api/v1/products")
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_list_products_with_data(client, auth_headers, db):
    """Test listing products returns existing products."""
    # Create test products
    product1 = Product(
        product_id="prod-001",
        product_name="Assurance Auto",
        status=ProductStatus.EXTRACTED,
        evidence_count=3,
        source_version="v1.0"
    )
    product2 = Product(
        product_id="prod-002",
        product_name="Assurance Habitation",
        status=ProductStatus.COMPOSED,
        evidence_count=5,
        source_version="v1.0"
    )
    db.add_all([product1, product2])
    db.commit()
    
    response = client.get("/api/v1/products", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    
    product_names = [p["productName"] for p in data["items"]]
    assert "Assurance Auto" in product_names
    assert "Assurance Habitation" in product_names


def test_list_products_filter_by_status(client, auth_headers, db):
    """Test filtering products by status."""
    product1 = Product(
        product_id="prod-001",
        product_name="Product 1",
        status=ProductStatus.EXTRACTED,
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
    
    response = client.get("/api/v1/products?status=approved", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["productName"] == "Product 2"


def test_list_products_invalid_status(client, auth_headers):
    """Test filtering with invalid status returns error."""
    response = client.get("/api/v1/products?status=invalid_status", headers=auth_headers)
    assert response.status_code == 400
    assert "invalid status" in response.json()["detail"].lower()


def test_compose_content_requires_auth(client):
    """Test composing content requires authentication."""
    response = client.post("/api/v1/products/prod-001/compose")
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_render_page_requires_auth(client):
    """Test rendering page requires authentication."""
    response = client.post("/api/v1/products/prod-001/render")
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_validate_product_requires_auth(client):
    """Test validating product requires authentication."""
    response = client.post("/api/v1/products/prod-001/validate")
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header
