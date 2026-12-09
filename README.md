# Task API (SQLite)

A CRUD task API built with FastAPI. Tasks are stored in a SQLite database
(`tasks.db`), so they survive server restarts.

## Why SQLite
- The whole database is a single file, with no server to install or run.
- Zero setup: the file and table are created automatically on first run.
- Data survives restarts, unlike the in-memory list from Assignment 1.

## Run it
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
```
The server starts at http://127.0.0.1:8000 (docs at /docs).

## The database
`tasks.db` is created automatically on first start, with a `tasks` table
(`id`, `title`, `done`) and three example tasks, added only if the table is
empty. It is git-ignored, so every clone starts fresh.

## Endpoints
- `GET /tasks`
- `GET /tasks/{id}`
- `POST /tasks`
- `PUT /tasks/{id}`
- `DELETE /tasks/{id}`

All queries use `?` placeholders, so user input is never put into the SQL text.

## DB Browser
![tasks.db open in DB Browser](db-browser.png)

## Example SQL
```sql
SELECT COUNT(*) FROM tasks;
```
<what it returned, e.g. "It returned 3, the number of rows in tasks.">
