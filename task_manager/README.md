# Team Task Manager API

מערכת API לניהול משימות של צוות פיתוח: **משתמשים, פרויקטים, משימות והערות**.

נבנתה עם **FastAPI**, **PostgreSQL**, **SQLAlchemy**, **Alembic** (מיגרציות), **bcrypt** (גיבוב סיסמאות) ו-**JWT** (אימות והרשאות).

---

## תכונות

- CRUD מלא למשתמשים, פרויקטים, משימות והערות
- הרשמה והתחברות. הסיסמאות נשמרות כ-hash של bcrypt ולא כטקסט גלוי
- JWT עם access token (30 דקות) ו-refresh token (7 ימים)
- **כל** הקריאות מוגנות בטוקן (חוץ מהרשמה, התחברות ו-`/`)
- הרשאות לפי תפקיד (RBAC) ובדיקת בעלות על המשאב
- מיגרציות עם Alembic (3 מיגרציות שמתעדות את התפתחות המסד)
- שינוי סיסמה, חסימת משתמש לא פעיל, ומחיקת משתמש ע"י מנהל בלבד

---

## תפקידים והרשאות

| תפקיד | מה מותר |
|---|---|
| **admin** (מנהל) | גישה מלאה לכל דבר: קריאה, יצירה, עדכון ומחיקה של כל הנתונים, וניהול משתמשים ותפקידים |
| **secretary** (מזכיר) | קריאה של **כל** הנתונים. כל ניסיון לשנות משהו מחזיר `403` |
| **user** (משתמש) | רק **הנתונים שלו**: משימות שהוא אחראי עליהן, פרויקטים שיצר או שיש לו בהם משימה, והערות שכתב או שנכתבו על המשימות שלו |

- הרשמה דרך `/auth/register` נותנת **תמיד** תפקיד `user`. אי אפשר לבחור תפקיד בהרשמה.
- את המנהל הראשון יוצרים עם הסקריפט `create_admin.py` (הסבר בהמשך).
- בנוסף לתפקיד ההרשאה יש שדה `team_role` (תפקיד בצוות: `developer` / `qa` / `team_lead`). הוא לא משפיע על הרשאות.

**קודי שגיאה:**
- `401 Unauthorized`: אין טוקן, או שהטוקן לא תקין או פג תוקף ("מי את?")
- `403 Forbidden`: את מחוברת, אבל אין לך הרשאה לפעולה הזו ("מה מותר לך?")

---

## מבנה הפרויקט

```
task_manager/
├── main.py              # יצירת האפליקציה וחיבור ה-routers
├── config.py            # הגדרות מקובץ .env
├── database.py          # חיבור ל-PostgreSQL (engine, session, get_db)
├── models.py            # טבלאות: User, Project, Task, Comment
├── schemas.py           # סכמות Pydantic (קלט/פלט)
├── enums.py             # ערכים קבועים: תפקידים, סטטוס, עדיפות
├── security.py          # bcrypt + יצירת ופענוח JWT
├── auth.py              # get_current_user, require_roles (Dependencies)
├── permissions.py       # כללי הרשאה לפי תפקיד ובעלות
├── utils.py
├── routers/
│   ├── auth_routes.py   # /auth/...
│   ├── users.py         # /users/...
│   ├── projects.py      # /projects/...
│   ├── tasks.py         # /tasks/...
│   └── comments.py      # /comments/...
├── alembic/             # מיגרציות
│   └── versions/
│       ├── 0001_initial_tables.py
│       ├── 0002_add_fields_and_comments.py
│       └── 0003_auth_password_roles.py
├── alembic.ini
├── create_tables.sql    # קובץ יצירת הטבלאות ב-SQL (לתיעוד או ליצירה ידנית)
├── create_db.py         # יצירת טבלאות מהמודלים בלי Alembic (לבדיקה מהירה)
├── create_admin.py      # יצירת מנהל ראשון
├── seed.py              # נתוני דוגמה
├── test_main.http       # קריאות לבדיקה מהירה
├── sample.env           # דוגמה לקובץ .env
├── requirements.txt
└── pyproject.toml       # Poetry
```

