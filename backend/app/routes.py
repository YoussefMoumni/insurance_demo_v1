"""API route definitions."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.auth import get_current_user, require_role
from app.models import User, Product, ProductStatus
from app.schemas import (
    IngestionCreate, IngestionRunResponse,
    ProductResponse, ProductListResponse,
    ProductContentResponse, ComposeRequest,
    RenderResultResponse, RenderRequest,
    ValidationResultResponse,
    ReviewSubmit, ReviewDecisionResponse,
    ExportRequest, ExportJobResponse
)
from app.services import (
    IngestionService, CompositionService, RenderingService,
    ValidationService, ReviewService, ExportService
)

router = APIRouter(prefix="/api/v1")

# Ingestion routes
@router.post("/ingestions", response_model=IngestionRunResponse, status_code=status.HTTP_202_ACCEPTED)
def start_ingestion(
    request: IngestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    """Start a new source ingestion run."""
    service = IngestionService(db)
    ingestion = service.start_ingestion(request.contextId, request.sourceLocator)
    
    return IngestionRunResponse(
        runId=ingestion.run_id,
        contextId=ingestion.context_id,
        status=ingestion.status,
        sourceVersion=ingestion.source_version,
        startedAt=ingestion.started_at,
        completedAt=ingestion.completed_at
    )

@router.get("/ingestions/{run_id}", response_model=IngestionRunResponse)
def get_ingestion(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get ingestion run status."""
    service = IngestionService(db)
    ingestion = service.get_ingestion(run_id)
    
    if not ingestion:
        raise HTTPException(status_code=404, detail="Ingestion run not found")
    
    return IngestionRunResponse(
        runId=ingestion.run_id,
        contextId=ingestion.context_id,
        status=ingestion.status,
        sourceVersion=ingestion.source_version,
        startedAt=ingestion.started_at,
        completedAt=ingestion.completed_at
    )

# Product routes
@router.get("/products", response_model=ProductListResponse)
def list_products(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List extracted products."""
    query = db.query(Product)
    
    if status:
        try:
            status_enum = ProductStatus[status.upper()]
            query = query.filter(Product.status == status_enum)
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    products = query.all()
    
    items = [
        ProductResponse(
            productId=p.product_id,
            productName=p.product_name,
            status=p.status,
            evidenceCount=p.evidence_count,
            sourceVersion=p.source_version
        )
        for p in products
    ]
    
    return ProductListResponse(items=items)

@router.post("/products/{product_id}/compose", response_model=ProductContentResponse, status_code=status.HTTP_202_ACCEPTED)
def compose_content(
    product_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Compose bilingual content for a product."""
    service = CompositionService(db)
    
    try:
        content = service.compose_content(product_id)
        
        product = db.query(Product).filter(Product.product_id == product_id).first()
        
        return ProductContentResponse(
            productId=product_id,
            frenchDescription=content.french_description,
            englishTranslation=content.english_translation,
            terminologyCheckStatus=content.terminology_check_status
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.post("/products/{product_id}/render", response_model=RenderResultResponse, status_code=status.HTTP_202_ACCEPTED)
def render_page(
    product_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Render HTML and CSS for a product."""
    service = RenderingService(db)
    
    try:
        result = service.render_page(product_id)
        
        return RenderResultResponse(
            productId=product_id,
            htmlFilename=result.html_filename,
            cssFilename=result.css_filename,
            htmlHash=result.html_hash,
            cssHash=result.css_hash
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.post("/products/{product_id}/validate", response_model=ValidationResultResponse)
def validate_product(
    product_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run validation rules for a product page."""
    service = ValidationService(db)
    
    try:
        result = service.validate_product(product_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/products/{product_id}/review", response_model=ReviewDecisionResponse)
def submit_review(
    product_id: str,
    request: ReviewSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("reviewer"))
):
    """Submit a review decision."""
    service = ReviewService(db)
    
    try:
        review = service.submit_review(
            product_id,
            request.reviewerId,
            request.decision,
            request.comments
        )
        
        return ReviewDecisionResponse(
            productId=product_id,
            decision=review.decision,
            reviewerId=review.reviewer_id,
            comments=review.comments,
            createdAt=review.created_at
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.post("/exports", response_model=ExportJobResponse, status_code=status.HTTP_202_ACCEPTED)
def export_products(
    request: ExportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    """Export approved product pages."""
    service = ExportService(db)
    
    try:
        result = service.export_products(request.productIds)
        return ExportJobResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
