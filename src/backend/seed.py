"""Seed script to initialize database with an admin user only"""

import json
from database import SessionLocal, init_db, User
from auth_service import hash_password


def seed_database():
    """Initialize database with admin user only - real data comes from frontend"""
    init_db()
    db = SessionLocal()

    try:
        # Create admin user only
        admin = User(
            id="admin-001",
            email="admin@phishsim.local",
            name="Administrator",
            password_hash=hash_password("admin123"),
            role="super_admin",
        )
        db.add(admin)

        db.commit()
        print("✓ Database initialized with admin user")
        print("  - Email: admin@phishsim.local")
        print("  - Password: admin123")
        print("  - Add your real SMTP settings in config.py or .env")

    except Exception as e:
        print(f"✗ Error initializing database: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