---

## התקנה והרצה

### 1. דרישות מוקדמות
- Python 3.10 ומעלה
- PostgreSQL מותקן ורץ (כולל pgAdmin)

### 2. יצירת מסד נתונים
ב-pgAdmin: לחיצה ימנית על Databases, ואז Create ← Database. שם: `task_manager`.

או ב-psql:
```sql
CREATE DATABASE task_manager;
```

### 3. התקנת ספריות

**עם Poetry:**
```bash
poetry install
```
(בהמשך, כל פקודה מריצים עם `poetry run` לפניה. למשל: `poetry run alembic upgrade head`)

**או עם pip וסביבה וירטואלית:**
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

### 4. קובץ הגדרות `.env`
מעתיקים את `sample.env` לקובץ חדש בשם `.env` ומעדכנים את הסיסמה של PostgreSQL ואת המפתח הסודי:
```bash
copy sample.env .env           # Windows
# cp sample.env .env           # Mac/Linux
```
יצירת מפתח סודי אקראי:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. יצירת הטבלאות עם מיגרציות
```bash
alembic upgrade head
```
פקודות שימושיות נוספות:
```bash
alembic current                                   # באיזו מיגרציה המסד נמצא
alembic history                                   # רשימת כל המיגרציות
alembic revision --autogenerate -m "description"  # מיגרציה חדשה אחרי שינוי ב-models.py
alembic downgrade -1                              # ביטול המיגרציה האחרונה
```

### 6. יצירת משתמשים

**נתוני דוגמה (מומלץ לבדיקה):**
```bash
python seed.py
```
הסקריפט יוצר את המשתמשים הבאים. הסיסמה לכולם היא `Password123`:

| אימייל | תפקיד |
|---|---|
| admin@example.com | admin |
| secretary@example.com | secretary |
| sara@example.com | user |
| rivka@example.com | user |

הוא גם יוצר 2 פרויקטים, 4 משימות ו-3 הערות.

**או יצירת מנהל משלך:**
```bash
python create_admin.py --email admin@mail.com --password Admin123 --name "Admin"
python create_admin.py --email sec@mail.com --password Secret123 --name "Secretary" --role secretary
```

### 7. הרצת השרת
```bash
uvicorn main:app --reload
```
השרת רץ בכתובת: http://127.0.0.1:8000

---

## איך לגשת לקריאות (Swagger)

1. פותחים את **http://127.0.0.1:8000/docs**
2. לוחצים על הכפתור **Authorize** 🔒 למעלה מימין
3. ב-`username` מכניסים **אימייל** (למשל `admin@example.com`), וב-`password` את הסיסמה (`Password123`)
4. לוחצים Authorize. מעכשיו כל קריאה נשלחת עם הטוקן
5. כדי להחליף משתמש: Logout ואז Authorize עם משתמש אחר

אפשר גם להשתמש בקובץ `test_main.http` (PyCharm, או VS Code עם התוסף REST Client), או ב-Postman עם הכותרת:
```
Authorization: Bearer <access_token>
```

---

## רשימת ה-Endpoints

### Auth
| Method | URL | תיאור | מי |
|---|---|---|---|
| POST | `/auth/register` | הרשמה (תמיד תפקיד user) | כולם |
| POST | `/auth/login` | התחברות, מחזירה access ו-refresh token | כולם |
| POST | `/auth/refresh` | טוקנים חדשים לפי refresh token | כולם |
| GET | `/auth/me` | פרטי המשתמשת המחוברת | מחוברים |
| POST | `/auth/change-password` | שינוי סיסמה | מחוברים |

