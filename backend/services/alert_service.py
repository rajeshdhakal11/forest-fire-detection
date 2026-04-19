import os
import smtplib
from email.mime.text import MIMEText

from models import AlertRecipient


def _get_active_recipients():
    recipients = AlertRecipient.query.filter_by(is_active=True).all()
    emails = [r.email for r in recipients if r.email]
    phones = [r.phone for r in recipients if r.phone]

    # Backward-compatible fallback for quick demos if DB recipients are empty.
    if not emails and os.getenv("ALERT_EMAIL_TO"):
        emails = [os.getenv("ALERT_EMAIL_TO")]
    if not phones and os.getenv("ALERT_PHONE_TO"):
        phones = [os.getenv("ALERT_PHONE_TO")]

    return {"emails": emails, "phones": phones}


def _send_email_warning(subject, message):
    host = os.getenv("EMAIL_HOST")
    port = int(os.getenv("EMAIL_PORT", "587"))
    username = os.getenv("EMAIL_USERNAME")
    password = os.getenv("EMAIL_PASSWORD")
    recipients = _get_active_recipients()["emails"]

    if not all([host, username, password]) or not recipients:
        return {
            "sent": False,
            "reason": "Email settings or active recipients missing",
            "channel": "email",
        }

    try:
        with smtplib.SMTP(host, port) as server:
            server.starttls()
            server.login(username, password)

            sent_count = 0
            for recipient in recipients:
                msg = MIMEText(message)
                msg["Subject"] = subject
                msg["From"] = username
                msg["To"] = recipient
                server.send_message(msg)
                sent_count += 1

        return {
            "sent": sent_count > 0,
            "channel": "email",
            "recipient_count": sent_count,
        }
    except Exception as exc:
        return {"sent": False, "reason": str(exc), "channel": "email"}


def _send_sms_warning(message):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_phone = os.getenv("TWILIO_FROM_PHONE")
    to_phones = _get_active_recipients()["phones"]

    if not all([account_sid, auth_token, from_phone]) or not to_phones:
        return {
            "sent": False,
            "reason": "SMS settings or active recipients missing",
            "channel": "sms",
        }

    try:
        from twilio.rest import Client
    except ImportError:
        return {
            "sent": False,
            "reason": "Twilio package not installed",
            "channel": "sms",
        }

    try:
        client = Client(account_sid, auth_token)
        sent_count = 0
        for to_phone in to_phones:
            client.messages.create(body=message, from_=from_phone, to=to_phone)
            sent_count += 1

        return {
            "sent": sent_count > 0,
            "channel": "sms",
            "recipient_count": sent_count,
        }
    except Exception as exc:
        return {"sent": False, "reason": str(exc), "channel": "sms"}


def send_warning_message(subject, message):
    configured = os.getenv("ALERT_CHANNELS", "email")
    channels = [c.strip().lower() for c in configured.split(",") if c.strip()]

    if not channels:
        channels = ["email"]

    details = []
    for channel in channels:
        if channel == "email":
            details.append(_send_email_warning(subject, message))
        elif channel == "sms":
            details.append(_send_sms_warning(f"{subject}: {message}"))
        else:
            details.append(
                {
                    "sent": False,
                    "channel": channel,
                    "reason": "Unsupported alert channel",
                }
            )

    sent_any = any(item.get("sent") for item in details)
    return {
        "sent": sent_any,
        "channels": channels,
        "details": details,
    }


def send_fire_alert(confidence):
    return send_warning_message(
        subject="Forest Fire Warning",
        message=(
            "Warning: Fire detection alert triggered. "
            f"Confidence: {confidence:.2f}."
        ),
    )
