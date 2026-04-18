from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Task, Label, UserTaskMapping, User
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
                if not assignee_id or assignee_id.strip() == '':
                    print(f"[TaskService] Skipping empty assignee_id in create_task")
                    continue
                
                # Check if user exists
                user = db.query(User).filter(User.id == assignee_id).first()
                if not user:
                    print(f"[TaskService] Warning: User {assignee_id} not found in create_task, skipping assignment")
                    continue
                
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
        try:
            db_task = TaskService.get_task_by_id(db, task_id)

            # Use model_dump() for Pydantic v2
            update_data = task_update.model_dump(exclude_unset=True)
            print(f"[TaskService] Update data before processing: {update_data}")

            # Handle label_ids separately
            label_ids = update_data.pop("label_ids", None)
            if label_ids is not None:
                labels = db.query(Label).filter(Label.id.in_(label_ids)).all()
                db_task.labels = labels

            # Handle assignee_ids separately
            assignee_ids = update_data.pop("assignee_ids", None)
            if assignee_ids is not None:
                # Only update if list is not empty, clear if empty
                db.query(UserTaskMapping).filter(UserTaskMapping.task_id == task_id).delete()
                
                # Validate and add assignees - check that users exist
                for assignee_id in assignee_ids:
                    if not assignee_id or assignee_id.strip() == '':
                        print(f"[TaskService] Skipping empty assignee_id")
                        continue
                    
                    # Check if user exists
                    user = db.query(User).filter(User.id == assignee_id).first()
                    if not user:
                        print(f"[TaskService] Warning: User {assignee_id} not found, skipping assignment")
                        continue
                    
                    user_task = UserTaskMapping(user_id=assignee_id, task_id=task_id)
                    db.add(user_task)

            # Legacy DB schema does not persist dependency_data.
            update_data.pop("dependency_data", None)

            # Update all other fields
            for field, value in update_data.items():
                # Allow setting None/null values, but skip if value is the same as current
                if hasattr(db_task, field):
                    current_value = getattr(db_task, field, None)
                    if current_value != value:
                        print(f"[TaskService] Setting {field} = {value} (was {current_value})")
                        setattr(db_task, field, value)
                else:
                    print(f"[TaskService] Warning: field {field} does not exist on Task model")

            db.add(db_task)
            db.commit()
            db.refresh(db_task)
            print(f"[TaskService] Task {task_id} updated successfully")
            return db_task
        except Exception as e:
            print(f"[TaskService Update Error] {str(e)}")
            import traceback
            print(traceback.format_exc())
            db.rollback()
            raise

    @staticmethod
    def soft_delete_task(db: Session, task_id: str):
        db_task = TaskService.get_task_by_id(db, task_id)
        db_task.is_deleted = True
        db.add(db_task)
        db.commit()

    @staticmethod
    def get_user_tasks(db: Session, user_id: str):
        # Get tasks assigned to user OR created by user
        from sqlalchemy import or_
        # Use a UNION approach to avoid JOIN issues
        assigned_tasks = db.query(Task).join(UserTaskMapping).filter(
            and_(
                UserTaskMapping.user_id == user_id,
                Task.is_deleted == False
            )
        ).all()
        
        created_tasks = db.query(Task).filter(
            and_(
                Task.created_by == user_id,
                Task.is_deleted == False
            )
        ).all()
        
        # Combine and deduplicate
        task_dict = {task.id: task for task in assigned_tasks}
        for task in created_tasks:
            task_dict[task.id] = task
        
        return list(task_dict.values())

    @staticmethod
    def bulk_create_tasks(db: Session, tasks_data: list, project_id: str, user_id: str) -> list:
        created_tasks = []
        for task_data in tasks_data:
            task_data["project_id"] = project_id
            task_create = TaskCreate(**task_data)
            created_task = TaskService.create_task(db, task_create, user_id)
            created_tasks.append(created_task)
        return created_tasks
