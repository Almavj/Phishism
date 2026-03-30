import json
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from database import TrainingModule, TrainingAssignment, CampaignEvent, User


TRAINING_FAILURE_THRESHOLDS = {
    "BASIC_VIDEO": 1,
    "INTERACTIVE_QUIZ": 2,
    "MANDATORY_CLASSROOM": 3,
}


def get_user_risk_profile(db: Session, email: str) -> Dict:
    """Get risk profile for a user based on their campaign events"""
    events = db.query(CampaignEvent).filter(CampaignEvent.target_email == email).all()
    
    compromised = len([e for e in events if e.event_type == "credentials_submitted"])
    opened = len([e for e in events if e.event_type == "email_opened"])
    clicked = len([e for e in events if e.event_type == "link_clicked"])
    reported = len([e for e in events if e.event_type == "email_reported"])
    
    total_campaigns = len(set(e.campaign_id for e in events))
    
    risk_score = round((compromised / total_campaigns) * 100) if total_campaigns > 0 else 0
    
    if risk_score >= 80:
        risk_level = "critical"
    elif risk_score >= 60:
        risk_level = "high"
    elif risk_score >= 40:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    last_activity = max([e.timestamp for e in events]) if events else None
    
    return {
        "email": email,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "total_campaigns": total_campaigns,
        "compromised_count": compromised,
        "opened_count": opened,
        "clicked_count": clicked,
        "reported_count": reported,
        "last_activity": last_activity,
    }


def assign_training(db: Session, user_id: str, module_id: str, campaign_id: Optional[str] = None) -> TrainingAssignment:
    """Assign training to a user"""
    assignment = TrainingAssignment(
        user_id=user_id,
        module_id=module_id,
        campaign_id=campaign_id,
        status="assigned",
    )
    
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    
    return assignment


def get_recommended_training(db: Session, email: str) -> Optional[Dict]:
    """Get recommended training based on user failure count"""
    compromised_events = db.query(CampaignEvent).filter(
        CampaignEvent.target_email == email,
        CampaignEvent.event_type == "credentials_submitted"
    ).all()
    
    failure_count = len(compromised_events)
    
    recommended_level = 0
    if failure_count >= TRAINING_FAILURE_THRESHOLDS["MANDATORY_CLASSROOM"]:
        recommended_level = 3
    elif failure_count >= TRAINING_FAILURE_THRESHOLDS["INTERACTIVE_QUIZ"]:
        recommended_level = 2
    elif failure_count >= TRAINING_FAILURE_THRESHOLDS["BASIC_VIDEO"]:
        recommended_level = 1
    
    modules = db.query(TrainingModule).filter(
        TrainingModule.required_for_level <= recommended_level
    ).order_by(TrainingModule.required_for_level).all()
    
    if not modules:
        return None
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return module_to_dict(modules[0])
    
    completed_assignments = db.query(TrainingAssignment).filter(
        TrainingAssignment.user_id == user.id,
        TrainingAssignment.status == "completed"
    ).all()
    
    completed_module_ids = [a.module_id for a in completed_assignments]
    
    for module in modules:
        if module.id not in completed_module_ids:
            return module_to_dict(module)
    
    return module_to_dict(modules[0]) if modules else None


def module_to_dict(module: TrainingModule) -> Dict:
    """Convert TrainingModule to dictionary"""
    return {
        "id": module.id,
        "title": module.title,
        "description": module.description,
        "type": module.type,
        "content": module.content,
        "duration": module.duration,
        "required_for_level": module.required_for_level,
        "created_at": module.created_at,
    }


def complete_training(db: Session, assignment_id: str, score: int) -> Optional[TrainingAssignment]:
    """Complete training assignment"""
    assignment = db.query(TrainingAssignment).filter(TrainingAssignment.id == assignment_id).first()
    if not assignment:
        return None
    
    assignment.status = "completed" if score >= 70 else "failed"
    assignment.score = score
    assignment.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(assignment)
    
    return assignment


def get_user_training_progress(db: Session, user_id: str) -> Dict:
    """Get training progress for a user"""
    assignments = db.query(TrainingAssignment).filter(
        TrainingAssignment.user_id == user_id
    ).all()
    
    all_modules = db.query(TrainingModule).all()
    
    completed = len([a for a in assignments if a.status == "completed"])
    in_progress = len([a for a in assignments if a.status == "in_progress"])
    failed = len([a for a in assignments if a.status == "failed"])
    
    return {
        "completed": completed,
        "in_progress": in_progress,
        "failed": failed,
        "total_modules": len(all_modules),
    }


def get_training_leaderboard(db: Session) -> List[Dict]:
    """Get training leaderboard"""
    users = db.query(User).all()
    
    leaderboard = []
    for user in users:
        assignments = db.query(TrainingAssignment).filter(
            TrainingAssignment.user_id == user.id,
            TrainingAssignment.status == "completed"
        ).all()
        
        scores = [a.score for a in assignments if a.score is not None]
        avg_score = round(sum(scores) / len(scores)) if scores else 0
        
        leaderboard.append({
            "email": user.email,
            "completed_count": len(assignments),
            "average_score": avg_score,
        })
    
    leaderboard.sort(key=lambda x: (x["completed_count"], x["average_score"]), reverse=True)
    return leaderboard[:10]


def generate_certificate(db: Session, user_id: str, module_id: str) -> Optional[Dict]:
    """Generate certificate for completed training"""
    assignment = db.query(TrainingAssignment).filter(
        TrainingAssignment.user_id == user_id,
        TrainingAssignment.module_id == module_id,
        TrainingAssignment.status == "completed"
    ).first()
    
    if not assignment:
        return None
    
    return {
        "user_id": user_id,
        "module_id": module_id,
        "certificate_id": f"CERT-{datetime.utcnow().timestamp()}",
        "issued_at": datetime.utcnow(),
    }
