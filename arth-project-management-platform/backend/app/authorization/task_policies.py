"""Task policy predicates used by the central PBAC engine."""
from app.models.task import TaskStatus


def can_update_task(user, task) -> bool:
    return task.created_by == user.id or task.assignee_id == user.id


def can_delete_task(user, task) -> bool:
    return task.status == TaskStatus.TODO and task.project.owner_id == user.id


def can_complete_task(task) -> bool:
    # Required task information is title + description; both must contain non-whitespace text.
    return bool(task.assignee_id and task.title and task.title.strip() and task.description and task.description.strip())
