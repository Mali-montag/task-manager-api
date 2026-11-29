-- =========================================================
-- יצירת הטבלאות של מערכת ניהול המשימות (PostgreSQL)
-- הדרך המומלצת היא Alembic:  alembic upgrade head
-- הקובץ הזה מיועד לתיעוד / יצירה ידנית ב-pgAdmin או psql.
-- (אם משתמשים בקובץ הזה, לא להריץ גם מיגרציות על אותו מסד)
-- =========================================================

CREATE TABLE users (
    id               SERIAL PRIMARY KEY,
    name             VARCHAR(100) NOT NULL,
    email            VARCHAR(255) NOT NULL,
    hashed_password  VARCHAR(255) NOT NULL,
    role             VARCHAR(20)  NOT NULL DEFAULT 'user',       -- admin / secretary / user
    team_role        VARCHAR(20)  NOT NULL DEFAULT 'developer',  -- developer / qa / team_lead
    is_active        BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX ix_users_id ON users (id);
CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE TABLE projects (
    id           SERIAL PRIMARY KEY,
    name         VARCHAR(200) NOT NULL,
    description  TEXT,
    owner_id     INTEGER REFERENCES users (id) ON DELETE SET NULL,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX ix_projects_id ON projects (id);
CREATE INDEX ix_projects_owner_id ON projects (owner_id);

CREATE TABLE tasks (
    id               SERIAL PRIMARY KEY,
    title            VARCHAR(200) NOT NULL,
    description      TEXT,
    status           VARCHAR(20)  NOT NULL DEFAULT 'todo',    -- todo / in_progress / done
    priority         VARCHAR(20)  NOT NULL DEFAULT 'medium',  -- low / medium / high
    user_id          INTEGER REFERENCES users (id) ON DELETE SET NULL,
    project_id       INTEGER NOT NULL REFERENCES projects (id) ON DELETE CASCADE,
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT now(),
    due_date         DATE,
    estimated_hours  INTEGER
);
CREATE INDEX ix_tasks_id ON tasks (id);
CREATE INDEX ix_tasks_user_id ON tasks (user_id);
CREATE INDEX ix_tasks_project_id ON tasks (project_id);

CREATE TABLE comments (
    id          SERIAL PRIMARY KEY,
    content     TEXT    NOT NULL,
    task_id     INTEGER NOT NULL REFERENCES tasks (id) ON DELETE CASCADE,
    user_id     INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_comments_id ON comments (id);
CREATE INDEX ix_comments_task_id ON comments (task_id);
CREATE INDEX ix_comments_user_id ON comments (user_id);
