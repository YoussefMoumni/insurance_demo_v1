"""Database seeding script."""
from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models import User
from app.auth import hash_password

def seed_database(db: Session = None):
    """Seed the database with default data. Idempotent — safe to call on every startup."""
    close_after = False
    if db is None:
        db = SessionLocal()
        close_after = True
    
    try:
        # Only seed if no users exist (idempotent)
        if db.query(User).first() is not None:
            return
        
        # Default admin user
        admin = User(
            email="admin@example.com",
            hashed_password=hash_password("admin123"),
            role="admin"
        )
        db.add(admin)
        
        # Default reviewer user
        reviewer = User(
            email="reviewer@example.com",
            hashed_password=hash_password("reviewer123"),
            role="reviewer"
        )
        db.add(reviewer)
        
        # Default regular user
        user = User(
            email="user@example.com",
            hashed_password=hash_password("user123"),
            role="user"
        )
        db.add(user)
        
        db.commit()
        print("Database seeded with default users")
        
    except Exception as e:
        db.rollback()
        print(f"Seed skipped or failed: {e}")
    
    finally:
        if close_after:
            db.close()

if __name__ == "__main__":
    init_db()
    seed_database()
