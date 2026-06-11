"""Page rendering service."""
import os
import hashlib
from pathlib import Path
from sqlalchemy.orm import Session
from app.models import Product, ProductContent, RenderResult, ProductStatus
from app.services.audit import AuditService

class RenderingService:
    """Service for rendering HTML and CSS artifacts."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
        self.output_dir = Path("generated_pages")
        self.output_dir.mkdir(exist_ok=True)
    
    def render_page(self, product_id: str) -> RenderResult:
        """Render HTML and CSS for a product."""
        product = self.db.query(Product).filter(Product.product_id == product_id).first()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        if product.status not in [ProductStatus.COMPOSED, ProductStatus.RENDERED]:
            raise ValueError(f"Product {product_id} not ready for rendering (status: {product.status})")
        
        content = self.db.query(ProductContent).filter(ProductContent.product_id == product.id).first()
        
        if not content:
            raise ValueError(f"No content found for product {product_id}")
        
        # Generate HTML
        html_content = self._generate_html(product, content)
        html_filename = f"{product_id}.html"
        html_path = self.output_dir / html_filename
        html_path.write_text(html_content, encoding="utf-8")
        html_hash = hashlib.sha256(html_content.encode()).hexdigest()[:12]
        
        # Generate CSS
        css_content = self._generate_css(product)
        css_filename = f"{product_id}.css"
        css_path = self.output_dir / css_filename
        css_path.write_text(css_content, encoding="utf-8")
        css_hash = hashlib.sha256(css_content.encode()).hexdigest()[:12]
        
        # Create or update render result
        result = self.db.query(RenderResult).filter(RenderResult.product_id == product.id).first()
        
        if result:
            result.html_filename = html_filename
            result.css_filename = css_filename
            result.html_hash = html_hash
            result.css_hash = css_hash
        else:
            result = RenderResult(
                product_id=product.id,
                html_filename=html_filename,
                css_filename=css_filename,
                html_hash=html_hash,
                css_hash=css_hash
            )
            self.db.add(result)
        
        product.status = ProductStatus.RENDERED
        
        self.db.commit()
        self.db.refresh(result)
        
        self.audit.log_event("page_rendered", "product", product_id)
        
        return result
    
    def _generate_html(self, product: Product, content: ProductContent) -> str:
        """Generate HTML for a product page."""
        # Use different color schemes for variety
        color_schemes = {
            0: ("linear-gradient(135deg, #1f5f8b, #2ea3b0)", "#1f5f8b"),  # Blue-teal
            1: ("linear-gradient(135deg, #6a3ea1, #a46de0)", "#6a3ea1"),  # Purple
            2: ("linear-gradient(135deg, #bf5a2f, #e6a23c)", "#bf5a2f"),  # Amber
        }
        
        scheme_idx = hash(product.product_id) % 3
        gradient, primary_color = color_schemes[scheme_idx]
        
        return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{product.product_name} — Socle PRN Assurance</title>
  <link rel="stylesheet" href="{product.product_id}.css" />
</head>
<body>
  <div class="page-container">
    <header class="product-header" style="background: {gradient};">
      <div class="header-content">
        <span class="product-badge">Socle PRN Assurance</span>
        <h1 class="product-title">{product.product_name}</h1>
      </div>
    </header>
    
    <main class="product-main">
      <section class="content-section french-section">
        <h2 class="section-label">Description</h2>
        <div class="content-text">
          {content.french_description}
        </div>
      </section>
      
      <section class="content-section english-section">
        <h2 class="section-label">English Translation</h2>
        <div class="content-text">
          {content.english_translation}
        </div>
      </section>
      
      <footer class="compliance-footer">
        <p>Source: {product.source_version} • Terminology preserved from authoritative context</p>
      </footer>
    </main>
  </div>
</body>
</html>'''
    
    def _generate_css(self, product: Product) -> str:
        """Generate CSS for a product page."""
        # Provide unique styling per product while maintaining consistency
        schemes = {
            0: {"accent": "#2ea3b0", "bg": "#f4f9fb"},
            1: {"accent": "#a46de0", "bg": "#f7f5fb"},
            2: {"accent": "#e6a23c", "bg": "#fffaf3"},
        }
        
        scheme_idx = hash(product.product_id) % 3
        accent = schemes[scheme_idx]["accent"]
        bg = schemes[scheme_idx]["bg"]
        
        return f'''/* Generated CSS for {product.product_name} */

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

body {{
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: #16324a;
  background: {bg};
  line-height: 1.6;
}}

.page-container {{
  max-width: 900px;
  margin: 0 auto;
  background: white;
  min-height: 100vh;
  box-shadow: 0 0 40px rgba(0, 0, 0, 0.08);
}}

.product-header {{
  padding: 48px 32px;
  color: white;
  position: relative;
  overflow: hidden;
}}

.product-header::before {{
  content: "";
  position: absolute;
  top: -50%;
  right: -20%;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255,255,255,0.15), transparent 70%);
}}

.header-content {{
  position: relative;
  z-index: 1;
}}

.product-badge {{
  display: inline-block;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  margin-bottom: 16px;
}}

.product-title {{
  font-size: clamp(2rem, 4vw, 2.8rem);
  line-height: 1.15;
  font-weight: 800;
  margin: 0;
}}

.product-main {{
  padding: 40px 32px 60px;
}}

.content-section {{
  margin-bottom: 36px;
  padding: 28px;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff, #fafbfc);
  border: 1px solid #e5e9ef;
}}

.french-section {{
  border-left: 4px solid {accent};
}}

.english-section {{
  border-left: 4px solid #587086;
}}

.section-label {{
  font-size: 1rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: {accent};
  margin-bottom: 16px;
}}

.english-section .section-label {{
  color: #587086;
}}

.content-text {{
  font-size: 1.05rem;
  line-height: 1.75;
  color: #16324a;
}}

.compliance-footer {{
  margin-top: 48px;
  padding: 24px;
  background: #fffbf5;
  border: 1px solid #f4e8d4;
  border-radius: 12px;
  text-align: center;
}}

.compliance-footer p {{
  font-size: 0.9rem;
  color: #8a6f3f;
  margin: 0;
}}

@media (max-width: 768px) {{
  .product-header {{
    padding: 36px 24px;
  }}
  
  .product-main {{
    padding: 28px 20px 40px;
  }}
  
  .content-section {{
    padding: 20px;
  }}
  
  .product-title {{
    font-size: 1.8rem;
  }}
}}
'''
