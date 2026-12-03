# ARTH Project Management Platform

A Jira/Trello-inspired project and task management application built for the ARTH Python Full Stack Developer assignment. The repository contains a FastAPI backend, React frontend, PostgreSQL database, SQLAlchemy models, Alembic migrations, centralized Policy-Based Access Control (PBAC), automated tests, and Docker Compose configuration.

> **Implementation note:** This is an assignment-ready codebase, not a hosted service. Set your own secrets, install dependencies, run the test suite, and verify the Docker workflow in your environment before submitting it. The repository does not contain a pre-created GitHub remote or fabricated test results.

## Features

- User registration, login, logout, `/me`, bcrypt password hashing, and signed expiring JWT access tokens.
- Project CRUD, automatic owner membership, project member listing, add/remove member operations.
- Task creation, assignment to project members, task details, updates, deletion, status and priority.
- Combined task search, status filter, priority filter, project filter, and pagination.
- Seven centralized PBAC policies; authorization is enforced by the backend, not trusted to the frontend.
- User-scoped dashboard statistics, recent projects, and recent tasks.
- React protected routes, validation, loading/error/empty states, responsive layouts, and API integration.
- PostgreSQL schema and initial Alembic migration; database schema is created by migrations, not application startup.
- Centralized safe exception responses and server-side logging.
- Dockerfiles, health checks, Compose startup ordering, and persistent PostgreSQL volume.
- Pytest unit and API workflow tests; FastAPI Swagger and ReDoc documentation.

## Technology stack

| Layer | Technology |
|---|---|
| Backend/API | Python 3.12, FastAPI, Uvicorn |
| Frontend | React 19, Vite, React Router |
| API client | Axios |
| Database | PostgreSQL 16 |
| ORM / migrations | SQLAlchemy 2, Alembic |
| Authentication | JWT (`python-jose`), bcrypt (`passlib`) |
| Validation | Pydantic / email-validator |
| Tests | Pytest, FastAPI TestClient, HTTPX |
| Containers | Docker, Docker Compose |

## Architecture

```text
Browser (React + Vite)
        | Axios + Bearer JWT
        v
FastAPI routers  ---> Pydantic request/response schemas
        |                         |
        v                         v
Services / SQLAlchemy ORM    Central PBAC policy_engine
        |                    /                  \
        v             project_policies       task_policies
PostgreSQL <--- Alembic migrations
```

Backend modules are separated by responsibility:

- `app/core`: configuration, JWT/password security, exception handlers.
- `app/database`: SQLAlchemy base, engine, and request-scoped sessions.
- `app/models`: User, Project, ProjectMember, Task.
- `app/schemas`: validated request and response contracts.
- `app/routers`: authentication, projects/members, tasks, dashboard endpoints.
- `app/authorization`: the central policy engine and the project/task policy predicates.
- `tests`: PBAC unit tests and API workflow tests.

## Database schema

Four primary tables are created by `backend/alembic/versions/0001_initial_schema.py`:

- **users**: name, unique email, password hash, created/updated timestamps.
- **projects**: name, description, owner foreign key, created/updated timestamps.
- **project_members**: project/user foreign keys, joined timestamp, unique `(project_id, user_id)` constraint.
- **tasks**: project, title, description, creator, nullable assignee, priority, status, due date, timestamps.

Foreign keys and indexes support ownership, membership, task lookup, status, priority, and assignee queries. Project deletion cascades to its membership and task records. The project owner is automatically inserted into `project_members`.

## PBAC: seven mandatory policies

Every protected operation calls `authorize(db, user, action, resource)` in `app/authorization/policy_engine.py`. Policy predicates are kept in `project_policies.py` and `task_policies.py`. Unknown actions are denied by default.

| # | Policy/action | Allow condition |
|---|---|---|
| 1 | `project:view` | Requesting user has a membership row for the project. |
| 2 | `project:update` | Requesting user is the project owner. |
| 3 | `project:delete` | Requesting user is the project owner. |
| 4 | `task:create` | Requesting user is a member of the target project. |
| 5 | `task:update` | Requesting user created the task **or** is its assignee. |
| 6 | `task:delete` | Task status is `Todo` **and** requesting user is the project owner. |
| 7 | `task:complete` | Task has an assignee and non-whitespace title and description. Invalid completion returns HTTP 422. |

