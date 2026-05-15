import base64
import hashlib
import hmac
from datetime import UTC, datetime

from fastapi import HTTPException, Request, status

from app.config import settings

SESSION_COOKIE = "market_admin_session"
SESSION_MAX_AGE_SECONDS = 8 * 60 * 60


def _sign(value: str) -> str:
    return hmac.new(settings.secret_key.encode(), value.encode(), hashlib.sha256).hexdigest()


def create_session_token(username: str) -> str:
    issued_at = int(datetime.now(UTC).timestamp())
    payload = f"{username}:{issued_at}"
    encoded = base64.urlsafe_b64encode(payload.encode()).decode()
    return f"{encoded}.{_sign(encoded)}"


def verify_session_token(token: str | None) -> bool:
    if not token or "." not in token:
        return False

    encoded, signature = token.split(".", 1)
    if not hmac.compare_digest(signature, _sign(encoded)):
        return False

    try:
        payload = base64.urlsafe_b64decode(encoded.encode()).decode()
        username, issued_raw = payload.rsplit(":", 1)
        issued_at = int(issued_raw)
    except (ValueError, UnicodeDecodeError):
        return False

    now = int(datetime.now(UTC).timestamp())
    return username == settings.admin_username and now - issued_at <= SESSION_MAX_AGE_SECONDS


def require_admin(request: Request) -> None:
    if not verify_session_token(request.cookies.get(SESSION_COOKIE)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin login required")
