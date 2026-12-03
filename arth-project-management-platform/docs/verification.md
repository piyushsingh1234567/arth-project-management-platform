# Verification record

Verification was attempted in the build environment on 2026-12-03. Results below distinguish checks that actually ran from checks blocked by unavailable tools or packages.

| Check | Result | Evidence / limitation |
|---|---|---|
| Python source compilation | PASS | `python -m compileall -q app tests alembic` completed successfully using Python 3.13.5. |
| Alembic initial migration | PASS | `DATABASE_URL=sqlite:////tmp/arth_migration_check.db alembic upgrade head` applied `0001_initial_schema` to a fresh SQLite database. |
| Alembic model/migration consistency | PASS | `DATABASE_URL=sqlite:////tmp/arth_migration_check.db alembic check` reported `No new upgrade operations detected.` |
| Backend pytest suite with pinned dependencies | BLOCKED | `python -m pytest -q` could not import `jose`; `python-jose` and `passlib` are declared in `backend/requirements.txt` but are not installed in this environment. Package installation was blocked by unavailable network/DNS. No passing test result is claimed here. |
| React production build | BLOCKED | `npm run build` could not find `vite`; `npm install` timed out because package registry access was unavailable. |
| Docker Compose end-to-end | NOT RUN | Docker CLI is not installed in this environment. PostgreSQL + API + browser workflow therefore remains unverified. |
| GitHub publication | NOT DONE | A GitHub remote/repository requires the candidate's account and explicit publication action. |

## Re-run before submission

From `backend/`, create/activate a virtual environment, install `requirements.txt`, then run:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

From `frontend/`, install packages and build:

```bash
npm install
npm run build
```

From the repository root, configure `.env` with non-placeholder secrets and run:

```bash
docker compose up --build
```

Then test registration/login, project creation, adding a member, task creation/assignment/update/completion/deletion, filters, dashboard data, and denied access for each PBAC policy. Verify persistence after `docker compose down` followed by `docker compose up` (do not use `-v` for this persistence check).

A passing syntax check or SQLite migration does not prove the full PostgreSQL/Docker application works. Do not submit the project as fully verified until the blocked checks have been run successfully in an environment with the required dependencies and Docker.
