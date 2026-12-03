from math import ceil
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task, TaskStatus, TaskPriority
from app.schemas.schemas import TaskCreate, TaskUpdate, TaskOut, TaskPageOut
from app.authorization.policy_engine import authorize

router = APIRouter(tags=["Tasks"])

@router.post("/api/projects/{project_id}/tasks", response_model=TaskOut, status_code=201)
def create_task(project_id: int, data: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "task:create", project)
    if data.assignee_id is not None:
        if not db.query(ProjectMember).filter_by(project_id=project_id, user_id=data.assignee_id).first():
            raise HTTPException(422, "Assignee must be a member of this project")
    task = Task(project_id=project_id, created_by=user.id, **data.model_dump())
    db.add(task); db.commit(); db.refresh(task)
    return task

@router.get("/api/projects/{project_id}/tasks", response_model=list[TaskOut])
def project_tasks(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "project:view", project)
    return db.query(Task).filter_by(project_id=project_id).order_by(Task.created_at.desc()).all()

@router.get("/api/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task: raise HTTPException(404, "Task not found")
    authorize(db, user, "project:view", task.project)
    return task

@router.put("/api/tasks/{task_id}", response_model=TaskOut)
@router.patch("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task: raise HTTPException(404, "Task not found")
    authorize(db, user, "project:view", task.project)
    authorize(db, user, "task:update", task)
    updates = data.model_dump(exclude_unset=True)
    if updates.get("assignee_id") is not None:
        if not db.query(ProjectMember).filter_by(project_id=task.project_id, user_id=updates["assignee_id"]).first():
            raise HTTPException(422, "Assignee must be a member of this project")
    if updates.get("status") == TaskStatus.COMPLETED or updates.get("status") == "Completed":
        # Evaluate completion against the resulting state, not stale values.
        candidate = type("Candidate", (), {
            "assignee_id": updates.get("assignee_id", task.assignee_id),
            "title": updates.get("title", task.title),
            "description": updates.get("description", task.description)
        })()
        authorize(db, user, "task:complete", candidate)
    for key, value in updates.items(): setattr(task, key, value)
    db.commit(); db.refresh(task)
    return task

@router.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task: raise HTTPException(404, "Task not found")
    authorize(db, user, "project:view", task.project)
    authorize(db, user, "task:delete", task)
    db.delete(task); db.commit()
    return None

@router.get("/api/tasks", response_model=TaskPageOut)
def search_tasks(search: str | None = None, status: TaskStatus | None = None, priority: str | None = None,
                 project_id: int | None = None, page: int = 1, limit: int = 10,
                 db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if page < 1 or limit < 1 or limit > 100: raise HTTPException(422, "page must be positive and limit must be 1–100")
    query = db.query(Task).join(ProjectMember, ProjectMember.project_id == Task.project_id).filter(ProjectMember.user_id == user.id)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(Task.title.ilike(term), Task.description.ilike(term)))
    if status: query = query.filter(Task.status == status)
    if priority:
        try:
            priority_value = TaskPriority(priority)
        except ValueError:
            raise HTTPException(422, "Invalid priority")
        query = query.filter(Task.priority == priority_value)
    if project_id is not None: query = query.filter(Task.project_id == project_id)
    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return {"items": tasks, "page": page, "limit": limit, "total": total, "total_pages": ceil(total/limit) if total else 0}
