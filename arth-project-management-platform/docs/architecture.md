# Architecture and design notes

## Request lifecycle

1. React validates the form and sends an Axios request.
2. FastAPI validates input with Pydantic and resolves the JWT bearer dependency for protected routes.
3. The router loads the requested resource through a SQLAlchemy session.
4. The router calls the centralized `authorize(db, user, action, resource)` function before protected business operations.
5. The policy engine delegates to project/task predicates. Unknown actions deny by default.
6. SQLAlchemy persists the change in PostgreSQL; Pydantic serializes the response.
7. Central exception handlers return safe messages while logging technical details server-side.

## Relationship overview

- User 1:N Project (owner)
- User M:N Project through ProjectMember
- Project 1:N Task
- User 1:N Task (creator)
- User 1:N Task (assignee, nullable)

## Policy matrix

| Action | Resource | Policy |
|---|---|---|
| project:view | Project | Project member |
| project:update | Project | Project owner |
| project:delete | Project | Project owner |
| task:create | Project | Project member |
| task:update | Task | Creator OR assignee |
| task:delete | Task | Project owner AND status Todo |
| task:complete | Task state | Assignee exists AND title/description are nonblank |
| member:manage | Project | Project owner |

## Operational decisions

- Schema changes are versioned with Alembic. The backend container applies migrations before Uvicorn starts.
- PostgreSQL is persisted in a named Compose volume.
- Access tokens are stateless and short-lived; frontend logout discards them.
- Removed-member task assignments are nulled. Project deletion cascades to project memberships and tasks.
- Active Projects = projects with at least one non-completed task. Pending Tasks = accessible tasks not completed.
