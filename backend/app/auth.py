import hashlib, hmac, json, time
from urllib.parse import parse_qsl
from fastapi import Header, HTTPException
from sqlalchemy.orm import Session
from .config import settings
from .models import User

def validate_init_data(init_data: str) -> dict:
    if not settings.bot_token:
        raise HTTPException(503, "Telegram bot is not configured")
    fields = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = fields.pop("hash", None)
    fields.pop("signature", None)
    if not received_hash:
        raise HTTPException(401, "Missing Telegram signature")
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret_key = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    calculated = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated, received_hash):
        raise HTTPException(401, "Invalid Telegram signature")
    try:
        auth_date = int(fields.get("auth_date", "0"))
    except (TypeError, ValueError):
        raise HTTPException(401, "Telegram login data is invalid")
    if abs(time.time() - auth_date) > settings.telegram_init_data_max_age_seconds:
        raise HTTPException(401, "Telegram login has expired; reopen Gather")
    try:
        user = json.loads(fields["user"])
        telegram_id = int(user["id"])
        if not telegram_id:
            raise ValueError
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        raise HTTPException(401, "Telegram user data is missing")
    user["id"] = telegram_id
    return user

def current_user(
    db: Session,
    authorization: str | None,
) -> User:
    if authorization and authorization.startswith("tma "):
        tg = validate_init_data(authorization[4:])
        telegram_id = int(tg["id"])
        user = db.query(User).filter_by(telegram_id=telegram_id).first()
        if not user:
            user = User(telegram_id=telegram_id,
                        username=tg.get("username"),
                        first_name=tg.get("first_name", "Telegram user"),
                        language=(tg.get("language_code") or "ru")[:2])
            db.add(user); db.commit(); db.refresh(user)
        else:
            changed = False
            if tg.get("username") is not None:
                next_username = tg.get("username")
                if user.username != next_username:
                    user.username = next_username
                    changed = True
            if tg.get("first_name"):
                next_name = tg.get("first_name")
                if user.first_name != next_name:
                    user.first_name = next_name
                    changed = True
            if changed:
                db.commit()
        if user.is_blocked:
            raise HTTPException(403, "Account unavailable")
        return user
    if settings.app_env == "development" and settings.allow_dev_auth:
        user = db.query(User).filter_by(telegram_id=settings.dev_telegram_user_id).first()
        if not user:
            user = User(telegram_id=settings.dev_telegram_user_id, first_name="Local developer")
            db.add(user); db.commit(); db.refresh(user)
        return user
    raise HTTPException(401, "Open Gather inside Telegram to sign in")

def get_current_user(
    db: Session,
    authorization: str | None = Header(default=None),
):
    return current_user(db, authorization)
