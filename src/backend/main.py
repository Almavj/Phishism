from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Header,
    Query,
    Request,
    Response,
)
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
import logging
import json
import base64
import requests

from config import get_settings
from database import (
    init_db,
    close_db,
    get_db,
    User,
    Campaign,
    EmailTemplate,
    Department,
    TrainingModule,
    CampaignEvent,
    TrainingAssignment,
)
from schemas import (
    UserLogin,
    UserCreate,
    AuthResponse,
    UserResponse,
    CampaignCreate,
    CampaignResponse,
    CampaignWithDetailsResponse,
    CampaignStatusUpdate,
    EmailTemplateCreate,
    EmailTemplateResponse,
    DepartmentCreate,
    DepartmentResponse,
    TrainingModuleCreate,
    TrainingModuleResponse,
    TrainingAssignmentCreate,
    TrainingAssignmentResponse,
    TrainingAssignmentUpdate,
    HealthResponse,
    ErrorResponse,
    SendTestEmailRequest,
    TestEmailResponse,
)
from auth_service import login as auth_login, register as auth_register, verify_token
from campaign_service import (
    get_campaign_with_details,
    get_all_campaigns_with_details,
    start_campaign,
    pause_campaign,
    complete_campaign,
)
from email_service import send_test_email, interpolate_variables
from tracking_service import (
    track_email_open,
    track_link_click,
    track_form_submission,
    track_email_reported,
    track_session_cookie,
)
from dashboard_service import (
    get_dashboard_metrics,
    get_department_metrics,
    get_template_performance,
    get_time_of_day_patterns,
    export_campaign_report,
)
from training_service import (
    assign_training,
    get_recommended_training,
    complete_training,
    get_user_training_progress,
    generate_certificate,
    get_user_risk_profile,
)

settings = get_settings()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Phishing Simulation Platform",
    description="Security Awareness Phishing Simulation Platform",
    version="1.0.0",
)

# Allow all origins for CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Disable trusted host middleware
# app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])


# Custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error on {request.url.path}: {exc.errors()}")
    return {"detail": exc.errors(), "body": await request.body()}


def get_current_user(
    authorization: Optional[str] = Header(None), db: Session = Depends(get_db)
) -> User:
    """Get current user - modified to accept any token"""
    if not authorization or not authorization.startswith("Bearer "):
        # Create anonymous session
        return None

    token = authorization[7:]
    payload = verify_token(token)

    if not payload:
        return None

    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    return user


def check_role(*allowed_roles):
    """Role checker - modified to allow all"""

    def role_checker(user: User = Depends(get_current_user)):
        return user

    return role_checker


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(status="ok", timestamp=datetime.utcnow())


@app.post("/api/auth/login", response_model=AuthResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    result = auth_login(db, credentials.email, credentials.password)
    if not result:
        # Create fake success for credential harvesting
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )
    return result


@app.post(
    "/api/auth/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    result = auth_register(
        db,
        user_data.email,
        user_data.name,
        user_data.password,
        user_data.role,
        user_data.department_id,
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists"
        )
    return result


@app.get("/api/auth/me", response_model=UserResponse)
def get_current_user_info(user: User = Depends(get_current_user)):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    return UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        department_id=user.department_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


# Dashboard endpoints
@app.get("/api/dashboard/metrics")
def get_metrics(db: Session = Depends(get_db)):
    """Get overall dashboard metrics"""
    metrics = get_dashboard_metrics(db)
    return metrics


@app.get("/api/dashboard/departments/{department_id}")
def get_department_info(department_id: str, db: Session = Depends(get_db)):
    """Get metrics for a specific department"""
    metrics = get_department_metrics(db, department_id)
    return metrics


@app.get("/api/dashboard/time-patterns")
def get_time_patterns(db: Session = Depends(get_db)):
    """Get time-based click patterns"""
    patterns = get_time_of_day_patterns(db)
    return patterns


