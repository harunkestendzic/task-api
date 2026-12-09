import sqlite3

from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.exceptions import RequestValidationError

app = FastAPI()


def get_db():
    conn = sqlite3.connect("tasks.db")  # creates the file if missing
    conn.row_factory = sqlite3.Row  # lets you read columns by name
    return conn


def init_db():
    """Create the tasks table and seed it only if it is empty."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            [("Buy milk", 0), ("Write report", 0), ("Call mom", 1)],
        )
    conn.commit()
    conn.close()


init_db()


def row_to_task(row):
    """Turn a database row into the same shape A1 returned."""
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"error": "invalid request body"},
    )

tasks = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Write report", "done": False},
    {"id": 3, "title": "Call mom", "done": True},
    {"id": 4, "title": "Buy milk", "done": False},
]

next_id = 5


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


def find_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


@app.get("/")
def read_root():
    """Describe the API: its name, version, and endpoints."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health")
def health():
    """Check that the server is running."""
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    """Return all tasks."""
    conn = get_db()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [row_to_task(row) for row in rows]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Return one task by id, or 404 if it doesn't exist."""
    conn = get_db()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if row is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    return row_to_task(row)


@app.post("/tasks")
def create_task(body: TaskCreate):
    """Create a new task. Title is required and must not be empty."""
    title = body.title.strip()
    if not title:
        return JSONResponse(
            status_code=400,
            content={"error": "title must not be empty"},
        )
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)", (title, 0)
    )
    conn.commit()
    conn.close()
    task = {"id": cursor.lastrowid, "title": title, "done": False}
    return JSONResponse(status_code=201, content=task)


@app.put("/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdate):
    """Update a task's title and/or done flag. Send at least one field."""
    task = find_task(task_id)
    if task is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    if body.title is None and body.done is None:
        return JSONResponse(
            status_code=400,
            content={"error": "send at least one of: title, done"},
        )
    if body.title is not None:
        title = body.title.strip()
        if not title:
            return JSONResponse(
                status_code=400,
                content={"error": "title must not be empty"},
            )
        task["title"] = title
    if body.done is not None:
        task["done"] = body.done
    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Delete a task by id. Returns 204 on success, 404 if not found."""
    task = find_task(task_id)
    if task is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    tasks.remove(task)
    return Response(status_code=204)