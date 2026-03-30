from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, Dict, List, Any, Literal
import re


# Simple email validation that allows .local domains
def validate_email(v: str) -> str:
    """Validate email allowing .local domains"""
    if not v or not isinstance(v, str):
        raise ValueError("Invalid email address")
    # Simple regex that allows .local domains
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z0-9]+$", v):
        raise ValueError("Invalid email address")
    return v


class UserBase(BaseModel):
    email: str
    name: str
    role: str = "campaign_manager"
    department_id: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_email_field(cls, v):
        return validate_email(v)


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email_field(cls, v):
        return validate_email(v)


class AuthResponse(BaseModel):
    token: str
    user: UserResponse


class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    risk_level: str = "medium"


class DepartmentResponse(DepartmentCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class TargetGroupCreate(BaseModel):
    name: str
    department_ids: List[str]
    user_ids: List[str]
    exclusion_list: List[str] = []


class TargetGroupResponse(TargetGroupCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class EmailTemplateCreate(BaseModel):
    name: str
    subject: str
    body: str
    phishing_type: str
    from_name: str
    from_email: str
    attachments: Optional[List[str]] = None
    landing_page_id: Optional[str] = None
    variables: Dict[str, str] = {}

    @field_validator("from_email")
    @classmethod
    def validate_email_field(cls, v):
        return validate_email(v)


class EmailTemplateResponse(EmailTemplateCreate):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LandingPageCreate(BaseModel):
    name: str
    type: str
    html: str
    capture_fields: List[str]
    redirect_url: Optional[str] = None


class LandingPageResponse(LandingPageCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class CampaignSettingsCreate(BaseModel):
    send_interval: int = 1
    max_emails: int = 1000
    enable_ab_test: bool = False


class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    template_id: str = Field(..., alias="templateId")
    target_group_id: str = Field(..., alias="targetGroupId")
    scheduled_at: Optional[datetime] = None
    settings: Optional[CampaignSettingsCreate] = None
    model_config = {"populate_by_name": True}  # Pydantic v2


class CampaignResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    status: str
    template_id: str
    target_group_id: str
    scheduled_at: Optional[datetime]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_by: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CampaignStatsResponse(BaseModel):
    sent: int = 0
    opened: int = 0
    clicked: int = 0
    compromised: int = 0
    reported: int = 0


class CampaignWithDetailsResponse(CampaignResponse):
    template: Optional[EmailTemplateResponse] = None
    target_count: int = 0
    stats: CampaignStatsResponse


class CampaignStatusUpdate(BaseModel):
    status: Literal["active", "paused", "completed"]


class CampaignEventCreate(BaseModel):
    campaign_id: str
    target_email: str
    event_type: str
    event_metadata: Optional[Dict[str, Any]] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None


class CampaignEventResponse(CampaignEventCreate):
    id: str
    timestamp: datetime

    class Config:
        from_attributes = True


class TrainingModuleCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: str
    content: str
    duration: int
    required_for_level: int


class TrainingModuleResponse(TrainingModuleCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class TrainingAssignmentCreate(BaseModel):
    user_id: str
    module_id: str
    campaign_id: Optional[str] = None


class TrainingAssignmentResponse(TrainingAssignmentCreate):
    id: str
    status: str
    score: Optional[int]
    assigned_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class TrainingAssignmentUpdate(BaseModel):
    status: Optional[str] = None
    score: Optional[int] = None


class AuditLogCreate(BaseModel):
    user_id: str
    action: str
    resource: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    ip_address: str


class AuditLogResponse(AuditLogCreate):
    id: str
    timestamp: datetime

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    error: str


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime


class SendTestEmailRequest(BaseModel):
    recipient_email: str

    @field_validator("recipient_email")
    @classmethod
    def validate_email_field(cls, v):
        return validate_email(v)


class TestEmailResponse(BaseModel):
    success: bool
    message: str
    campaign_id: str
    recipient_email: str
