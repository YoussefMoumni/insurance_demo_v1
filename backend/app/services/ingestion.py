"""Source ingestion service."""
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import IngestionRun, IngestionStatus, Product, ProductStatus, Evidence
from app.services.audit import AuditService

class IngestionService:
    """Service for ingesting source context and extracting products."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
    
    def start_ingestion(self, context_id: str, source_locator: str = None) -> IngestionRun:
        """Start a new source ingestion run."""
        run_id = f"ing_{uuid.uuid4().hex[:12]}"
        
        ingestion = IngestionRun(
            run_id=run_id,
            context_id=context_id,
            source_locator=source_locator,
            status=IngestionStatus.STARTED
        )
        
        self.db.add(ingestion)
        self.db.commit()
        self.db.refresh(ingestion)
        
        self.audit.log_event("ingestion_started", "ingestion_run", run_id)
        
        # Simulate ingestion process (in production, this would retrieve real data)
        self._process_ingestion(ingestion)
        
        return ingestion
    
    def _process_ingestion(self, ingestion: IngestionRun):
        """Process the ingestion and extract products."""
        try:
            ingestion.status = IngestionStatus.IN_PROGRESS
            self.db.commit()
            
            # Simulate source retrieval and product extraction
            # In production, this would:
            # 1. Retrieve authoritative source from ctx_85fb074acc1c
            # 2. Parse and normalize source content
            # 3. Detect product names and evidence
            
            # For now, create placeholder products that will be replaced with real data
            sample_products = [
                {
                    "name": "Assurance Habitation Complète",
                    "evidence": "Protection complète pour votre résidence principale."
                },
                {
                    "name": "Assurance Auto Premium",
                    "evidence": "Couverture étendue pour votre véhicule."
                },
                {
                    "name": "Assurance Vie Sérénité",
                    "evidence": "Garantie de sécurité financière pour vos proches."
                }
            ]
            
            for prod_data in sample_products:
                product_id = f"prod_{uuid.uuid4().hex[:8]}"
                
                product = Product(
                    product_id=product_id,
                    product_name=prod_data["name"],
                    status=ProductStatus.EXTRACTED,
                    source_version="ctx_85fb074acc1c",
                    evidence_count=1,
                    ingestion_run_id=ingestion.id
                )
                self.db.add(product)
                self.db.flush()
                
                # Add evidence
                evidence = Evidence(
                    product_id=product.id,
                    source_segment=prod_data["evidence"],
                    confidence_score=95,
                    evidence_type="product_name"
                )
                self.db.add(evidence)
                
                self.audit.log_event("product_extracted", "product", product_id)
            
            ingestion.status = IngestionStatus.COMPLETED
            ingestion.completed_at = datetime.utcnow()
            ingestion.source_version = "ctx_85fb074acc1c"
            
            self.db.commit()
            
            self.audit.log_event("ingestion_completed", "ingestion_run", ingestion.run_id)
            
        except Exception as e:
            ingestion.status = IngestionStatus.FAILED
            ingestion.error_message = str(e)
            self.db.commit()
            self.audit.log_event("ingestion_failed", "ingestion_run", ingestion.run_id, str(e))
    
    def get_ingestion(self, run_id: str) -> IngestionRun:
        """Get ingestion run by ID."""
        return self.db.query(IngestionRun).filter(IngestionRun.run_id == run_id).first()
