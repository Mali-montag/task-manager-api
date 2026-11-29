"""סכמות Pydantic - מה נכנס ל-API ומה יוצא ממנו."""
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from enums import Role, TaskPriority, TaskStatus, TeamRole


# ---------- Auth ----------
class UserRegister(BaseModel):
    """הרשמה עצמית - אין שדה role! כל נרשם מקבל 'user'."""
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    team_role: TeamRole = TeamRole.developer


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class ChangePassword(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=72)


# ---------- Users ----------
class UserCreate(BaseModel):
    """יצירת משתמש ע"י מנהל - כאן מותר לבחור תפקיד."""
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    role: Role = Role.user
    team_role: TeamRole = TeamRole.developer


class UserUpdate(BaseModel):
    """עדכון ע"י המשתמש עצמו."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    team_role: Optional[TeamRole] = None


class UserAdminUpdate(UserUpdate):
    """עדכון ע"י מנהל - אפשר גם תפקיד והפעלה/חסימה."""
    role: Optional[Role] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    """לעולם לא מחזירים את הסיסמה או ה-hash!"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: Role
    team_role: TeamRole
    is_active: bool
    created_at: datetime


# ---------- Projects ----------
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str]
    owner_id: Optional[int]
    created_at: datetime


# ---------- Tasks ----------
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: TaskPriority = TaskPriority.medium
    user_id: Optional[int] = Field(default=None, description="אחראי. משתמש רגיל - תמיד הוא עצמו")
    project_id: int
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = Field(default=None, ge=0)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    user_id: Optional[int] = None
    project_id: Optional[int] = None
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = Field(default=None, ge=0)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    user_id: Optional[int]
    project_id: int
    created_at: datetime
    due_date: Optional[date]
    estimated_hours: Optional[int]


# ---------- Comments ----------
class CommentCreate(BaseModel):
    """אין user_id - הכותב נלקח מהטוקן."""
    content: str = Field(min_length=1)
    task_id: int


class CommentUpdate(BaseModel):
    content: str = Field(min_length=1)


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    task_id: int
    user_id: int
    created_at: datetime
