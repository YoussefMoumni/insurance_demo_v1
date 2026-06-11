"""Database models for the product page generation platform."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SqlEnum
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class ProductStatus(str, enum.Enum):
    """Product lifecycle states."""
    DISCOVERED = "discovered"
    EXTRACTED = "extracted"
    COMPOSED = "composed"
    RENDERED = "rendered"
    VALIDATED = "validated"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    EXPORTED = "exported"
    REJECTED = "rejected"
    NEEDS_REWORK = "needs_rework"

class IngestionStatus(str, enum.Enum):
    """Ingestion run states."""
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class ReviewDecision(str, enum.Enum):
    """Review decision types."""
    APPROVE = "approve"
    REJECT = "reject"

class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")  # admin, reviewer, user
    created_at = Column(DateTime, default=datetime.utcnow)

class IngestionRun(Base):
    """Source ingestion run tracking."""
    __tablename__ = "ingestion_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String, unique=True, nullable=False, index=True)
    context_id = Column(String, nullable=False)
    source_locator = Column(String)
    status = Column(SqlEnum(IngestionStatus), default=IngestionStatus.STARTED)
    source_version = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    products = relationship("Product", back_populates="ingestion_run")

class Product(Base):
    """Insurance product extracted from source context."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, unique=True, nullable=False, index=True)
    product_name = Column(String, nullable=False)
    status = Column(SqlEnum(ProductStatus), default=ProductStatus.DISCOVERED, index=True)
    source_version = Column(String)
    evidence_count = Column(Integer, default=0)
    
    ingestion_run_id = Column(Integer, ForeignKey("ingestion_runs.id"))
    ingestion_run = relationship("IngestionRun", back_populates="products")
    
    content = relationship("ProductContent", back_populates="product", uselist=False)
    evidence = relationship("Evidence", back_populates="product")
    render_result = relationship("RenderResult", back_populates="product", uselist=False)
    reviews = relationship("Review", back_populates="product")
    validation_results = relationship("ValidationResult", back_populates="product")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Evidence(Base):
    """Evidence spans linking product to source context."""
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="evidence")
    
    source_segment = Column(Text, nullable=False)
    segment_offset = Column(Integer)
    confidence_score = Column(Integer)  # 0-100
    evidence_type = Column(String)  # product_name, description, terminology
    
    created_at = Column(DateTime, default=datetime.utcnow)

class ProductContent(Base):
    """Bilingual content for a product."""
    __tablename__ = "product_content"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, unique=True)
    product = relationship("Product", back_populates="content")
    
    french_description = Column(Text, nullable=False)
    english_translation = Column(Text, nullable=False)
    terminology_check_status = Column(String, default="pending")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class RenderResult(Base):
    """Rendered HTML/CSS artifacts for a product."""
    __tablename__ = "render_results"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, unique=True)
    product = relationship("Product", back_populates="render_result")
    
    html_filename = Column(String, nullable=False)
    css_filename = Column(String, nullable=False)
    html_hash = Column(String)
    css_hash = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class ValidationResult(Base):
    """Validation check results for a product page."""
    __tablename__ = "validation_results"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="validation_results")
    
    rule_name = Column(String, nullable=False)
    passed = Column(Integer, nullable=False)  # 0 = fail, 1 = pass
    message = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class Review(Base):
    """Review decisions for product pages."""
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="reviews")
    
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reviewer = relationship("User")
    
    decision = Column(SqlEnum(ReviewDecision), nullable=False)
    comments = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditEvent(Base):
    """Audit trail for all workflow events."""
    __tablename__ = "audit_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False, index=True)
    entity_type = Column(String, nullable=False)
    entity_id = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user = relationship("User")
    
    details = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
