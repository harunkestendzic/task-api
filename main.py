from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.exceptions import RequestValidationError

import repository

app = FastAPI()

repository.init_db()


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"error": "invalid request body"},
    )


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


@app.get("/")
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    return repository.list_tasks()


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = repository.get_task(task_id)
    if task is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    return task


@app.post("/tasks")
def create_task(body: TaskCreate):
    title = body.title.strip()
    if not title:
        return JSONResponse(
            status_code=400,
            content={"error": "title must not be empty"},
        )
    task = repository.create_task(title)
    return JSONResponse(status_code=201, content=task)


@app.put("/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdate):
    task = repository.get_task(task_id)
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
    title = task["title"]
    done = task["done"]
    if body.title is not None:
        title = body.title.strip()
        if not title:
            return JSONResponse(
                status_code=400,
                content={"error": "title must not be empty"},
            )
    if body.done is not None:
        done = body.done
    return repository.update_task(task_id, title, done)


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if not repository.delete_task(task_id):
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    return Response(status_code=204)