### Users
| Method | URL | admin | secretary | user |
|---|---|---|---|---|
| POST | `/users` | ✅ (עם תפקיד לבחירה) | ❌ 403 | ❌ 403 |
| GET | `/users` | כולם | כולם | רק את עצמו |
| GET | `/users/{id}` | ✅ | ✅ | רק את עצמו |
| PUT | `/users/{id}` | ✅ כל שדה | ❌ 403 | רק את עצמו (שם ו-team_role) |
| DELETE | `/users/{id}` | ✅ (לא את עצמו) | ❌ 403 | ❌ 403 |

### Projects
| Method | URL | admin | secretary | user |
|---|---|---|---|---|
| POST | `/projects` | ✅ | ❌ 403 | ✅ (הופך לבעלים) |
| GET | `/projects` | כולם | כולם | שלו או שיש לו בהם משימה |
| GET | `/projects/{id}` | ✅ | ✅ | אם יש לו גישה |
| GET | `/projects/{id}/tasks` | ✅ | ✅ | רק המשימות שלו |
| PUT | `/projects/{id}` | ✅ | ❌ 403 | רק בעלים |
| DELETE | `/projects/{id}` | ✅ | ❌ 403 | רק בעלים |

### Tasks
| Method | URL | admin | secretary | user |
|---|---|---|---|---|
| POST | `/tasks` | ✅ לכל משתמש | ❌ 403 | ✅ משויכת אליו, בפרויקט שלו |
| GET | `/tasks` | כולן | כולן | רק שלו |
| GET | `/tasks/{id}` | ✅ | ✅ | רק שלו |
| GET | `/tasks/{id}/comments` | ✅ | ✅ | רק משימה שלו |
| PUT | `/tasks/{id}` | ✅ | ❌ 403 | רק שלו |
| DELETE | `/tasks/{id}` | ✅ | ❌ 403 | רק שלו |

סינון: `GET /tasks?status=todo&priority=high&project_id=1`

### Comments
| Method | URL | admin | secretary | user |
|---|---|---|---|---|
| POST | `/comments` | ✅ | ❌ 403 | רק על משימה שלו |
| GET | `/comments` | כולן | כולן | שכתב, או על המשימות שלו |
| GET | `/comments/{id}` | ✅ | ✅ | כנ"ל |
| PUT | `/comments/{id}` | ✅ | ❌ 403 | רק הערה שכתב |
| DELETE | `/comments/{id}` | ✅ | ❌ 403 | רק הערה שכתב |

הכותב של הערה נלקח תמיד מהטוקן, לא מגוף הבקשה.

---

## דוגמאות לבדיקת הרשאות (אחרי `python seed.py`)

| בדיקה | איך | תוצאה |
|---|---|---|
| קריאה שמחזירה נתונים | התחברות כ-`sara@example.com`, ואז `GET /tasks` | `200`, רק המשימות של שרה |
| בלי טוקן | Logout, ואז `GET /tasks` | `401 Unauthorized` |
| משתמש ניגש לנתונים של אחר | כ-sara: `GET /tasks/3` (המשימה של רבקה) | `403 Forbidden` |
| מזכיר מנסה לשנות | כ-secretary: `POST /projects` | `403 Forbidden` |
| משתמש מנסה למחוק משתמש | כ-sara: `DELETE /users/4` | `403 Forbidden` |
| מנהל רואה הכול | כ-admin: `GET /users` | `200`, כל המשתמשים |

---

## אבטחה

- הסיסמאות נשמרות כ-hash של **bcrypt** עם salt אוטומטי (מתחילות ב-`$2b$`)
- ה-hash לא מוחזר אף פעם בתגובה
- `SECRET_KEY` ופרטי המסד נשמרים ב-`.env`, שלא עולה לגיט
- הודעת שגיאה אחידה בהתחברות: לא מגלים אם האימייל קיים
- refresh token לא מתקבל כ-access token (נבדק השדה `type`)
- משתמש עם `is_active = false` לא יכול להתחבר
