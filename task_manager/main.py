"""נקודת הכניסה של האפליקציה.

הרצה:  uvicorn main:app --reload
תיעוד: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI

from routers import auth_routes, comments, projects, tasks, users

app = FastAPI(
    title="Team Task Manager API",
    description="מערכת לניהול משימות של צוות פיתוח: משתמשים, פרויקטים, משימות והערות. "
                "מאובטחת עם JWT והרשאות לפי תפקיד (admin / secretary / user).",
    version="1.0.0",
)

app.include_router(auth_routes.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(comments.router)


@app.get("/", tags=["Health"])
def root():
    """בדיקה שהשרת רץ (פתוח לכולם)."""
    return {"message": "Team Task Manager API is running", "docs": "/docs"}
