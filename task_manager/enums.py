"""ערכים קבועים שמותרים בשדות."""
from enum import Enum


class Role(str, Enum):
    """תפקיד הרשאה במערכת."""
    admin = "admin"          # מנהל - גישה מלאה לכל דבר
    secretary = "secretary"  # מזכיר - קריאה בלבד של כל הנתונים
    user = "user"            # משתמש - רק הנתונים שלו


class TeamRole(str, Enum):
    """תפקיד בצוות הפיתוח (לא קשור להרשאות)."""
    developer = "developer"
    qa = "qa"
    team_lead = "team_lead"


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
