"""Export service for packaging approved product pages."""
import uuid
import zipfile
import json
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Product, RenderResult, ProductStatus
from app.services.audit import AuditService

class ExportService:
    """Service for exporting approved product pages."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
        self.output_dir = Path("generated_pages")
        self.export_dir = Path("exports")
        self.export_dir.mkdir(exist_ok=True)
    
    def export_products(self, product_ids: list) -> dict:
        """Export approved products to a package."""
        job_id = f"exp_{uuid.uuid4().hex[:12]}"
        
        # Validate all products are approved
        products = []
        for product_id in product_ids:
            product = self.db.query(Product).filter(Product.product_id == product_id).first()
            
            if not product:
                raise ValueError(f"Product {product_id} not found")
            
            if product.status != ProductStatus.APPROVED:
                raise ValueError(f"Product {product_id} not approved (status: {product.status})")
            
            products.append(product)
        
        # Create export package
        export_filename = f"{job_id}.zip"
        export_path = self.export_dir / export_filename
        
        manifest = {
            "export_id": job_id,
            "exported_at": datetime.utcnow().isoformat(),
            "product_count": len(products),
            "products": []
        }
        
        with zipfile.ZipFile(export_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for product in products:
                render = self.db.query(RenderResult).filter(RenderResult.product_id == product.id).first()
                
                if not render:
                    continue
                
                # Add HTML file
                html_path = self.output_dir / render.html_filename
                if html_path.exists():
                    zipf.write(html_path, render.html_filename)
                
                # Add CSS file
                css_path = self.output_dir / render.css_filename
                if css_path.exists():
                    zipf.write(css_path, render.css_filename)
                
                # Add to manifest
                manifest["products"].append({
                    "product_id": product.product_id,
                    "product_name": product.product_name,
                    "html_file": render.html_filename,
                    "css_file": render.css_filename,
                    "source_version": product.source_version
                })
                
                # Update product status
                product.status = ProductStatus.EXPORTED
                self.audit.log_event("product_exported", "product", product.product_id, f"Export job: {job_id}")
            
            # Add manifest
            zipf.writestr("manifest.json", json.dumps(manifest, indent=2))
        
        self.db.commit()
        
        self.audit.log_event("export_completed", "export_job", job_id, f"{len(products)} products")
        
        return {
            "jobId": job_id,
            "status": "completed",
            "productCount": len(products)
        }