Membership administration is an additional owner-only policy (`member:manage`). It is not a substitute for the seven required policies. The project owner cannot be removed. When a member is removed, their task assignments in that project are cleared to prevent stale assignees. Assignees must be members of the project.

## Authentication and logout design

Passwords are bcrypt-hashed and never returned by API responses. JWTs include the user subject, issued-at time, and expiration. Protected APIs validate signature and expiry and load the current user. The frontend stores the short-lived access token in `localStorage` for this assignment's simple browser workflow. **Trade-off:** localStorage is exposed to JavaScript and therefore has greater XSS impact than an HttpOnly Secure cookie. A production deployment should prefer an HttpOnly, Secure, SameSite cookie and appropriate CSRF protection.

Logout is stateless: the frontend calls `POST /api/auth/logout`, then clears the token and user state. The API does not maintain a token denylist, so a copied token remains usable until it expires. The default token lifetime is 60 minutes and can be changed with `ACCESS_TOKEN_EXPIRE_MINUTES`.

## API overview

Swagger UI: `http://localhost:8000/docs`  
ReDoc: `http://localhost:8000/redoc`  
Health: `http://localhost:8000/api/health`

All endpoints below except registration/login/health require `Authorization: Bearer <access_token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Obtain JWT |
| POST | `/api/auth/logout` | Client logout acknowledgement |
| GET | `/api/auth/me` | Current user |
| POST / GET | `/api/projects` | Create / list accessible projects |
| GET / PUT / DELETE | `/api/projects/{project_id}` | Read / update / delete project |
| GET / POST | `/api/projects/{project_id}/members` | List / add members |
| DELETE | `/api/projects/{project_id}/members/{user_id}` | Remove member |
| POST / GET | `/api/projects/{project_id}/tasks` | Create / list project tasks |
| GET / PUT / PATCH / DELETE | `/api/tasks/{task_id}` | Read / replace / partially update / delete task |
| GET | `/api/tasks` | Search, filter, and paginate accessible tasks |
| GET | `/api/dashboard/stats` | User-scoped dashboard statistics |

Task list query parameters can be combined: `search`, `status` (`Todo`, `In Progress`, `Completed`), `priority` (`Low`, `Medium`, `High`), `project_id`, `page`, and `limit` (1–100). The response includes `items`, `page`, `limit`, `total`, and `total_pages`.

JSON API responses use a common envelope: successful responses contain `success`, `message`, and `data`; errors contain `success: false`, `message`, `data: null`, and `errors`. HTTP status conventions include 201 for creation, 204 for deletion, 401 for missing/invalid authentication, 403 for denied PBAC decisions, 404 for missing resources, 409 for duplicate/conflicting data, and 422 for validation failures.

## Environment variables

Copy `.env.example` to `.env` in the repository root before using Docker Compose. Replace the placeholder database password and secret. The Compose `DATABASE_URL` hostname must remain `db` because it is the Docker service name.

| Variable | Purpose |
|---|---|
| `POSTGRES_DB` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `DATABASE_URL` | SQLAlchemy connection URL; use host `db` in Compose |
| `SECRET_KEY` | Long random JWT signing secret |
| `JWT_ALGORITHM` | JWT signing algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed frontend origins |
| `ENVIRONMENT` | Environment label |
| `VITE_API_URL` | Public backend URL used by the frontend build |

For running the backend directly on your host, use `backend/.env.example` as a starting point and change the database hostname from the Docker service `db` to `localhost`.

## Run with Docker Compose (recommended)

1. Install Docker Desktop / Docker Engine with the Compose plugin.
2. From the project root, copy `.env.example` to `.env` and update the placeholder secrets/passwords.
3. Start the stack:

   ```bash
   docker compose up --build
   ```

4. Open:
   - Frontend: `http://localhost:5173`
   - API: `http://localhost:8000`
   - Swagger: `http://localhost:8000/docs`
5. Register two users. Sign in as the first user, create a project, and add the second user by email. Sign in as the second user to create and update tasks.
6. Stop with `docker compose down`. Database data remains in the named `postgres_data` volume. To intentionally delete persisted data, use `docker compose down -v`.

