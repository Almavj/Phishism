import json
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from database import User, Department, Campaign, CampaignEvent, EmailTemplate, TrainingModule, TrainingAssignment


def get_dashboard_metrics(db: Session) -> Dict:
    """Get overall dashboard metrics"""
    users = db.query(User).all()
    campaigns = db.query(Campaign).all()
    departments = db.query(Department).all()
    templates = db.query(EmailTemplate).all()
    
    total_compromised = 0
    total_sent = 0
    
    department_metrics = []
    for dept in departments:
        dept_users = db.query(User).filter(User.department_id == dept.id).all()
        dept_emails = [u.email for u in dept_users]
        
        dept_compromised = 0
        dept_sent = 0
        
        for email in dept_emails:
            events = db.query(CampaignEvent).filter(CampaignEvent.target_email == email).all()
            dept_sent += len(set(e.campaign_id for e in events))
            dept_compromised += len([e for e in events if e.event_type == "credentials_submitted"])
        
        total_compromised += dept_compromised
        total_sent += dept_sent
        
        susceptibility_rate = round((dept_compromised / dept_sent) * 100) if dept_sent > 0 else 0
        
        department_metrics.append({
            "department_id": dept.id,
            "department_name": dept.name,
            "user_count": len(dept_users),
            "susceptibility_rate": susceptibility_rate,
            "average_risk_score": susceptibility_rate,
            "trend": 0,
        })
    
    recent_events = db.query(CampaignEvent).order_by(CampaignEvent.timestamp.desc()).limit(10).all()
    
    top_templates = []
    for template in templates:
        template_campaigns = [c for c in campaigns if c.template_id == template.id]
        sent = 0
        opened = 0
        clicked = 0
        compromised = 0
        
        for campaign in template_campaigns:
            events = db.query(CampaignEvent).filter(CampaignEvent.campaign_id == campaign.id).all()
            sent += len(set(e.target_email for e in events))
            opened += len([e for e in events if e.event_type == "email_opened"])
            clicked += len([e for e in events if e.event_type == "link_clicked"])
            compromised += len([e for e in events if e.event_type == "credentials_submitted"])
        
        effectiveness = round(((clicked - compromised) / sent) * 100) if sent > 0 else 0
        
        top_templates.append({
            "template_id": template.id,
            "template_name": template.name,
            "sent": sent,
            "opened": opened,
            "clicked": clicked,
            "compromised": compromised,
            "effectiveness": effectiveness,
        })
    
    top_templates = sorted(top_templates, key=lambda x: x["effectiveness"], reverse=True)[:5]
    
    overall_susceptibility = round((total_compromised / total_sent) * 100) if total_sent > 0 else 0
    
    return {
        "total_users": len(users),
        "total_campaigns": len(campaigns),
        "overall_susceptibility_rate": overall_susceptibility,
        "department_metrics": department_metrics,
        "recent_activity": [
            {
                "id": e.id,
                "campaign_id": e.campaign_id,
                "target_email": e.target_email,
                "event_type": e.event_type,
                "timestamp": e.timestamp,
                "metadata": json.loads(e.event_metadata) if e.event_metadata else {},
                "user_agent": e.user_agent,
                "ip_address": e.ip_address,
            }
            for e in recent_events
        ],
        "top_templates": top_templates,
    }


def get_department_metrics(db: Session, department_id: str) -> Optional[Dict]:
    """Get metrics for a specific department"""
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        return None
    
    users = db.query(User).filter(User.department_id == department_id).all()
    compromised = 0
    sent = 0
    
    for user in users:
        events = db.query(CampaignEvent).filter(CampaignEvent.target_email == user.email).all()
        sent += len(set(e.campaign_id for e in events))
        compromised += len([e for e in events if e.event_type == "credentials_submitted"])
    
    susceptibility_rate = round((compromised / sent) * 100) if sent > 0 else 0
    
    return {
        "department_id": department.id,
        "department_name": department.name,
        "user_count": len(users),
        "susceptibility_rate": susceptibility_rate,
        "average_risk_score": susceptibility_rate,
        "trend": 0,
    }


def get_template_performance(db: Session, template_id: str) -> Optional[Dict]:
    """Get performance metrics for a template"""
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        return None
    
    campaigns = db.query(Campaign).filter(Campaign.template_id == template_id).all()
    
    sent = 0
    opened = 0
    clicked = 0
    compromised = 0
    
    for campaign in campaigns:
        events = db.query(CampaignEvent).filter(CampaignEvent.campaign_id == campaign.id).all()
        sent += len(set(e.target_email for e in events))
        opened += len([e for e in events if e.event_type == "email_opened"])
        clicked += len([e for e in events if e.event_type == "link_clicked"])
        compromised += len([e for e in events if e.event_type == "credentials_submitted"])
    
    effectiveness = round(((clicked - compromised) / sent) * 100) if sent > 0 else 0
    
    return {
        "template_id": template.id,
        "template_name": template.name,
        "sent": sent,
        "opened": opened,
        "clicked": clicked,
        "compromised": compromised,
        "effectiveness": effectiveness,
    }


def get_time_of_day_patterns(db: Session) -> List[Dict]:
    """Get time-of-day patterns for clicks and reports"""
    events = db.query(CampaignEvent).all()
    
    hour_stats = {i: {"clicks": 0, "reports": 0} for i in range(24)}
    
    for event in events:
        if event.timestamp:
            hour = event.timestamp.hour
            if event.event_type == "link_clicked":
                hour_stats[hour]["clicks"] += 1
            elif event.event_type == "email_reported":
                hour_stats[hour]["reports"] += 1
    
    return [
        {"hour": hour, "clicks": stats["clicks"], "reports": stats["reports"]}
        for hour, stats in sorted(hour_stats.items())
    ]


def export_campaign_report(db: Session, campaign_id: str) -> Dict:
    """Export campaign report"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    events = db.query(CampaignEvent).filter(CampaignEvent.campaign_id == campaign_id).all()
    
    stats = {
        "sent": len(set(e.target_email for e in events)),
        "opened": len([e for e in events if e.event_type == "email_opened"]),
        "clicked": len([e for e in events if e.event_type == "link_clicked"]),
        "compromised": len([e for e in events if e.event_type == "credentials_submitted"]),
        "reported": len([e for e in events if e.event_type == "email_reported"]),
    }
    
    return {
        "campaign": {
            "id": campaign.id,
            "name": campaign.name,
            "description": campaign.description,
            "status": campaign.status,
            "template_id": campaign.template_id,
            "target_group_id": campaign.target_group_id,
            "scheduled_at": campaign.scheduled_at,
            "started_at": campaign.started_at,
            "ended_at": campaign.ended_at,
            "created_by": campaign.created_by,
            "created_at": campaign.created_at,
            "updated_at": campaign.updated_at,
        } if campaign else None,
        "stats": stats,
        "events": [
            {
                "id": e.id,
                "campaign_id": e.campaign_id,
                "target_email": e.target_email,
                "event_type": e.event_type,
                "timestamp": e.timestamp,
                "metadata": json.loads(e.event_metadata) if e.event_metadata else {},
                "user_agent": e.user_agent,
                "ip_address": e.ip_address,
            }
            for e in events
        ],
    }
