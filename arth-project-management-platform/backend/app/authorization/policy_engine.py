"""Single authorization entry point: authorize(db, user, action, resource)."""
from fastapi import HTTPException
from app.authorization import project_policies, task_policies


def is_member(db, user_id: int, project_id: int) -> bool:
    return project_policies.is_project_member(db, user_id, project_id)


def authorize(db, user, action: str, resource):
    policies = {
        "project:view": lambda: project_policies.can_view_project(db, user, resource),
        "project:update": lambda: project_policies.can_update_project(user, resource),
        "project:delete": lambda: project_policies.can_delete_project(user, resource),
        "member:manage": lambda: project_policies.can_manage_members(user, resource),
        "task:create": lambda: project_policies.can_create_task(db, user, resource),
        "task:update": lambda: task_policies.can_update_task(user, resource),
        "task:delete": lambda: task_policies.can_delete_task(user, resource),
        "task:complete": lambda: task_policies.can_complete_task(resource),
    }
    policy = policies.get(action)
    if policy is None:
        raise HTTPException(status_code=403, detail="No authorization policy is defined for this action")
    if not policy():
        if action == "task:complete":
            raise HTTPException(status_code=422, detail="A task needs an assignee, a title and a description before it can be completed.")
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    return True
