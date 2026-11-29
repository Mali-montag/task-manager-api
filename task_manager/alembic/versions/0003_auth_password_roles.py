"""auth: hashed_password, role (admin/secretary/user), project owner

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-22 10:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # סיסמה מגובבת. ברירת מחדל זמנית '' כדי שמשתמשים קיימים לא ישברו את המיגרציה,
    # ואחר כך מסירים אותה (משתמש עם '' לא יוכל להתחבר עד שמנהל יאפס לו סיסמה)
    op.add_column(
        "users",
        sa.Column("hashed_password", sa.String(length=255), server_default="", nullable=False),
    )
    op.alter_column("users", "hashed_password", server_default=None)

    # תפקיד הרשאה
    op.add_column(
        "users",
        sa.Column("role", sa.String(length=20), server_default="user", nullable=False),
    )

    # בעלים של פרויקט
    op.add_column("projects", sa.Column("owner_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "projects_owner_id_fkey", "projects", "users", ["owner_id"], ["id"], ondelete="SET NULL"
    )
    op.create_index("ix_projects_owner_id", "projects", ["owner_id"])


def downgrade() -> None:
    op.drop_index("ix_projects_owner_id", table_name="projects")
    op.drop_constraint("projects_owner_id_fkey", "projects", type_="foreignkey")
    op.drop_column("projects", "owner_id")
    op.drop_column("users", "role")
    op.drop_column("users", "hashed_password")
