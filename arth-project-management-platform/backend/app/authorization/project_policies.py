"""Project and membership policy predicates used by the central PBAC engine."""
from app.models.project_member import ProjectMember


def is_project_member(db, user_id: int, project_id: int) -> bool:
    return db.query(ProjectMember.id).filter_by(user_id=user_id, project_id=project_id).first() is not None


def can_view_project(db, user, project) -> bool:
    return is_project_member(db, user.id, project.id)


def can_update_project(user, project) -> bool:
    return project.owner_id == user.id


def can_delete_project(user, project) -> bool:
    return project.owner_id == user.id


def can_manage_members(user, project) -> bool:
    return project.owner_id == user.id


def can_create_task(db, user, project) -> bool:
    return is_project_member(db, user.id, project.id)