The backend container waits for PostgreSQL health, applies `alembic upgrade head`, and then starts Uvicorn. The backend has a health check; the frontend waits for the backend to become healthy.

## Run locally without Docker

Requirements: Python 3.12+, Node.js 20+, and PostgreSQL 16+.

Backend (from `backend/`):

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Create .env from .env.example and configure DATABASE_URL + SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend (from `frontend/`):

```bash
npm install
# Create .env from .env.example if your API is not at http://localhost:8000
npm run dev
```

Do not use `Base.metadata.create_all()` as a substitute for migrations. The application startup intentionally does not create tables; apply Alembic migrations first.

## Tests

From `backend/` with dependencies installed:

```bash
pip install -r requirements.txt
python -m pytest -q
```

The test suite contains direct policy tests and API workflows for registration/login, duplicate users, invalid credentials, protected endpoints, project visibility, owner-only updates/deletes, member management, task creation, creator/assignee updates, unrelated-user denial, Todo-only owner deletion, completion requirements, combined filters, pagination, and dashboard scoping. Tests use an isolated in-memory SQLite database and do not modify the configured PostgreSQL database.

## Assumptions and trade-offs

1. Project owners are automatically project members.
2. Only project owners can add/remove members and update/delete projects.
3. A project owner cannot be removed from their own project.
4. A task assignee must already be a member of the task's project.
5. Task creators and assignees can update a task; ordinary project membership alone does not grant task update permission.
6. A task can be completed only when an assignee exists and title/description are non-empty after trimming whitespace.
7. Only the project owner can delete a task, and only while its status is `Todo`.
8. Removing a member clears their task assignments in that project.
9. Deleting a project cascades to its members and tasks.
10. Logout clears the client token; server-side JWT revocation is not implemented. Tokens expire after a configurable short lifetime.
11. Active Projects means a project with at least one task whose status is not `Completed`. Pending Tasks means all accessible tasks whose status is not `Completed`. Projects with no tasks are not counted as active.
12. The frontend uses localStorage for the assignment demo; production should use HttpOnly Secure cookies.

## Requirement checklist

| Assignment requirement | Implementation location | Status |
|---|---|---|
| Authentication, password hashing, JWT, protected routes | `backend/app/routers/auth.py`, `core/security.py`, frontend auth context | Included |
| Four relational tables, constraints, indexes, timestamps | `backend/app/models/`, initial Alembic migration | Included |
| Centralized PBAC and all seven policies | `backend/app/authorization/` | Included |
| Project CRUD and member management | `backend/app/routers/projects.py`, project detail UI | Included |
| Task CRUD, assignment, status, priority | `backend/app/routers/tasks.py`, task detail UI | Included |
| Search, filters, combined filters, pagination | `GET /api/tasks`, tasks UI | Included |
| Dashboard statistics and recent lists | dashboard API and React dashboard | Included |
| Swagger / ReDoc | FastAPI OpenAPI | Included |
| Centralized safe exception handling and logging | `backend/app/core/exceptions.py`, `main.py` | Included |
| Alembic initial migration | `backend/alembic/versions/0001_initial_schema.py` | Included; run against fresh PostgreSQL to verify |
| Dockerfiles, Compose, DB health and persistence | root `docker-compose.yml`, backend/frontend Dockerfiles | Included; Docker runtime verification required |
| Pytest unit/API tests | `backend/tests/` | Included; execute locally before submission |
| README and sample environment files | root/backend/frontend | Included |
| GitHub remote and meaningful multi-commit history | Must be created by candidate | Candidate action required |
| Fresh-environment browser + Docker end-to-end run | Must be performed in target environment | Candidate verification required |

## Before submitting

- Run `python -m pytest -q` from `backend/` after installing `requirements.txt`, and resolve any failures.
- Run `docker compose up --build` from a fresh checkout and verify registration, login, project/member/task workflow, dashboard, and all seven PBAC restrictions.
- Verify a fresh database is initialized by the migration and data persists after `docker compose down` / `up` (without `-v`).
- Review the code so you can explain every policy, the JWT/logout trade-off, database relationships, migration, and tests.
- Initialize Git, commit the work in meaningful stages, push to a GitHub repository, and add that repository URL to your submission message.
- Never commit `.env`, real credentials, or secrets.
