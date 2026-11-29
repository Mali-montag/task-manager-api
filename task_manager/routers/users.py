"""ניהול משתמשים."""
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from auth import AdminUser, CurrentUser, DbSession
from models import User
from permissions import can_read_all, forbidden, is_admin, not_found
from schemas import UserAdminUpdate, UserCreate, UserResponse
from security import hash_password
from utils import to_db_values

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: DbSession, admin: AdminUser):
    """יצירת משתמש עם תפקיד לבחירה - מנהל בלבד."""
    exists = db.scalar(select(User).where(func.lower(User.email) == data.email.lower()))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(
        name=data.name,
        email=data.email.lower(),
        hashed_password=hash_password(data.password),
        role=data.role.value,
        team_role=data.team_role.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("", response_model=list[UserResponse])
def list_users(db: DbSession, user: CurrentUser):
    """מנהל/מזכיר - כל המשתמשים. משתמש רגיל - רק את עצמו."""
    if can_read_all(user):
        return db.scalars(select(User).order_by(User.id)).all()
    return [user]


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: DbSession, user: CurrentUser):
    target = db.get(User, user_id)
    if target is None:
        raise not_found("User")
    if not can_read_all(user) and target.id != user.id:
        raise forbidden()
    return target


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserAdminUpdate, db: DbSession, user: CurrentUser):
    """מנהל - כל משתמש וכל שדה. משתמש רגיל - רק את עצמו, רק שם ותפקיד בצוות."""
    target = db.get(User, user_id)
    if target is None:
        raise not_found("User")

    changes = data.model_dump(exclude_unset=True)
    if not is_admin(user):
        if target.id != user.id:
            raise forbidden()
        if "role" in changes or "is_active" in changes:
            raise forbidden("Only admin can change role or is_active")
    elif target.id == user.id and (changes.get("is_active") is False or
                                   ("role" in changes and changes["role"].value != "admin")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Admin cannot demote or deactivate himself"
        )

    for key, value in to_db_values(changes).items():
        setattr(target, key, value)
    db.commit()
    db.refresh(target)
    return target


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: DbSession, admin: AdminUser):
    """מחיקת משתמש - מנהל בלבד, ולא את עצמו."""
    if user_id == admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Admin cannot delete himself")
    target = db.get(User, user_id)
    if target is None:
        raise not_found("User")
    db.delete(target)
    db.commit()
