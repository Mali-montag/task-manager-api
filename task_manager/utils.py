"""פונקציות עזר קטנות."""
from enum import Enum


def to_db_values(data: dict) -> dict:
    """ממירה ערכי Enum למחרוזות לפני שמירה במסד."""
    return {k: (v.value if isinstance(v, Enum) else v) for k, v in data.items()}
