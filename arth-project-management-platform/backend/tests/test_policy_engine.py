from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.authorization.policy_engine import authorize
from app.models.task import TaskStatus

class FakeDB:
    def __init__(self, member=True): self.member = member
    def query(self, model): return self
    def filter_by(self, **kwargs): return self
    def first(self): return object() if self.member else None

def test_member_can_view_project():
    project = SimpleNamespace(id=5, owner_id=1)
    assert authorize(FakeDB(True), SimpleNamespace(id=2), "project:view", project)

def test_non_member_cannot_view_project():
    with pytest.raises(HTTPException) as exc:
        authorize(FakeDB(False), SimpleNamespace(id=2), "project:view", SimpleNamespace(id=5))
    assert exc.value.status_code == 403

def test_only_owner_can_update_project():
    assert authorize(FakeDB(), SimpleNamespace(id=1), "project:update", SimpleNamespace(owner_id=1))
    with pytest.raises(HTTPException):
        authorize(FakeDB(), SimpleNamespace(id=2), "project:update", SimpleNamespace(owner_id=1))

def test_task_creator_can_update():
    task = SimpleNamespace(created_by=7, assignee_id=8)
    assert authorize(FakeDB(), SimpleNamespace(id=7), "task:update", task)

def test_task_assignee_can_update():
    task = SimpleNamespace(created_by=7, assignee_id=8)
    assert authorize(FakeDB(), SimpleNamespace(id=8), "task:update", task)

def test_only_owner_deletes_todo_task():
    project = SimpleNamespace(owner_id=1)
    task = SimpleNamespace(status=TaskStatus.TODO, project=project)
    assert authorize(FakeDB(), SimpleNamespace(id=1), "task:delete", task)
    with pytest.raises(HTTPException):
        authorize(FakeDB(), SimpleNamespace(id=2), "task:delete", task)

def test_completion_requires_assignee_and_details():
    valid = SimpleNamespace(assignee_id=2, title="Task", description="Details")
    assert authorize(FakeDB(), SimpleNamespace(id=3), "task:complete", valid)
    invalid = SimpleNamespace(assignee_id=None, title="Task", description="Details")
    with pytest.raises(HTTPException):
        authorize(FakeDB(), SimpleNamespace(id=3), "task:complete", invalid)

def test_only_project_owner_can_delete_project():
    project = SimpleNamespace(owner_id=1)
    assert authorize(FakeDB(), SimpleNamespace(id=1), "project:delete", project)
    with pytest.raises(HTTPException) as exc:
        authorize(FakeDB(), SimpleNamespace(id=2), "project:delete", project)
    assert exc.value.status_code == 403


def test_only_project_members_can_create_tasks():
    project = SimpleNamespace(id=5)
    assert authorize(FakeDB(True), SimpleNamespace(id=2), "task:create", project)
    with pytest.raises(HTTPException):
        authorize(FakeDB(False), SimpleNamespace(id=3), "task:create", project)


def test_unrelated_user_cannot_update_task():
    task = SimpleNamespace(created_by=7, assignee_id=8)
    with pytest.raises(HTTPException) as exc:
        authorize(FakeDB(), SimpleNamespace(id=9), "task:update", task)
    assert exc.value.status_code == 403


def test_in_progress_task_cannot_be_deleted():
    task = SimpleNamespace(status=TaskStatus.IN_PROGRESS, project=SimpleNamespace(owner_id=1))
    with pytest.raises(HTTPException) as exc:
        authorize(FakeDB(), SimpleNamespace(id=1), "task:delete", task)
    assert exc.value.status_code == 403


def test_completion_rejects_blank_required_fields():
    task = SimpleNamespace(assignee_id=2, title="Task", description="   ")
    with pytest.raises(HTTPException) as exc:
        authorize(FakeDB(), SimpleNamespace(id=2), "task:complete", task)
    assert exc.value.status_code == 422
