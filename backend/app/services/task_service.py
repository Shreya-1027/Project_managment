from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Task, Label, UserTaskMapping
from app.schemas import TaskCreate, TaskUpdate, TaskStatus
from fastapi import HTTPException, status


class TaskService:
    @staticmethod
    def create_task(db: Session, task: TaskCreate, user_id: str) -> Task:
        db_task = Task(
            name=task.name,
            description=task.description,
            project_id=task.project_id,
            priority=task.priority,
            parent_id=task.parent_id,
            is_milestone=task.is_milestone,
            estimated_time=task.estimated_time,
            suggested_role=task.suggested_role,
            start_date=task.start_date,
            end_date=task.end_date,
            dependency_data=task.dependency_data.dict() if task.dependency_data else None,
            created_by=user_id
        )
        db.add(db_task)
        db.flush()

        # Add labels
        if task.label_ids:
            labels = db.query(Label).filter(Label.id.in_(task.label_ids)).all()
            db_task.labels = labels

        # Add assignees
        if task.assignee_ids:
            for assignee_id in task.assignee_ids:
                user_task = UserTaskMapping(user_id=assignee_id, task_id=db_task.id)
                db.add(user_task)

        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def get_task_by_id(db: Session, task_id: str) -> Task:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        return task

    @staticmethod
    def get_project_tasks(db: Session, project_id: str):
        return db.query(Task).filter(
            and_(Task.project_id == project_id, Task.is_deleted == False)
        ).all()

    @staticmethod
    def update_task(db: Session, task_id: str, task_update: TaskUpdate) -> Task:
        db_task = TaskService.get_task_by_id(db, task_id)

        update_data = task_update.dict(exclude_unset=True)

        # Handle label_ids separately
        label_ids = update_data.pop("label_ids", None)
        if label_ids is not None:
            labels = db.query(Label).filter(Label.id.in_(label_ids)).all()
            db_task.labels = labels

        # Handle assignee_ids separately
        assignee_ids = update_data.pop("assignee_ids", None)
        if assignee_ids is not None:
            db.query(UserTaskMapping).filter(UserTaskMapping.task_id == task_id).delete()
            for assignee_id in assignee_ids:
                user_task = UserTaskMapping(user_id=assignee_id, task_id=task_id)
                db.add(user_task)

        for field, value in update_data.items():
            if value is not None:
                setattr(db_task, field, value)

        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def soft_delete_task(db: Session, task_id: str):
        db_task = TaskService.get_task_by_id(db, task_id)
        db_task.is_deleted = True
        db.add(db_task)
        db.commit()

    @staticmethod
    def get_user_tasks(db: Session, user_id: str):
        return db.query(Task).join(UserTaskMapping).filter(
            and_(
                UserTaskMapping.user_id == user_id,
                Task.is_deleted == False
            )
        ).all()

    @staticmethod
    def bulk_create_tasks(db: Session, tasks_data: list, project_id: str, user_id: str) -> list:
        created_tasks = []
        for task_data in tasks_data:
            task_data["project_id"] = project_id
            task_create = TaskCreate(**task_data)
            created_task = TaskService.create_task(db, task_create, user_id)
            created_tasks.append(created_task)
        return created_tasks
