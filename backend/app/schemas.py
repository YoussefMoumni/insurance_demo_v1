"""Pydantic schemas for API request/response models."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from app.models import ProductStatus, IngestionStatus, ReviewDecision

# Auth schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "user"

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# Ingestion schemas
class IngestionCreate(BaseModel):
    contextId: str
    sourceLocator: Optional[str] = None

class IngestionRunResponse(BaseModel):
    runId: str
    contextId: str
    status: IngestionStatus
    sourceVersion: Optional[str] = None
    startedAt: datetime
    completedAt: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Product schemas
class ProductResponse(BaseModel):
    productId: str
    productName: str
    status: ProductStatus
    evidenceCount: int
    sourceVersion: Optional[str] = None
    
    class Config:
        from_attributes = True

class ProductListResponse(BaseModel):
    items: List[ProductResponse]

# Content schemas
class ProductContentResponse(BaseModel):
    productId: str
    frenchDescription: str
    englishTranslation: str
    terminologyCheckStatus: str
    
    class Config:
        from_attributes = True

class ComposeRequest(BaseModel):
    pass  # No body needed, uses path param

# Render schemas
class RenderRequest(BaseModel):
    pass  # No body needed

class RenderResultResponse(BaseModel):
    productId: str
    htmlFilename: str
    cssFilename: str
    htmlHash: Optional[str] = None
    cssHash: Optional[str] = None
    
    class Config:
        from_attributes = True

# Validation schemas
class ValidationRuleResult(BaseModel):
    ruleName: str
    passed: bool
    message: Optional[str] = None

class ValidationResultResponse(BaseModel):
    productId: str
    overallStatus: str
    rules: List[ValidationRuleResult]

# Review schemas
class ReviewSubmit(BaseModel):
    decision: ReviewDecision
    reviewerId: int
    comments: Optional[str] = None

class ReviewDecisionResponse(BaseModel):
    productId: str
    decision: ReviewDecision
    reviewerId: int
    comments: Optional[str] = None
    createdAt: datetime
    
    class Config:
        from_attributes = True

# Export schemas
class ExportRequest(BaseModel):
    productIds: List[str]

class ExportJobResponse(BaseModel):
    jobId: str
    status: str
    productCount: int
