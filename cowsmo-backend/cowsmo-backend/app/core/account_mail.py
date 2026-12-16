from email.message import EmailMessage
import smtplib
import ssl

from app.core.config import settings


class MailNotConfigured(RuntimeError):
    pass


def account_email_is_configured() -> bool:
    credentials_are_complete = bool(settings.mail_username) == bool(settings.mail_password)
    return bool(
        settings.mail_host
        and settings.mail_from
        and settings.app_public_url
        and settings.mail_use_tls
        and credentials_are_complete
    )


def send_account_email(recipient: str, subject: str, body: str) -> None:
    if not account_email_is_configured():
        raise MailNotConfigured("Account email delivery is not configured")

    message = EmailMessage()
    message["From"] = settings.mail_from
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP(settings.mail_host, settings.mail_port, timeout=10) as smtp:
        if settings.mail_use_tls:
            smtp.starttls(context=ssl.create_default_context())
        if settings.mail_username:
            smtp.login(settings.mail_username, settings.mail_password)
        refused = smtp.send_message(message)
        if refused:
            raise smtplib.SMTPRecipientsRefused(refused)
