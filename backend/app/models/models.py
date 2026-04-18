from sqlalchemy import Column, String, Integer, Boolean, DateTime, Enum, ForeignKey, Text, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
import uuid
from app.database import Base


def enum_values(enum_cls):
    return [member.value for member in enum_cls]


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class AppRole(str, enum.Enum):
    MANAGER = "manager"
    TEAM_LEADER = "team-leader"
    DEVELOPER = "developer"


class TaskStatus(str, enum.Enum):
    DRAFT = "draft"
    TODO = "todo"
    APPROVED = "approved"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in-progress"
    REVIEW = "review"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    DONE = "done"


class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ON_HOLD = "on-hold"
    ARCHIVED = "archived"


class ActivityEventType(str, enum.Enum):
    PROJECT_CREATED = "project_created"
    TASK_UPDATED = "task_updated"
    TASK_DELETED = "task_deleted"
    TASK_CREATED = "task_created"
    USER_ASSIGNED = "user_assigned"
    AI_TASKS_GENERATED = "ai_tasks_generated"
    TASK_APPROVED = "task_approved"
    TASK_REJECTED = "task_rejected"


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    avatar = Column(String(500), nullable=True)
    role = Column(Enum(UserRole, values_callable=enum_values), default=UserRole.MEMBER)
    app_role = Column(Enum(AppRole, values_callable=enum_values), default=AppRole.DEVELOPER)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tasks = relationship("Task", secondary="user_task_mapping", back_populates="assignees")
    projects = relationship("Project", secondary="project_user_mapping", back_populates="team_members")
    permissions = relationship("Permission", back_populates="user", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="user")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(ProjectStatus, values_callable=enum_values), default=ProjectStatus.ACTIVE)
    template_id = Column(String, ForeignKey("templates.id"), nullable=True)  # Template used to create this project
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    progress = Column(Integer, default=0)
    has_ai_tasks = Column(Boolean, default=False)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    archived_by = Column(String, ForeignKey("users.id"), nullable=True)  # Who archived this project
    archived_at = Column(DateTime, nullable=True)  # When was it archived
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    labels = relationship("Label", secondary="label_project_mapping", back_populates="projects", lazy="selectin")
    team_members = relationship("User", secondary="project_user_mapping", back_populates="projects", lazy="selectin")
    creator = relationship("User", foreign_keys=[created_by], lazy="selectin")
    archiver = relationship("User", foreign_keys=[archived_by], lazy="selectin")
    template = relationship("Template", foreign_keys=[template_id], lazy="selectin")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus, values_callable=enum_values), default=TaskStatus.DRAFT)
    priority = Column(Enum(TaskPriority, values_callable=enum_values), default=TaskPriority.MEDIUM)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    parent_id = Column(String, ForeignKey("tasks.id"), nullable=True)
    is_milestone = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    ai_generated = Column(Boolean, default=False)
    estimated_time = Column(String(50), nullable=True)  # e.g., "5 days", "2 hours"
    suggested_role = Column(Enum(AppRole, values_callable=enum_values), nullable=True)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="tasks")
    assignees = relationship("User", secondary="user_task_mapping", back_populates="tasks")
    labels = relationship("Label", secondary="label_task_mapping", back_populates="tasks")
    subtasks = relationship("Task", remote_side=[id], backref="parent")
    creator = relationship("User", foreign_keys=[created_by])


class Label(Base):
    __tablename__ = "labels"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    color = Column(String(7), nullable=False)  # Hex color code
    category = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    tasks = relationship("Task", secondary="label_task_mapping", back_populates="labels")
    projects = relationship("Project", secondary="label_project_mapping", back_populates="labels")


class Template(Base):
    __tablename__ = "templates"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tasks = relationship("TemplateTask", back_populates="template", cascade="all, delete-orphan", lazy="selectin")
    creator = relationship("User", foreign_keys=[created_by], lazy="selectin")


class TemplateTask(Base):
    __tablename__ = "template_tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    template_id = Column(String, ForeignKey("templates.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(Enum(TaskPriority, values_callable=enum_values), default=TaskPriority.MEDIUM)
    estimated_time = Column(String(50), nullable=True)
    suggested_role = Column(Enum(AppRole, values_callable=enum_values), nullable=True)
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    template = relationship("Template", back_populates="tasks")


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    resource = Column(String(100), nullable=False)  # e.g., 'projects', 'tasks', 'settings'
    read = Column(Boolean, default=False)
    write = Column(Boolean, default=False)
    admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="permissions")

    __table_args__ = (UniqueConstraint('user_id', 'resource', name='uq_user_resource'),)


class Activity(Base):
    __tablename__ = "activities"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    type = Column(Enum(ActivityEventType, values_callable=enum_values), nullable=False)
    message = Column(Text, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    project_id = Column(String, ForeignKey("projects.id"), nullable=True)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=True)
    meta_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="activities")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    read = Column(Boolean, default=False)
    notification_type = Column(String(50), nullable=True)  # 'task_assigned', 'task_updated', etc.
    related_id = Column(String, nullable=True)  # ID of related task/project
    related_type = Column(String(50), nullable=True)  # 'task', 'project', etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="notifications")


# Association tables
class UserTaskMapping(Base):
    __tablename__ = "user_task_mapping"

    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    task_id = Column(String, ForeignKey("tasks.id"), primary_key=True)
    assigned_at = Column(DateTime, default=datetime.utcnow)


class LabelTaskMapping(Base):
    __tablename__ = "label_task_mapping"

    label_id = Column(String, ForeignKey("labels.id"), primary_key=True)
    task_id = Column(String, ForeignKey("tasks.id"), primary_key=True)


class LabelProjectMapping(Base):
    __tablename__ = "label_project_mapping"

    label_id = Column(String, ForeignKey("labels.id"), primary_key=True)
    project_id = Column(String, ForeignKey("projects.id"), primary_key=True)


class ProjectUserMapping(Base):
    __tablename__ = "project_user_mapping"

    project_id = Column(String, ForeignKey("projects.id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    joined_at = Column(DateTime, default=datetime.utcnow)
