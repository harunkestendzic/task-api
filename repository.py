import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

# Read the variables from .env into the environment.
load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]


def get_db():
    # dict_row returns each row as a dictionary: row["title"]
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    # "with" commits if everything works, rolls back on an error,
    # and closes the connection in both cases.
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT FALSE
            )
        """)
        row = conn.execute("SELECT COUNT(*) AS count FROM tasks").fetchone()
        if row["count"] == 0:
            conn.cursor().executemany(
                "INSERT INTO tasks (title, done) VALUES (%s, %s)",
                [("Buy milk", False), ("Write report", False), ("Call mom", True)],
            )


def list_tasks():
    with get_db() as conn:
        return conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()


def get_task(task_id):
    with get_db() as conn:
        # (task_id,) is a tuple: the value is sent separately from the SQL.
        return conn.execute(
            "SELECT * FROM tasks WHERE id = %s", (task_id,)
        ).fetchone()
