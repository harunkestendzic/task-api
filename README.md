# Task API (FastAPI + Postgres)

A CRUD task API built with FastAPI. Tasks are stored in a PostgreSQL database,
and Docker Compose runs both the app and the database.

## Run it
You only need Docker.
```
cp .env.example .env
docker compose up
```
The API starts at http://localhost:8000 (docs at /docs). The `tasks` table is
created automatically, with three example tasks added only if it is empty.

Stop it with `docker compose down`. The data is kept in a volume.
`docker compose down -v` deletes it.

## Environment variables
Set these in `.env`, which is git-ignored. See `.env.example`.

| Variable | Used for |
|---|---|
| `POSTGRES_PASSWORD` | Database password used by Docker Compose |
| `DATABASE_URL` | Connection string when running the app without Compose |

Change the password before the first run, because Postgres saves it in the
volume when the database is created.

## Endpoints
| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/` | 200 | |
| GET | `/health` | 200 | |
| GET | `/tasks` | 200 | |
| GET | `/tasks/{id}` | 200 | 404 |
| POST | `/tasks` | 201 | 400 |
| PUT | `/tasks/{id}` | 200 | 400, 404 |
| DELETE | `/tasks/{id}` | 204 | 404 |

All queries use `%s` placeholders, so user input is never put into the SQL text.

## Example request
```
$ curl -i http://localhost:8000/tasks
HTTP/1.1 200 OK
date: Mon, 28 Dec 2026 22:23:51 GMT
server: uvicorn
content-length: 175
content-type: application/json

[{"id":1,"title":"Buy milk","done":false},{"id":2,"title":"Write report","done":false},{"id":3,"title":"Call mom","done":true},{"id":4,"title":"Survive restart","done":false}]
```

## The data in Postgres
![The tasks table in psql](db-screenshot.png)
