"""Review and approval service."""
from sqlalchemy.orm import Session
from app.models import Product, Review, ProductStatus, ReviewDecision as ReviewDecisionEnum
from app.services.audit import AuditService

class ReviewService:
    """Service for managing product review and approval."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
    
    def submit_review(self, product_id: str, reviewer_id: int, decision: ReviewDecisionEnum, comments: str = None) -> Review:
        """Submit a review decision for a product."""
        product = self.db.query(Product).filter(Product.product_id == product_id).first()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        if product.status not in [ProductStatus.VALIDATED, ProductStatus.IN_REVIEW]:
            raise ValueError(f"Product {product_id} not ready for review (status: {product.status})")
        
        # Create review record
        review = Review(
            product_id=product.id,
            reviewer_id=reviewer_id,
            decision=decision,
            comments=comments
        )
        self.db.add(review)
        
        # Update product status based on decision
        if decision == ReviewDecisionEnum.APPROVE:
            product.status = ProductStatus.APPROVED
            self.audit.log_event("product_approved", "product", product_id, f"Reviewer: {reviewer_id}")
        else:
            product.status = ProductStatus.REJECTED
            self.audit.log_event("product_rejected", "product", product_id, f"Reviewer: {reviewer_id}")
        
        self.db.commit()
        self.db.refresh(review)
        
        return review
    
    def get_reviews(self, product_id: str) -> list:
        """Get all reviews for a product."""
        product = self.db.query(Product).filter(Product.product_id == product_id).first()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        return self.db.query(Review).filter(Review.product_id == product.id).all()
