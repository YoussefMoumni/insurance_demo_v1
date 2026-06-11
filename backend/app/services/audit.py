"""Audit service for logging workflow events."""
from sqlalchemy.orm import Session
from app.models import AuditEvent

class AuditService:
    """Service for audit trail and event logging."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_event(self, event_type: str, entity_type: str, entity_id: str, details: str = None, user_id: int = None):
        """Log an audit event."""
        event = AuditEvent(
            event_type=event_type,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
            user_id=user_id
        )
        self.db.add(event)
        self.db.commit()
    
    def get_events(self, entity_type: str = None, entity_id: str = None, limit: int = 100):
        """Query audit events."""
        query = self.db.query(AuditEvent)
        
        if entity_type:
            query = query.filter(AuditEvent.entity_type == entity_type)
        
        if entity_id:
            query = query.filter(AuditEvent.entity_id == entity_id)
        
        return query.order_by(AuditEvent.created_at.desc()).limit(limit).all()