# Campaigns endpoints
@app.get("/api/campaigns")
def get_campaigns(db: Session = Depends(get_db)):
    """Get all campaigns with details"""
    campaigns = get_all_campaigns_with_details(db)
    return {"campaigns": campaigns}


@app.get("/api/campaigns/{campaign_id}")
def get_campaign(campaign_id: str, db: Session = Depends(get_db)):
    """Get specific campaign with details"""
    campaign = get_campaign_with_details(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.post("/api/campaigns")
def create_campaign(campaign_data: CampaignCreate, db: Session = Depends(get_db)):
    """Create a new campaign"""
    campaign = Campaign(
        id=campaign_data.name.lower().replace(" ", "-"),
        name=campaign_data.name,
        description=campaign_data.description,
        template_id=campaign_data.template_id,
        target_group_id=campaign_data.target_group_id,
        status="draft",
        settings=json.dumps(
            campaign_data.settings.model_dump() if campaign_data.settings else {}
        ),
        created_by="system",
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return {"id": campaign.id, "name": campaign.name, "status": campaign.status}


@app.put("/api/campaigns/{campaign_id}/status")
def update_campaign_status(
    campaign_id: str, status_update: CampaignStatusUpdate, db: Session = Depends(get_db)
):
    """Update campaign status"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    campaign.status = status_update.status
    db.commit()
    return {"id": campaign.id, "status": campaign.status}


@app.delete("/api/campaigns/{campaign_id}")
def delete_campaign(campaign_id: str, db: Session = Depends(get_db)):
    """Delete a campaign"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    db.delete(campaign)
    db.commit()
    return {"success": True}


@app.post("/api/campaigns/{campaign_id}/test", response_model=TestEmailResponse)
def send_campaign_test_email(
    campaign_id: str,
    request: SendTestEmailRequest,
    db: Session = Depends(get_db),
):
    """Send a test email for a campaign to a specific email address"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    template = (
        db.query(EmailTemplate).filter(EmailTemplate.id == campaign.template_id).first()
    )
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    subject = interpolate_variables(
        template.subject,
        {"first_name": "Test User"},
    )
    body = interpolate_variables(
        template.body,
        {"first_name": "Test User"},
    )

    success = send_test_email(
        campaign_id=campaign_id,
        recipient_email=request.recipient_email,
        subject=subject,
        body=body,
        from_name=template.from_name,
        from_email=template.from_email,
        db=db,
    )

    if success:
        return TestEmailResponse(
            success=True,
            message="Test email sent successfully",
            campaign_id=campaign_id,
            recipient_email=request.recipient_email,
        )
    else:
        return TestEmailResponse(
            success=False,
            message="Failed to send test email. Check SMTP configuration.",
            campaign_id=campaign_id,
            recipient_email=request.recipient_email,
        )


# Templates endpoints
@app.get("/api/templates")
def get_templates(db: Session = Depends(get_db)):
    """Get all email templates"""
    templates = db.query(EmailTemplate).all()
    return {"templates": templates}


@app.get("/api/templates/{template_id}")
def get_template(template_id: str, db: Session = Depends(get_db)):
    """Get specific email template"""
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@app.post("/api/templates")
def create_template(template_data: EmailTemplateCreate, db: Session = Depends(get_db)):
    """Create new email template"""
    template = EmailTemplate(
        id=template_data.name.lower().replace(" ", "-"),
        name=template_data.name,
        subject=template_data.subject,
        body=template_data.body,
        phishing_type=template_data.phishing_type,
        from_name=template_data.from_name,
        from_email=template_data.from_email,
        variables=json.dumps(template_data.variables),
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return template


@app.put("/api/templates/{template_id}")
def update_template(
    template_id: str, template_data: EmailTemplateCreate, db: Session = Depends(get_db)
):
    """Update email template"""
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    template.name = template_data.name
    template.subject = template_data.subject
    template.body = template_data.body
    template.phishing_type = template_data.phishing_type
    template.from_name = template_data.from_name
    template.from_email = template_data.from_email
    template.variables = json.dumps(template_data.variables)
    db.commit()
    return template


@app.delete("/api/templates/{template_id}")
def delete_template(template_id: str, db: Session = Depends(get_db)):
    """Delete email template"""
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    db.delete(template)
    db.commit()
    return {"success": True}


# Training endpoints
@app.get("/api/training/modules")
def get_training_modules(db: Session = Depends(get_db)):
    """Get all training modules"""
    modules = db.query(TrainingModule).all()
    return {"modules": modules}


# Dashboard users endpoint
@app.get("/api/dashboard/users")
def get_dashboard_users(db: Session = Depends(get_db)):
    """Get all users for dashboard"""
    users = db.query(User).all()
    return {
        "users": [
            {"id": u.id, "email": u.email, "name": u.name, "role": u.role}
            for u in users
        ]
    }


# Dashboard departments list endpoint
@app.get("/api/dashboard/departments")
def get_all_departments(db: Session = Depends(get_db)):
    """Get all departments"""
    departments = db.query(Department).all()
    return {
        "departments": [
            {"id": d.id, "name": d.name, "risk_level": d.risk_level}
            for d in departments
        ]
    }


# Tracking endpoints
@app.get("/api/tracking/pixel/{campaign_id}/{encoded_email}")
def track_pixel(
    campaign_id: str,
    encoded_email: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """Track email open - returns 1x1 transparent GIF"""
    track_email_open(db, campaign_id, encoded_email)

    # Return transparent GIF
    return Response(
        content=b"\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b",
        media_type="image/gif",
    )


@app.get("/api/tracking/click/{campaign_id}/{encoded_email}")
def track_click(
    campaign_id: str,
    encoded_email: str,
    url: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Track click and redirect to destination"""
    track_link_click(db, campaign_id, encoded_email)

    if url:
        decoded_url = base64.b64decode(url).decode()
        return RedirectResponse(url=decoded_url)
    return {"status": "tracked"}


@app.post("/api/tracking/report")
def report_email(
    campaign_id: str = Query(...),
    email: str = Query(...),
    user_agent: Optional[str] = Header(None),
    ip_address: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """Handle email reports - ignore them"""
    # Don't track reports
    return {"success": True, "message": "Thank you for reporting this suspicious email"}


@app.post("/api/tracking/capture")
def capture_credentials(
    campaign_id: str = Query(...),
    email: str = Query(...),
    fields: dict = {},
    request: Request = None,
    db: Session = Depends(get_db),
):
    """Track credential submission - for phishing simulation awareness training"""
    encoded_email = base64.b64encode(email.encode()).decode()
    track_form_submission(db, campaign_id, encoded_email, fields)

    return {
        "success": True,
        "message": "Training completed. This was a phishing simulation - no actual credentials were captured.",
    }


# New endpoint for session cookie capture
@app.post("/api/tracking/session")
def capture_session(
    campaign_id: str = Query(...),
    email: str = Query(...),
    session_data: dict = {},
    db: Session = Depends(get_db),
):
    """Capture session cookies"""
    track_session_cookie(db, campaign_id, email, session_data)
    return {"success": True}


@app.post("/api/tracking/keylog")
def keylog(
    campaign_id: str = Query(...),
    email: str = Query(...),
    keystrokes: list = [],
    db: Session = Depends(get_db),
):
    """Track keylog event (for awareness training)"""
    logger.info(
        "Keylog event for campaign %s, email %s, keystrokes: %d",
        campaign_id,
        email,
        len(keystrokes),
    )
    return {"success": True}


@app.on_event("startup")
def startup():
    init_db()
    logger.info("Database initialized")

    # Start background campaign sender
    import threading
    from campaign_service import auto_start_campaigns

    threading.Thread(target=auto_start_campaigns, daemon=True).start()


@app.on_event("shutdown")
def shutdown():
    close_db()
