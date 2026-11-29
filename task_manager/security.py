"""גיבוב סיסמאות (bcrypt) ויצירת/פענוח טוקנים (JWT)."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from config import settings


# ---------- סיסמאות ----------
def _to_bytes(password: str) -> bytes:
    # bcrypt מוגבל ל-72 בתים
    return password.encode("utf-8")[:72]


def hash_password(plain_password: str) -> str:
    """מייצרת Salt ומחזירה את הסיסמה המגובבת (מתחילה ב-$2b$)."""
    hashed = bcrypt.hashpw(_to_bytes(plain_password), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """מאמתת סיסמה מול ערך הגיבוב השמור."""
    try:
        return bcrypt.checkpw(_to_bytes(plain_password), hashed_password.encode("utf-8"))
    except ValueError:
        return False


# ---------- JWT ----------
def create_token(user_id: int, token_type: str, expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_access_token(user_id: int) -> str:
    return create_token(user_id, "access", timedelta(minutes=settings.access_token_expire_minutes))


def create_refresh_token(user_id: int) -> str:
    return create_token(user_id, "refresh", timedelta(days=settings.refresh_token_expire_days))


def decode_token(token: str) -> dict:
    """זורקת jwt.PyJWTError אם הטוקן לא תקין או פג תוקף."""
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
