from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.schemas.schemas import ProjectCreate, ProjectUpdate, ProjectOut, MemberInput, UserOut
from app.authorization.policy_engine import authorize, is_member

router = APIRouter(prefix="/api/projects", tags=["Projects"])

@router.post("", response_model=ProjectOut, status_code=201)
def create_project(data: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = Project(name=data.name.strip(), description=data.description, owner_id=user.id)
    db.add(project); db.flush()
    db.add(ProjectMember(project_id=project.id, user_id=user.id))
    db.commit(); db.refresh(project)
    return project

@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Project).join(ProjectMember).filter(ProjectMember.user_id == user.id).all()

@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "project:view", project)
    return project

@router.put("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, data: ProjectUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "project:update", project)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    db.commit(); db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "project:delete", project)
    db.delete(project); db.commit()
    return Response(status_code=204)

@router.get("/{project_id}/members", response_model=list[UserOut])
def list_members(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "project:view", project)
    return [m.user for m in project.members]

@router.post("/{project_id}/members", response_model=UserOut, status_code=201)
def add_member(project_id: int, data: MemberInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "member:manage", project)
    target = db.query(User).filter_by(email=data.email.lower()).first()
    if not target: raise HTTPException(404, "User not found; ask them to register first")
    if is_member(db, target.id, project.id): raise HTTPException(409, "User is already a project member")
    db.add(ProjectMember(project_id=project.id, user_id=target.id)); db.commit()
    return target

@router.delete("/{project_id}/members/{user_id}", status_code=204)
def remove_member(project_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    authorize(db, user, "member:manage", project)
    if user_id == project.owner_id: raise HTTPException(400, "Project owner cannot be removed")
    membership = db.query(ProjectMember).filter_by(project_id=project_id, user_id=user_id).first()
    if not membership: raise HTTPException(404, "Membership not found")
    # Unassign tasks assigned to the removed member to avoid stale assignments.
    for task in project.tasks:
        if task.assignee_id == user_id: task.assignee_id = None
    db.delete(membership); db.commit()
    return Response(status_code=204)
