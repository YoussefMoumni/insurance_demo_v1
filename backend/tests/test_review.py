"""Test review endpoints."""
import pytest
from app.models import Product, ProductStatus


def test_submit_review_requires_reviewer_role(client, auth_headers, db):
    """Test submitting review requires reviewer role."""
    product = Product(
        product_id="prod-001",
        product_name="Test Product",
        status=ProductStatus.RENDERED,
        evidence_count=3
    )
    db.add(product)
    db.commit()
    
    response = client.post(
        "/api/v1/products/prod-001/review",
        json={
            "decision": "approved",
            "reviewerId": 1,
            "comments": "Looks good"
        },
        headers=auth_headers
    )
    assert response.status_code == 403


def test_submit_review_no_auth(client):
    """Test submitting review requires authentication."""
    response = client.post(
        "/api/v1/products/prod-001/review",
        json={
            "decision": "approve",
            "reviewerId": 1,
            "comments": "Looks good"
        }
    )
    assert response.status_code == 403  # HTTPBearer returns 403 when no auth header


def test_submit_review_success(client, reviewer_headers, reviewer_user, db):
    """Test reviewer can submit review."""
    product = Product(
        product_id="prod-001",
        product_name="Test Product",
        status=ProductStatus.VALIDATED,  # Must be VALIDATED or IN_REVIEW for review
        evidence_count=3
    )
    db.add(product)
    db.commit()
    
    response = client.post(
        "/api/v1/products/prod-001/review",
        json={
            "decision": "approve",
            "reviewerId": reviewer_user.id,
            "comments": "All checks passed"
        },
        headers=reviewer_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["productId"] == "prod-001"
    assert data["decision"] == "approve"
    assert data["reviewerId"] == reviewer_user.id
    assert data["comments"] == "All checks passed"
