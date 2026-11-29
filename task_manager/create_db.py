"""יצירת הטבלאות ישירות מהמודלים (בלי Alembic).

הדרך המומלצת היא:   alembic upgrade head
הסקריפט הזה שימושי רק לבדיקה מהירה על מסד ריק.
שימי לב: לא להריץ גם את זה וגם מיגרציות על אותו מסד נתונים.

הרצה:  python create_db.py
"""
from database import Base, engine
import models  # noqa: F401  - טוען את כל המודלים כדי שהטבלאות יירשמו


def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("Tables created:", ", ".join(Base.metadata.tables.keys()))


if __name__ == "__main__":
    main()
