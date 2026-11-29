"""יצירת משתמש עם תפקיד (בעיקר המנהל הראשון).

הרשמה דרך ה-API נותנת תמיד הרשאת 'user', ולכן את המנהל הראשון יוצרים מכאן.

דוגמאות:
    python create_admin.py --email admin@example.com --password Admin123 --name "Admin"
    python create_admin.py --email sec@example.com --password Secret123 --name "Secretary" --role secretary
"""
import argparse

from sqlalchemy import func, select

from database import SessionLocal
from enums import Role
from models import User
from security import hash_password


def create_user(email: str, password: str, name: str, role: str) -> None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(func.lower(User.email) == email.lower()))
        if user:
            # אם קיים - מעדכנים תפקיד וסיסמה
            user.role = role
            user.hashed_password = hash_password(password)
            user.is_active = True
            action = "updated"
        else:
            user = User(name=name, email=email.lower(), hashed_password=hash_password(password), role=role)
            db.add(user)
            action = "created"
        db.commit()
        print(f"User {email} {action} with role '{role}' (id={user.id})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an admin / secretary / user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--name", default="Admin")
    parser.add_argument("--role", default=Role.admin.value, choices=[r.value for r in Role])
    args = parser.parse_args()
    if len(args.password) < 6:
        parser.error("password must be at least 6 characters")
    create_user(args.email, args.password, args.name, args.role)


if __name__ == "__main__":
    main()
