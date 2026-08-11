"""V4: dispatch notifications to real channels (email, Telegram) in addition
to the in-app notification row created by the pipeline.

Every dispatched message always includes the source link, per product requirement.
Failures here must never break the ingestion pipeline — they are caught and logged.
"""
import asyncio
import smtplib
from email.mime.text import MIMEText
import httpx
from .config import settings


def _format_message(article) -> str:
    lines = [
        f"📄 {article.title}",
        f"Category: {article.category or 'Pharmaceutical Sciences'} | Type: {article.article_type or 'N/A'}",
        f"Importance {article.importance_score:.0f}/100 · Evidence {article.evidence_score:.0f}/100 "
        f"· Novelty {article.novelty_score:.0f}/100 · Credibility {article.credibility_score:.0f}/100",
        "",
        article.ai_summary or "",
        "",
        f"Source: {article.pubmed_url}",
    ]
    return "\n".join(lines)


def _send_email_sync(subject: str, body: str) -> None:
    if not (settings.smtp_host and settings.notify_email_to):
        return
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from or "pharmintel@localhost"
    msg["To"] = settings.notify_email_to
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
        if settings.smtp_use_tls:
            server.starttls()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(msg["From"], [settings.notify_email_to], msg.as_string())


async def _send_telegram(text: str) -> None:
    if not (settings.telegram_bot_token and settings.telegram_chat_id):
        return
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    async with httpx.AsyncClient(timeout=15) as client:
        await client.post(url, json={
            "chat_id": settings.telegram_chat_id,
            "text": text,
            "disable_web_page_preview": False,
        })


async def dispatch(article) -> None:
    """Best-effort fan-out to the global/admin channels. Never raises."""
    body = _format_message(article)
    try:
        if settings.smtp_host:
            await asyncio.to_thread(_send_email_sync, f"[PharmIntel] {article.title[:100]}", body)
    except Exception as e:  # pragma: no cover - network dependent
        print(f"[notifier] email dispatch failed: {e}")
    try:
        await _send_telegram(body)
    except Exception as e:  # pragma: no cover - network dependent
        print(f"[notifier] telegram dispatch failed: {e}")


def _matches_subscription(article, user) -> bool:
    if article.importance_score < (user.min_importance or 0):
        return False
    if user.subscribed_categories:
        wanted = {c.strip().lower() for c in user.subscribed_categories.split(",") if c.strip()}
        if wanted and (article.category or "").lower() not in wanted:
            return False
    if user.subscribed_keywords:
        text = f"{article.title} {article.abstract}".lower()
        words = [w.strip().lower() for w in user.subscribed_keywords.split(",") if w.strip()]
        if words and not any(w in text for w in words):
            return False
    return True


async def dispatch_to_subscribers(db, article) -> int:
    """V8: send a personal notification to every user whose subscription matches."""
    from .models import User  # local import to avoid circular import at module load
    body = _format_message(article)
    sent = 0
    for user in db.query(User).all():
        if not _matches_subscription(article, user):
            continue
        try:
            if settings.smtp_host:
                await asyncio.to_thread(
                    _send_email_sync_to, f"[PharmIntel] {article.title[:100]}", body, user.email)
            if user.telegram_chat_id:
                await _send_telegram_to(body, user.telegram_chat_id)
            sent += 1
        except Exception as e:  # pragma: no cover - network dependent
            print(f"[notifier] per-user dispatch to {user.email} failed: {e}")
    return sent


def _send_email_sync_to(subject: str, body: str, to_email: str) -> None:
    if not settings.smtp_host:
        return
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from or "pharmintel@localhost"
    msg["To"] = to_email
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
        if settings.smtp_use_tls:
            server.starttls()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(msg["From"], [to_email], msg.as_string())


async def _send_telegram_to(text: str, chat_id: str) -> None:
    if not settings.telegram_bot_token:
        return
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    async with httpx.AsyncClient(timeout=15) as client:
        await client.post(url, json={"chat_id": chat_id, "text": text, "disable_web_page_preview": False})
