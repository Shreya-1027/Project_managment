from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum
from uuid import UUID


class AppRole(str, Enum):
    MANAGER = "manager"
    TEAM_LEADER = "team-leader"
    DEVELOPER = "developer"


class UserRole(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskStatus(str, Enum):
    DRAFT = "draft"
    TODO = "todo"
    APPROVED = "approved"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in-progress"
    REVIEW = "review"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    DONE = "done"


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ON_HOLD = "on-hold"
    ARCHIVED = "archived"


# Auth Schemas
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=6)
    app_role: AppRole = AppRole.DEVELOPER
    avatar: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar: Optional[str] = None
    app_role: Optional[AppRole] = None
    active: Optional[bool] = None


class UserResponse(BaseModel):
    id: str | UUID
    name: str
    email: str
    avatar: Optional[str]
    role: str
    app_role: AppRole
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserDetailResponse(UserResponse):
    tasks: Optional[List['TaskResponse']] = []
    projects: Optional[List['ProjectResponse']] = []


# Label Schemas
class LabelCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    color: str = Field(..., pattern="^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$")
    category: Optional[str] = None


class LabelUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
    category: Optional[str] = None


class LabelResponse(BaseModel):
    id: str | UUID
    name: str
    color: str
    category: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Template Schemas
class TemplateTaskCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    estimated_time: Optional[str] = None
    suggested_role: Optional[AppRole] = None
    order: int = 0


class TemplateTaskResponse(BaseModel):
    id: str | UUID
    name: str
    description: Optional[str]
    priority: str
    estimated_time: Optional[str]
    suggested_role: Optional[str]
    order: int

    class Config:
        from_attributes = True


class TemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    tasks: Optional[List[TemplateTaskCreate]] = []
    is_public: bool = False


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None


class TemplateResponse(BaseModel):
    id: str | UUID
    name: str
    description: Optional[str]
    is_public: bool
    tasks: List[TemplateTaskResponse]
    created_at: datetime

    class Config:
        from_attributes = True


# Task Schemas
class TaskDependency(BaseModel):
    task_id: str
    type: str = Field(..., pattern="^(before|after)$")
    offset: int = 0


class TaskCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    project_id: str
    priority: TaskPriority = TaskPriority.MEDIUM
    parent_id: Optional[str] = None
    is_milestone: bool = False
    estimated_time: Optional[str] = None
    suggested_role: Optional[AppRole] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    dependency_data: Optional[TaskDependency] = None
    label_ids: Optional[List[str]] = []
    assignee_ids: Optional[List[str]] = []

    @field_validator('start_date', 'end_date', mode='before')
    @classmethod
    def parse_datetime(cls, v):
        if v is None:
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            # Handle date-only format (YYYY-MM-DD)
            if 'T' not in v and ' ' not in v and '_' not in v:
                try:
                    return datetime.fromisoformat(v + 'T00:00:00')
                except:
                    pass
            # Try standard ISO format
            try:
                return datetime.fromisoformat(v)
            except:
                pass
        return v


class TaskUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_milestone: Optional[bool] = None
    estimated_time: Optional[str] = None
    suggested_role: Optional[AppRole] = None
    dependency_data: Optional[TaskDependency] = None
    label_ids: Optional[List[str]] = None
    assignee_ids: Optional[List[str]] = None

    @field_validator('start_date', 'end_date', mode='before')
    @classmethod
    def parse_datetime(cls, v):
        if v is None:
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            # Handle date-only format (YYYY-MM-DD)
            if 'T' not in v and ' ' not in v and '_' not in v:
                try:
                    return datetime.fromisoformat(v + 'T00:00:00')
                except:
                    pass
            # Try standard ISO format
            try:
                return datetime.fromisoformat(v)
            except:
                pass
        return v


class TaskResponse(BaseModel):
    id: str | UUID
    name: str
    description: Optional[str]
    status: str
    priority: str
    project_id: str | UUID
    parent_id: Optional[str | UUID]
    is_milestone: bool
    is_deleted: bool
    ai_generated: bool
    estimated_time: Optional[str]
    suggested_role: Optional[str]
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    dependency_data: Optional[dict] = None
    assignees: List[UserResponse]
    labels: List[LabelResponse]
    created_at: datetime
    updated_at: datetime

    @field_validator('estimated_time', mode='before')
    @classmethod
    def convert_estimated_time(cls, v):
        if v is None:
            return None
        # Convert int or any type to string
        if not isinstance(v, str):
            return str(v)
        return v

    class Config:
        from_attributes = True
        use_enum_values = True


class TaskDetailResponse(TaskResponse):
    subtasks: Optional[List['TaskResponse']] = []
    creator: UserResponse


# Project Schemas
class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: ProjectStatus = ProjectStatus.ACTIVE
    template_id: Optional[str] = None  # Template to use for this project
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    label_ids: Optional[List[str]] = []
    team_member_ids: Optional[List[str]] = []


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None
    template_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    label_ids: Optional[List[str]] = None
    team_member_ids: Optional[List[str]] = None


class ProjectResponse(BaseModel):
    id: str | UUID
    name: str
    description: Optional[str]
    status: str
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    progress: int
    has_ai_tasks: bool
    template_id: Optional[str | UUID]
    created_at: datetime
    updated_at: datetime
    archived_at: Optional[datetime] = None
    archived_by: Optional[str] = None  # User ID

    class Config:
        from_attributes = True
        use_enum_values = True


class ProjectDetailResponse(ProjectResponse):
    tasks: List[TaskResponse]
    labels: List[LabelResponse]
    team_members: List[UserResponse]
    creator: UserResponse
    archiver: Optional[UserResponse] = None
    template: Optional[TemplateResponse] = None


# Permission Schemas
class PermissionCreate(BaseModel):
    user_id: str
    resource: str = Field(..., min_length=1)
    read: bool = False
    write: bool = False
    admin: bool = False


class PermissionUpdate(BaseModel):
    read: Optional[bool] = None
    write: Optional[bool] = None
    admin: Optional[bool] = None


class PermissionResponse(BaseModel):
    id: str | UUID
    user_id: str | UUID
    resource: str
    read: bool
    write: bool
    admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Activity Schemas
class ActivityResponse(BaseModel):
    id: str | UUID
    type: str
    message: str
    user_id: str | UUID
    project_id: Optional[str | UUID]
    task_id: Optional[str | UUID]
    meta_data: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Notification Schemas
class NotificationResponse(BaseModel):
    id: str | UUID
    user_id: str | UUID
    message: str
    read: bool
    notification_type: Optional[str]
    related_id: Optional[str | UUID]
    related_type: Optional[str]
    created_at: datetime
    read_at: Optional[datetime]

    class Config:
        from_attributes = True


class NotificationUpdate(BaseModel):
    read: bool


# Token Schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    user_id: str
    email: str
    exp: datetime


# AI Schemas
class AiTaskGenerationRequest(BaseModel):
    project_id: str
    prompt: str = Field(..., min_length=10, max_length=2000)
    number_of_tasks: int = Field(default=5, ge=1, le=20)
    suggested_role: Optional[AppRole] = None


class AiTaskGenerationResponse(BaseModel):
    tasks: List[TaskCreate]
    total_generated: int


UserDetailResponse.model_rebuild()
TaskDetailResponse.model_rebuild()
ProjectDetailResponse.model_rebuild()