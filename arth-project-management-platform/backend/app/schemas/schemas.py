from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
from app.models.task import TaskStatus, TaskPriority

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name must contain at least 2 non-space characters")
        return value

class LoginInput(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime | None = None
    updated_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=5000)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Project name must contain at least 2 non-space characters")
        return value

class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=5000)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Project name cannot be null")
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Project name must contain at least 2 non-space characters")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Project description cannot be null")
        return value.strip()

class MemberInput(BaseModel):
    email: EmailStr

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str
    owner_id: int
    owner: UserOut | None = None
    created_at: datetime
    updated_at: datetime | None = None
    members_count: int = 0
    tasks_count: int = 0
    model_config = ConfigDict(from_attributes=True)

class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    assignee_id: int | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Task title must contain at least 2 non-space characters")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Task description is required")
        return value

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    assignee_id: int | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Task title cannot be null")
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Task title must contain at least 2 non-space characters")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Task description cannot be null")
        value = value.strip()
        if not value:
            raise ValueError("Task description is required")
        return value

    @field_validator("priority")
    @classmethod
    def require_priority(cls, value: TaskPriority | None) -> TaskPriority:
        if value is None:
            raise ValueError("Priority cannot be null")
        return value

    @field_validator("status")
    @classmethod
    def require_status(cls, value: TaskStatus | None) -> TaskStatus:
        if value is None:
            raise ValueError("Status cannot be null")
        return value

class TaskOut(BaseModel):
    id: int
    project_id: int
    title: str
    description: str
    created_by: int
    creator: UserOut | None = None
    assignee_id: int | None
    assignee: UserOut | None = None
    priority: TaskPriority
    status: TaskStatus
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TaskPageOut(BaseModel):
    items: list[TaskOut]
    page: int
    limit: int
    total: int
    total_pages: int
