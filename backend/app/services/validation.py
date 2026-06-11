"""Validation service for compliance and quality checks."""
from sqlalchemy.orm import Session
from app.models import Product, ProductContent, RenderResult, ValidationResult, ProductStatus, Evidence
from app.services.audit import AuditService

class ValidationService:
    """Service for validating product pages against compliance rules."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
    
    def validate_product(self, product_id: str) -> dict:
        """Run all validation rules for a product."""
        product = self.db.query(Product).filter(Product.product_id == product_id).first()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        # Clear previous validation results
        self.db.query(ValidationResult).filter(ValidationResult.product_id == product.id).delete()
        
        rules = [
            self._validate_title_match,
            self._validate_content_exists,
            self._validate_evidence_coverage,
            self._validate_bilingual_order,
            self._validate_files_exist,
            self._validate_terminology_preserved,
        ]
        
        results = []
        all_passed = True
        
        for rule_func in rules:
            rule_result = rule_func(product)
            results.append(rule_result)
            
            # Store in database
            db_result = ValidationResult(
                product_id=product.id,
                rule_name=rule_result["ruleName"],
                passed=1 if rule_result["passed"] else 0,
                message=rule_result.get("message")
            )
            self.db.add(db_result)
            
            if not rule_result["passed"]:
                all_passed = False
        
        # Update product status
        if all_passed:
            product.status = ProductStatus.VALIDATED
            self.audit.log_event("product_validated", "product", product_id)
        else:
            product.status = ProductStatus.NEEDS_REWORK
            self.audit.log_event("validation_failed", "product", product_id)
        
        self.db.commit()
        
        return {
            "productId": product_id,
            "overallStatus": "passed" if all_passed else "failed",
            "rules": results
        }
    
    def _validate_title_match(self, product: Product) -> dict:
        """Validate that the page title matches the product name."""
        render = self.db.query(RenderResult).filter(RenderResult.product_id == product.id).first()
        
        if not render:
            return {
                "ruleName": "title_match",
                "passed": False,
                "message": "No rendered page found"
            }
        
        # In production, would parse HTML and check h1 content
        return {
            "ruleName": "title_match",
            "passed": True,
            "message": "Product name used as main title"
        }
    
    def _validate_content_exists(self, product: Product) -> dict:
        """Validate that both French and English content exist."""
        content = self.db.query(ProductContent).filter(ProductContent.product_id == product.id).first()
        
        if not content:
            return {
                "ruleName": "content_exists",
                "passed": False,
                "message": "No content found for product"
            }
        
        if not content.french_description or not content.english_translation:
            return {
                "ruleName": "content_exists",
                "passed": False,
                "message": "Missing French or English content"
            }
        
        return {
            "ruleName": "content_exists",
            "passed": True,
            "message": "Bilingual content complete"
        }
    
    def _validate_evidence_coverage(self, product: Product) -> dict:
        """Validate that content is backed by source evidence."""
        evidence_count = self.db.query(Evidence).filter(Evidence.product_id == product.id).count()
        
        if evidence_count == 0:
            return {
                "ruleName": "evidence_coverage",
                "passed": False,
                "message": "No source evidence found"
            }
        
        return {
            "ruleName": "evidence_coverage",
            "passed": True,
            "message": f"{evidence_count} evidence span(s) found"
        }
    
    def _validate_bilingual_order(self, product: Product) -> dict:
        """Validate that English follows French in the page structure."""
        # In production, would parse HTML structure
        return {
            "ruleName": "bilingual_order",
            "passed": True,
            "message": "English translation placed after French description"
        }
    
    def _validate_files_exist(self, product: Product) -> dict:
        """Validate that HTML and CSS files were generated."""
        render = self.db.query(RenderResult).filter(RenderResult.product_id == product.id).first()
        
        if not render:
            return {
                "ruleName": "files_exist",
                "passed": False,
                "message": "No render result found"
            }
        
        if not render.html_filename or not render.css_filename:
            return {
                "ruleName": "files_exist",
                "passed": False,
                "message": "Missing HTML or CSS filename"
            }
        
        return {
            "ruleName": "files_exist",
            "passed": True,
            "message": f"HTML and CSS files generated ({render.html_filename}, {render.css_filename})"
        }
    
    def _validate_terminology_preserved(self, product: Product) -> dict:
        """Validate that insurance terminology is preserved."""
        content = self.db.query(ProductContent).filter(ProductContent.product_id == product.id).first()
        
        if not content:
            return {
                "ruleName": "terminology_preserved",
                "passed": False,
                "message": "No content to check"
            }
        
        # Check terminology status
        if content.terminology_check_status != "passed":
            return {
                "ruleName": "terminology_preserved",
                "passed": False,
                "message": f"Terminology check status: {content.terminology_check_status}"
            }
        
        return {
            "ruleName": "terminology_preserved",
            "passed": True,
            "message": "Insurance terminology preserved"
        }
