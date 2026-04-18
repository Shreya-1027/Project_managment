from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskDetailResponse
from app.services import TaskService
from app.utils import get_current_user_id
from app.database import get_db

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskResponse])
def get_all_tasks(
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Get all tasks for current user (assigned or created)"""
    tasks = TaskService.get_user_tasks(db, current_user_id)
    return tasks


@router.post("/", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new task"""
    db_task = TaskService.create_task(db, task, current_user_id)
    return db_task


@router.get("/user/my-tasks", response_model=list[TaskResponse])
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Get tasks assigned to current user"""
    tasks = TaskService.get_user_tasks(db, current_user_id)
    return tasks


@router.get("/project/{project_id}", response_model=list[TaskResponse])
def get_project_tasks(project_id: str, db: Session = Depends(get_db)):
    """Get all tasks for a project"""
    tasks = TaskService.get_project_tasks(db, project_id)
    return tasks


@router.get("/{task_id}", response_model=TaskDetailResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    """Get task details"""
    task = TaskService.get_task_by_id(db, task_id)
    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: str,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update task"""
    try:
        print(f"[Task Update] task_id: {task_id}")
        print(f"[Task Update] task_update data: {task_update.model_dump(exclude_unset=True)}")
        
        task = TaskService.get_task_by_id(db, task_id)
        updated_task = TaskService.update_task(db, task_id, task_update)
        
        print(f"[Task Update] Task updated successfully: {updated_task.id}")
        return updated_task
    except Exception as e:
        print(f"[Task Update Error] {str(e)}")
        import traceback
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Delete task (soft delete)"""
    task = TaskService.get_task_by_id(db, task_id)
    TaskService.soft_delete_task(db, task_id)


@router.put("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: str,
    status_update: dict,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update task status"""
    task = TaskService.get_task_by_id(db, task_id)
    updated_task = TaskService.update_task(
        db,
        task_id,
        TaskUpdate(status=status_update.get("status"))
    )
    return updated_task


@router.post("/{task_id}/assign", response_model=TaskResponse)
def assign_task(
    task_id: str,
    user_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Assign task to user"""
    task = TaskService.get_task_by_id(db, task_id)
    from app.models import UserTaskMapping
    
    # Check if already assigned
    existing = db.query(UserTaskMapping).filter(
        UserTaskMapping.task_id == task_id,
        UserTaskMapping.user_id == user_id
    ).first()
    
    if not existing:
        mapping = UserTaskMapping(task_id=task_id, user_id=user_id)
        db.add(mapping)
        db.commit()
    
    return TaskService.get_task_by_id(db, task_id)
