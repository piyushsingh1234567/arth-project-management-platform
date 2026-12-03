from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.project_member import ProjectMember
from app.models.project import Project
from app.models.task import Task, TaskStatus

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats")
def stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    projects = db.query(Project).join(ProjectMember).filter(ProjectMember.user_id == user.id).all()
    project_ids = [p.id for p in projects]
    tasks = db.query(Task).filter(Task.project_id.in_(project_ids)).all() if project_ids else []
    completed = sum(t.status == TaskStatus.COMPLETED for t in tasks)
    active_projects = sum(any(t.project_id == p.id and t.status != TaskStatus.COMPLETED for t in tasks) for p in projects)
    return {"total_projects": len(projects), "active_projects": active_projects,
            "total_tasks": len(tasks), "completed_tasks": completed, "pending_tasks": len(tasks)-completed}
