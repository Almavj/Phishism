from sqlalchemy import create_engine, Column, String, Integer, Text, DateTime, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import uuid
import os
from config import get_settings

settings = get_settings()

# Ensure data directory exists
os.makedirs(os.path.dirname(settings.DB_PATH) or ".", exist_ok=True)

DATABASE_URL = f"sqlite:///{settings.DB_PATH}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_id() -> str:
    """Generate UUID for database records"""
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_id)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)
    role = Column(String, nullable=False, default="campaign_manager")
    department_id = Column(String, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class Department(Base):
    __tablename__ = "departments"
    
    id = Column(String, primary_key=True, default=generate_id)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    risk_level = Column(String, nullable=False, default="medium")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class TargetGroup(Base):
    __tablename__ = "target_groups"
    
    id = Column(String, primary_key=True, default=generate_id)
    name = Column(String, nullable=False)
    department_ids = Column(String, nullable=False)  # JSON-serialized list
    user_ids = Column(String, nullable=False)  # JSON-serialized list
    exclusion_list = Column(String, nullable=False)  # JSON-serialized list
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class EmailTemplate(Base):
    __tablename__ = "email_templates"
    
    id = Column(String, primary_key=True, default=generate_id)
    name = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    phishing_type = Column(String, nullable=False)
    from_name = Column(String, nullable=False)
    from_email = Column(String, nullable=False)
    attachments = Column(String, nullable=True)  # JSON-serialized list
    landing_page_id = Column(String, nullable=True)
    variables = Column(String, nullable=False)  # JSON-serialized dict
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class LandingPage(Base):
    __tablename__ = "landing_pages"
    
    id = Column(String, primary_key=True, default=generate_id)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    html = Column(Text, nullable=False)
    capture_fields = Column(String, nullable=False)  # JSON-serialized list
    redirect_url = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class Campaign(Base):
    __tablename__ = "campaigns"
    
    id = Column(String, primary_key=True, default=generate_id)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, nullable=False, default="draft")
    template_id = Column(String, nullable=False)
    target_group_id = Column(String, nullable=False)
    scheduled_at = Column(DateTime, nullable=True)
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    settings = Column(String, nullable=False)  # JSON-serialized dict
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class CampaignEvent(Base):
    __tablename__ = "campaign_events"
    
    id = Column(String, primary_key=True, default=generate_id)
    campaign_id = Column(String, nullable=False, index=True)
    target_email = Column(String, nullable=False, index=True)
    event_type = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    event_metadata = Column(String, nullable=True)  # JSON-serialized dict
    user_agent = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)


class TrainingModule(Base):
    __tablename__ = "training_modules"
    
    id = Column(String, primary_key=True, default=generate_id)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    type = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    duration = Column(Integer, nullable=False)
    required_for_level = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class TrainingAssignment(Base):
    __tablename__ = "training_assignments"
    
    id = Column(String, primary_key=True, default=generate_id)
    user_id = Column(String, nullable=False)
    module_id = Column(String, nullable=False)
    campaign_id = Column(String, nullable=True)
    status = Column(String, nullable=False, default="assigned")
    score = Column(Integer, nullable=True)
    assigned_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=generate_id)
    user_id = Column(String, nullable=False)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=False)
    resource_id = Column(String, nullable=True)
    details = Column(String, nullable=True)  # JSON-serialized dict
    ip_address = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def close_db():
    """Close database connection"""
    engine.dispose()
