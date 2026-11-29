"""Dependencies לזיהוי המשתמש המחובר ולבדיקת תפקיד."""
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from enums import Role
from models import User
from security import decode_token

# בלי טוקן -> FastAPI מחזיר 401 אוטומטית
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
    except jwt.PyJWTError:
        raise credentials_exception from None

    # refresh token לא מתאים לגישה למשאבים
    if payload.get("type") != "access":
        raise credentials_exception from None

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise credentials_exception from None

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception from None
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed: Role):
    """מאפשרת גישה רק לתפקידים שברשימה, אחרת 403."""
    allowed_values = {r.value for r in allowed}

    def checker(user: CurrentUser) -> User:
        if user.role not in allowed_values:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        return user

    return checker


def require_write_access(user: CurrentUser) -> User:
    """מזכיר יכול רק לקרוא - כל פעולת כתיבה תחזיר 403."""
    if user.role == Role.secretary.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Secretary has read-only access"
        )
    return user


AdminUser = Annotated[User, Depends(require_roles(Role.admin))]
WriterUser = Annotated[User, Depends(require_write_access)]
