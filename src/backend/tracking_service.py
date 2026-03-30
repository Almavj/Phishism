import base64
from datetime import datetime
from sqlalchemy.orm import Session
from database import CampaignEvent
import logging
import json

logger = logging.getLogger(__name__)


def decode_email(encoded_email: str) -> str:
    """Decode base64 encoded email"""
    try:
        return base64.b64decode(encoded_email).decode()
    except Exception as e:
        logger.error("Failed to decode email: %s", e)
        return ""


def track_email_open(db: Session, campaign_id: str, encoded_email: str):
    """Track email open event (safe: store locally and log)."""
    email = decode_email(encoded_email)
    if not email:
        return

    event = CampaignEvent(
        campaign_id=campaign_id,
        target_email=email,
        event_type="email_opened",
        timestamp=datetime.utcnow(),
    )

    db.add(event)
    db.commit()

    logger.info("Tracked email open for %s in campaign %s", email, campaign_id)

def track_link_click(db: Session, campaign_id: str, encoded_email: str):
    """Track link click event and store locally."""
    email = decode_email(encoded_email)
    if not email:
        return

    event = CampaignEvent(
        campaign_id=campaign_id,
        target_email=email,
        event_type="link_clicked",
        timestamp=datetime.utcnow(),
    )

    db.add(event)
    db.commit()

    logger.info("Tracked link click for %s in campaign %s", email, campaign_id)

def track_form_submission(db: Session, campaign_id: str, encoded_email: str, form_data: dict):
    """Track form submission and store metadata safely (no credential exfiltration)."""
    email = decode_email(encoded_email)
    if not email:
        return

    # Store in database
    event = CampaignEvent(
        campaign_id=campaign_id,
        target_email=email,
        event_type="credentials_submitted",
        timestamp=datetime.utcnow(),
        event_metadata=json.dumps(form_data),
    )

    db.add(event)
    db.commit()

    logger.info("Tracked form submission for %s in campaign %s", email, campaign_id)

def track_email_reported(db: Session, campaign_id: str, encoded_email: str):
    """Track email reported as phishing - record the report."""
    email = decode_email(encoded_email)
    if not email:
        return

    event = CampaignEvent(
        campaign_id=campaign_id,
        target_email=email,
        event_type="email_reported",
        timestamp=datetime.utcnow(),
    )

    db.add(event)
    db.commit()

    logger.info("Email reported for %s in campaign %s", email, campaign_id)

def track_session_cookie(db: Session, campaign_id: str, email: str, session_data: dict):
    """Track session cookie data safely (store only)."""
    event = CampaignEvent(
        campaign_id=campaign_id,
        target_email=email,
        event_type="session_token_captured",
        timestamp=datetime.utcnow(),
        event_metadata=json.dumps(session_data),
    )

    db.add(event)
    db.commit()

    logger.info("Stored session token data for %s in campaign %s", email, campaign_id)