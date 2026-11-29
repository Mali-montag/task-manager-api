"""כללי הרשאה לפי תפקיד ובעלות על המשאב.

admin     - גישה מלאה לכל דבר
secretary - קורא את כל הנתונים, לא משנה כלום
user      - רק הנתונים שלו:
              * משימות שהוא אחראי עליהן
              * פרויקטים שהוא יצר או שיש לו בהם משימה
              * הערות שכתב, או הערות על המשימות שלו
"""
from fastapi import HTTPException, status
from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from enums import Role
from models import Comment, Project, Task, User


def forbidden(detail: str = "You don't have access to this resource") -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


def not_found(name: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{name} not found")


def is_admin(user: User) -> bool:
    return user.role == Role.admin.value


def can_read_all(user: User) -> bool:
    return user.role in (Role.admin.value, Role.secretary.value)


# ---------- Projects ----------
def visible_projects_query(user: User) -> Select:
    query = select(Project).order_by(Project.id)
    if can_read_all(user):
        return query
    my_task_projects = select(Task.project_id).where(Task.user_id == user.id)
    return query.where(or_(Project.owner_id == user.id, Project.id.in_(my_task_projects)))


def can_read_project(db: Session, user: User, project: Project) -> bool:
    if can_read_all(user) or project.owner_id == user.id:
        return True
    has_task = db.scalar(
        select(Task.id).where(Task.project_id == project.id, Task.user_id == user.id).limit(1)
    )
    return has_task is not None


def can_modify_project(user: User, project: Project) -> bool:
    return is_admin(user) or project.owner_id == user.id


# ---------- Tasks ----------
def visible_tasks_query(user: User) -> Select:
    query = select(Task).order_by(Task.id)
    if can_read_all(user):
        return query
    return query.where(Task.user_id == user.id)


def can_read_task(user: User, task: Task) -> bool:
    return can_read_all(user) or task.user_id == user.id


def can_modify_task(user: User, task: Task) -> bool:
    return is_admin(user) or task.user_id == user.id


# ---------- Comments ----------
def visible_comments_query(user: User) -> Select:
    query = select(Comment).order_by(Comment.id)
    if can_read_all(user):
        return query
    my_tasks = select(Task.id).where(Task.user_id == user.id)
    return query.where(or_(Comment.user_id == user.id, Comment.task_id.in_(my_tasks)))


def can_read_comment(user: User, comment: Comment) -> bool:
    if can_read_all(user) or comment.user_id == user.id:
        return True
    return comment.task is not None and comment.task.user_id == user.id


def can_modify_comment(user: User, comment: Comment) -> bool:
    return is_admin(user) or comment.user_id == user.id
