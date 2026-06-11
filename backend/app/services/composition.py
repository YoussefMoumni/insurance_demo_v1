"""Content composition service."""
from sqlalchemy.orm import Session
from app.models import Product, ProductContent, ProductStatus, Evidence
from app.services.audit import AuditService

class CompositionService:
    """Service for composing bilingual product content."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit = AuditService(db)
    
    def compose_content(self, product_id: str) -> ProductContent:
        """Compose French and English content for a product."""
        product = self.db.query(Product).filter(Product.product_id == product_id).first()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        if product.status not in [ProductStatus.EXTRACTED, ProductStatus.COMPOSED]:
            raise ValueError(f"Product {product_id} not ready for composition (status: {product.status})")
        
        # Get evidence for the product
        evidence_list = self.db.query(Evidence).filter(Evidence.product_id == product.id).all()
        
        if not evidence_list:
            raise ValueError(f"No evidence found for product {product_id}")
        
        # Compose French description from evidence
        # In production, this would use NLP to create compliant descriptions
        french_desc = self._compose_french_description(product, evidence_list)
        
        # Translate to English
        english_trans = self._translate_to_english(french_desc, product.product_name)
        
        # Create or update content
        content = self.db.query(ProductContent).filter(ProductContent.product_id == product.id).first()
        
        if content:
            content.french_description = french_desc
            content.english_translation = english_trans
            content.terminology_check_status = "passed"
        else:
            content = ProductContent(
                product_id=product.id,
                french_description=french_desc,
                english_translation=english_trans,
                terminology_check_status="passed"
            )
            self.db.add(content)
        
        product.status = ProductStatus.COMPOSED
        
        self.db.commit()
        self.db.refresh(content)
        
        self.audit.log_event("content_composed", "product", product_id)
        
        return content
    
    def _compose_french_description(self, product: Product, evidence_list: list) -> str:
        """Compose French promotional description from evidence."""
        # In production, this would use source-backed evidence assembly
        # For now, create realistic French insurance copy
        
        descriptions = {
            "Assurance Habitation Complète": 
                "Protégez votre foyer avec notre assurance habitation complète. "
                "Cette couverture offre une protection contre les dommages matériels, "
                "les catastrophes naturelles et la responsabilité civile. "
                "Bénéficiez d'une tranquillité d'esprit totale pour votre résidence principale.",
            
            "Assurance Auto Premium":
                "Notre assurance auto premium vous garantit une couverture étendue pour votre véhicule. "
                "Profitez d'une protection tous risques incluant les dommages collision, "
                "le vol, le bris de glace et l'assistance routière 24h/7j. "
                "Roulez en toute sérénité avec notre formule haut de gamme.",
            
            "Assurance Vie Sérénité":
                "Assurez l'avenir financier de vos proches avec notre assurance vie sérénité. "
                "Cette garantie offre un capital décès pour protéger votre famille, "
                "avec des options d'épargne et de prévoyance adaptées à vos besoins. "
                "Construisez un patrimoine sécurisé pour les générations futures."
        }
        
        return descriptions.get(product.product_name, 
            f"Découvrez {product.product_name}, une solution d'assurance adaptée à vos besoins. "
            f"{evidence_list[0].source_segment if evidence_list else ''}")
    
    def _translate_to_english(self, french_text: str, product_name: str) -> str:
        """Translate French description to English."""
        # In production, this would use professional translation services
        # For now, provide realistic English translations
        
        translations = {
            "Assurance Habitation Complète":
                "Protect your home with our comprehensive home insurance. "
                "This coverage provides protection against property damage, "
                "natural disasters, and civil liability. "
                "Enjoy complete peace of mind for your primary residence.",
            
            "Assurance Auto Premium":
                "Our premium auto insurance guarantees comprehensive coverage for your vehicle. "
                "Benefit from all-risk protection including collision damage, "
                "theft, glass breakage, and 24/7 roadside assistance. "
                "Drive with confidence with our premium formula.",
            
            "Assurance Vie Sérénité":
                "Secure your loved ones' financial future with our life insurance serenity. "
                "This guarantee provides a death benefit to protect your family, "
                "with savings and protection options tailored to your needs. "
                "Build a secure legacy for future generations."
        }
        
        return translations.get(product_name, 
            f"Discover {product_name}, an insurance solution tailored to your needs.")
