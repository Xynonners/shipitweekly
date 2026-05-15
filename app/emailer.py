import smtplib
from email.message import EmailMessage

from app.config import settings
from app.models import Subscriber, Summary


def build_digest_body(summaries: list[Summary]) -> str:
    if not summaries:
        return "No new market summaries are currently available."

    sections = ["Latest Market Analyst summaries:\n"]
    for summary in summaries:
        sections.append(
            f"{summary.title}\nCategory: {summary.category.name}\n\n{summary.content}\n"
        )
    sections.append("To unsubscribe, visit the Market Analyst App and use the unsubscribe form.")
    return "\n---\n".join(sections)


def send_digest(subscribers: list[Subscriber], summaries: list[Summary]) -> dict[str, int | bool]:
    active_emails = [subscriber.email for subscriber in subscribers if subscriber.active]
    if not active_emails:
        return {"sent": 0, "dry_run": not bool(settings.smtp_host)}

    if not settings.smtp_host:
        return {"sent": len(active_emails), "dry_run": True}

    body = build_digest_body(summaries)
    sent = 0

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
        smtp.starttls()
        if settings.smtp_username:
            smtp.login(settings.smtp_username, settings.smtp_password)

        for email in active_emails:
            message = EmailMessage()
            message["Subject"] = "Latest Market Analyst Digest"
            message["From"] = settings.smtp_from
            message["To"] = email
            message.set_content(body)
            smtp.send_message(message)
            sent += 1

    return {"sent": sent, "dry_run": False}
