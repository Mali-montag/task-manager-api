"""ניהול פרויקטים."""
from fastapi import APIRouter, status

from auth import CurrentUser, DbSession, WriterUser
from models import Project, Task
from permissions import (
    can_modify_project,
    can_read_project,
    forbidden,
    not_found,
    visible_projects_query,
    visible_tasks_query,
)
from schemas import ProjectCreate, ProjectResponse, ProjectUpdate, TaskResponse

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(data: ProjectCreate, db: DbSession, user: WriterUser):
    """היוצר הופך לבעלים של הפרויקט."""
    project = Project(name=data.name, description=data.description, owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectResponse])
def list_projects(db: DbSession, user: CurrentUser):
    return db.scalars(visible_projects_query(user)).all()


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: DbSession, user: CurrentUser):
    project = db.get(Project, project_id)
    if project is None:
        raise not_found("Project")
    if not can_read_project(db, user, project):
        raise forbidden()
    return project


@router.get("/{project_id}/tasks", response_model=list[TaskResponse])
def get_project_tasks(project_id: int, db: DbSession, user: CurrentUser):
    """המשימות של הפרויקט (משתמש רגיל - רק המשימות שלו בו)."""
    project = db.get(Project, project_id)
    if project is None:
        raise not_found("Project")
    if not can_read_project(db, user, project):
        raise forbidden()
    query = visible_tasks_query(user).where(Task.project_id == project_id)
    return db.scalars(query).all()


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, data: ProjectUpdate, db: DbSession, user: WriterUser):
    project = db.get(Project, project_id)
    if project is None:
        raise not_found("Project")
    if not can_modify_project(user, project):
        raise forbidden()
    changes = data.model_dump(exclude_unset=True)
    if changes.get("name") is None:
        changes.pop("name", None)  # שם הוא שדה חובה
    for key, value in changes.items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: DbSession, user: WriterUser):
    """מחיקת פרויקט מוחקת גם את המשימות שלו."""
    project = db.get(Project, project_id)
    if project is None:
        raise not_found("Project")
    if not can_modify_project(user, project):
        raise forbidden()
    db.delete(project)
    db.commit()
