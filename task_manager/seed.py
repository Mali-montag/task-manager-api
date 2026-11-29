"""נתוני דוגמה לבדיקה (ולצילומי המסך להגשה).

הרצה (אחרי alembic upgrade head):  python seed.py

נוצרים 4 משתמשים (סיסמה לכולם: Password123):
    admin@example.com      - מנהל
    secretary@example.com  - מזכיר
    sara@example.com       - משתמש
    rivka@example.com      - משתמש
ובנוסף 2 פרויקטים, 4 משימות ו-3 הערות.
הסקריפט בטוח להרצה חוזרת - הוא לא יוצר כפילויות.
"""
from datetime import date, timedelta

from sqlalchemy import select

from database import SessionLocal
from models import Comment, Project, Task, User
from security import hash_password

PASSWORD = "Password123"

USERS = [
    ("Admin", "admin@example.com", "admin", "team_lead"),
    ("Secretary", "secretary@example.com", "secretary", "developer"),
    ("Sara", "sara@example.com", "user", "developer"),
    ("Rivka", "rivka@example.com", "user", "qa"),
]


def main() -> None:
    with SessionLocal() as db:
        users = {}
        for name, email, role, team_role in USERS:
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(
                    name=name, email=email, hashed_password=hash_password(PASSWORD),
                    role=role, team_role=team_role,
                )
                db.add(user)
            users[email] = user
        db.flush()

        if db.scalar(select(Project).limit(1)) is not None:
            db.commit()
            print("Users ready. Projects already exist - skipping sample data.")
            return

        sara, rivka = users["sara@example.com"], users["rivka@example.com"]
        website = Project(name="Website", description="אתר החברה החדש", owner_id=sara.id)
        mobile = Project(name="Mobile App", description="אפליקציה לנייד", owner_id=rivka.id)
        db.add_all([website, mobile])
        db.flush()

        t1 = Task(title="Design home page", status="in_progress", priority="high",
                  user_id=sara.id, project_id=website.id,
                  due_date=date.today() + timedelta(days=7), estimated_hours=10)
        t2 = Task(title="Write login API", status="todo", priority="medium",
                  user_id=sara.id, project_id=website.id, estimated_hours=6)
        t3 = Task(title="Test login screen", status="todo", priority="high",
                  user_id=rivka.id, project_id=mobile.id,
                  due_date=date.today() + timedelta(days=3))
        t4 = Task(title="Fix crash on startup", status="done", priority="low",
                  user_id=rivka.id, project_id=mobile.id, estimated_hours=2)
        db.add_all([t1, t2, t3, t4])
        db.flush()

        db.add_all([
            Comment(content="התחלתי לעבוד על העיצוב", task_id=t1.id, user_id=sara.id),
            Comment(content="נא לבדוק גם במסך קטן", task_id=t1.id, user_id=users["admin@example.com"].id),
            Comment(content="נמצא באג בכפתור ההתחברות", task_id=t3.id, user_id=rivka.id),
        ])
        db.commit()
        print("Sample data created. Password for all users:", PASSWORD)


if __name__ == "__main__":
    main()
