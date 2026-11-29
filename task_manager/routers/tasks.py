"""ניהול משימות."""
from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Query, status

from auth import CurrentUser, DbSession, WriterUser
from enums import TaskPriority, TaskStatus
from models import Comment, Project, Task, User
from permissions import (
    can_modify_task,
    can_read_project,
    can_read_task,
    forbidden,
    is_admin,
    not_found,
    visible_comments_query,
    visible_tasks_query,
)
from schemas import CommentResponse, TaskCreate, TaskResponse, TaskUpdate
from utils import to_db_values

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def _check_project(db, user: User, project_id: int) -> None:
    project = db.get(Project, project_id)
    if project is None:
        raise not_found("Project")
    if not is_admin(user) and not can_read_project(db, user, project):
        raise forbidden("You don't have access to this project")


def _check_assignee(db, user: User, assignee_id: Optional[int]) -> None:
    if assignee_id is None:
        return
    if not is_admin(user) and assignee_id != user.id:
        raise forbidden("Only admin can assign tasks to other users")
    if db.get(User, assignee_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assigned user not found")


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: DbSession, user: WriterUser):
    """משתמש רגיל - המשימה תמיד משויכת אליו, ורק בפרויקט שלו."""
    values = to_db_values(data.model_dump())
    if not is_admin(user) and values["user_id"] is None:
        values["user_id"] = user.id
    _check_assignee(db, user, values["user_id"])
    _check_project(db, user, values["project_id"])

    task = Task(**values)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    db: DbSession,
    user: CurrentUser,
    status_filter: Annotated[Optional[TaskStatus], Query(alias="status")] = None,
    priority: Optional[TaskPriority] = None,
    project_id: Optional[int] = None,
):
    """אפשר לסנן לפי סטטוס, עדיפות ופרויקט (query params)."""
    query = visible_tasks_query(user)
    if status_filter is not None:
        query = query.where(Task.status == status_filter.value)
    if priority is not None:
        query = query.where(Task.priority == priority.value)
    if project_id is not None:
        query = query.where(Task.project_id == project_id)
    return db.scalars(query).all()


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: DbSession, user: CurrentUser):
    task = db.get(Task, task_id)
    if task is None:
        raise not_found("Task")
    if not can_read_task(user, task):
        raise forbidden()
    return task


@router.get("/{task_id}/comments", response_model=list[CommentResponse])
def get_task_comments(task_id: int, db: DbSession, user: CurrentUser):
    task = db.get(Task, task_id)
    if task is None:
        raise not_found("Task")
    if not can_read_task(user, task):
        raise forbidden()
    return db.scalars(visible_comments_query(user).where(Comment.task_id == task_id)).all()


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, data: TaskUpdate, db: DbSession, user: WriterUser):
    task = db.get(Task, task_id)
    if task is None:
        raise not_found("Task")
    if not can_modify_task(user, task):
        raise forbidden()

    changes = to_db_values(data.model_dump(exclude_unset=True))
    if "user_id" in changes:
        if not is_admin(user) and changes["user_id"] != user.id:
            raise forbidden("Only admin can reassign tasks")
        _check_assignee(db, user, changes["user_id"])
    if "project_id" in changes:
        if changes["project_id"] is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="project_id is required")
        _check_project(db, user, changes["project_id"])

    for key, value in changes.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession, user: WriterUser):
    task = db.get(Task, task_id)
    if task is None:
        raise not_found("Task")
    if not can_modify_task(user, task):
        raise forbidden()
    db.delete(task)
    db.commit()
