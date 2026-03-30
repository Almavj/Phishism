import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, List
import base64
import logging
from datetime import datetime
from config import get_settings
import urllib.parse

settings = get_settings()
logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self):
        self.configured = False
        self.demo_mode = True
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.secure = settings.SMTP_SECURE
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASS

        if self.host and self.host not in ("smtp.example.com", ""):
            self.configured = True
            self.demo_mode = False

    def send_email(
        self,
        to: str,
        subject: str,
        html: str,
        from_name: str = "Phishing Simulator",
        from_email: Optional[str] = None,
    ) -> bool:
        """Send an email - demo mode logs to console, real mode sends via SMTP"""
        if self.demo_mode:
            return self._demo_send_email(to, subject, html, from_name, from_email)
        else:
            return self._real_send_email(to, subject, html, from_name, from_email)

    def _demo_send_email(
        self,
        to: str,
        subject: str,
        html: str,
        from_name: str = "Phishing Simulator",
        from_email: Optional[str] = None,
    ) -> bool:
        """Demo mode - log email to console instead of sending"""
        from_email = from_email or "demo@phishing.local"

        logger.info("=" * 60)
        logger.info(f"[DEMO MODE] Email would be sent:")
        logger.info(f"  To: {to}")
        logger.info(f"  From: {from_name} <{from_email}>")
        logger.info(f"  Subject: {subject}")
        logger.info(f"  Body length: {len(html)} chars")
        logger.info("=" * 60)

        return True

    def _real_send_email(
        self,
        to: str,
        subject: str,
        html: str,
        from_name: str = "Phishing Simulator",
        from_email: Optional[str] = None,
    ) -> bool:
        """Real SMTP send"""
        try:
            from_email = from_email or self.user

            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{from_name} <{from_email}>"
            msg["To"] = to
            msg.attach(MIMEText(html, "html"))

            if self.secure:
                server = smtplib.SMTP_SSL(self.host, self.port)
            else:
                server = smtplib.SMTP(self.host, self.port)
                server.starttls()

            server.login(self.user, self.password)
            server.send_message(msg)
            server.quit()

            logger.info(f"Email sent to {to}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False


def create_tracking_pixel(campaign_id: str, recipient_email: str) -> str:
    """Create a tracking pixel for email opens"""
    encoded_email = base64.b64encode(recipient_email.encode()).decode()
    return f'<img src="{settings.APP_URL}/api/tracking/pixel/{campaign_id}/{encoded_email}" width="1" height="1" style="display:none;" />'


def create_clickable_link(url: str, campaign_id: str, recipient_email: str) -> str:
    """Wrap a URL to track clicks"""
    encoded_email = base64.b64encode(recipient_email.encode()).decode()
    encoded_url = base64.b64encode(url.encode()).decode()
    tracked_url = f"{settings.APP_URL}/api/tracking/click/{campaign_id}/{encoded_email}?url={encoded_url}"
    return tracked_url


def interpolate_variables(template: str, variables: Dict[str, str]) -> str:
    """Replace template variables"""
    result = template
    for key, value in variables.items():
        result = result.replace(f"{{{{{key}}}}}", value)
    return result


# Create global email service instance
email_service = EmailService()


def send_campaign_email(
    campaign_id: str,
    recipient_email: str,
    subject: str,
    body: str,
    from_name: str = "Phishing Simulator",
    from_email: Optional[str] = None,
) -> bool:
    """Send campaign email with tracking"""
    body = body.replace("{{campaign_id}}", campaign_id)
    body = body.replace(
        "{{recipient_email}}", base64.b64encode(recipient_email.encode()).decode()
    )

    body = inject_tracking_pixel(body, campaign_id, recipient_email)
    body = inject_link_tracking(body, campaign_id, recipient_email)

    return email_service.send_email(
        recipient_email, subject, body, from_name, from_email
    )


def inject_tracking_pixel(body: str, campaign_id: str, recipient_email: str) -> str:
    """Inject tracking pixel for email open tracking"""
    encoded_email = base64.b64encode(recipient_email.encode()).decode()
    tracking_pixel = f'<img src="{settings.APP_URL}/api/tracking/pixel/{campaign_id}/{encoded_email}" width="1" height="1" style="display:none;" />'

    if "</body>" in body:
        body = body.replace("</body>", tracking_pixel + "</body>")
    else:
        body = body + tracking_pixel

    return body


def inject_link_tracking(body: str, campaign_id: str, recipient_email: str) -> str:
    """Replace links with tracked versions"""
    import re

    encoded_email = base64.b64encode(recipient_email.encode()).decode()

    def replace_link(match):
        original_url = match.group(1)
        encoded_url = base64.b64encode(original_url.encode()).decode()
        tracked_url = f"{settings.APP_URL}/api/tracking/click/{campaign_id}/{encoded_email}?url={encoded_url}"
        return f'href="{tracked_url}"'

    body = re.sub(r'href=["\']([^"\']+)["\']', replace_link, body)

    return body


def send_test_email(
    campaign_id: str,
    recipient_email: str,
    subject: str,
    body: str,
    from_name: str = "Phishing Simulator",
    from_email: Optional[str] = None,
    db=None,
) -> bool:
    """Send a test email with tracking for opens and clicks"""

    body = body.replace("{{campaign_id}}", campaign_id)
    body = body.replace(
        "{{recipient_email}}", base64.b64encode(recipient_email.encode()).decode()
    )

    body = inject_tracking_pixel(body, campaign_id, recipient_email)

    body = inject_link_tracking(body, campaign_id, recipient_email)

    success = email_service.send_email(
        recipient_email, subject, body, from_name, from_email
    )

    if success and db:
        from database import CampaignEvent

        event = CampaignEvent(
            campaign_id=campaign_id,
            target_email=recipient_email,
            event_type="email_sent",
            timestamp=datetime.utcnow(),
        )
        db.add(event)
        db.commit()

    return success
