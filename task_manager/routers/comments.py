"""הערות למשימות. הכותב תמיד נלקח מהטוקן."""
from fastapi import APIRouter, status

from auth import CurrentUser, DbSession, WriterUser
from models import Comment, Task
from permissions import (
    can_modify_comment,
    can_read_comment,
    can_read_task,
    forbidden,
    not_found,
    visible_comments_query,
)
from schemas import CommentCreate, CommentResponse, CommentUpdate

router = APIRouter(prefix="/comments", tags=["Comments"])


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(data: CommentCreate, db: DbSession, user: WriterUser):
    """אפשר להגיב רק על משימה שיש לך גישה אליה."""
    task = db.get(Task, data.task_id)
    if task is None:
        raise not_found("Task")
    if not can_read_task(user, task):
        raise forbidden("You can comment only on your own tasks")

    comment = Comment(content=data.content, task_id=task.id, user_id=user.id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("", response_model=list[CommentResponse])
def list_comments(db: DbSession, user: CurrentUser):
    return db.scalars(visible_comments_query(user)).all()


@router.get("/{comment_id}", response_model=CommentResponse)
def get_comment(comment_id: int, db: DbSession, user: CurrentUser):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise not_found("Comment")
    if not can_read_comment(user, comment):
        raise forbidden()
    return comment


@router.put("/{comment_id}", response_model=CommentResponse)
def update_comment(comment_id: int, data: CommentUpdate, db: DbSession, user: WriterUser):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise not_found("Comment")
    if not can_modify_comment(user, comment):
        raise forbidden()
    comment.content = data.content
    db.commit()
    db.refresh(comment)
    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: DbSession, user: WriterUser):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise not_found("Comment")
    if not can_modify_comment(user, comment):
        raise forbidden()
    db.delete(comment)
    db.commit()
