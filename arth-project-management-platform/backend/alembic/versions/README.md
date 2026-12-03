The initial schema migration is committed as `0001_initial_schema.py`.

Apply it to the configured database with:

```bash
cd backend
alembic upgrade head
```

To verify that model metadata and committed migrations are in sync:

```bash
alembic check
```

The backend container runs `alembic upgrade head` before starting Uvicorn. Application startup intentionally does not call `Base.metadata.create_all()`; the test fixture uses `create_all()` only to prepare an isolated in-memory SQLite database.
