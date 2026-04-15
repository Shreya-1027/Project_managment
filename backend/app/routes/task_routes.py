from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskDetailResponse
from app.services import TaskService
from app.utils import get_current_user_id
from app.database import get_db

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new task"""
    db_task = TaskService.create_task(db, task, current_user_id)
    return db_task


@router.get("/{task_id}", response_model=TaskDetailResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    """Get task details"""
    task = TaskService.get_task_by_id(db, task_id)
    return task


@router.get("/project/{project_id}", response_model=list[TaskResponse])
def get_project_tasks(project_id: str, db: Session = Depends(get_db)):
    """Get all tasks for a project"""
    tasks = TaskService.get_project_tasks(db, project_id)
    return tasks


@router.get("/user/my-tasks", response_model=list[TaskResponse])
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Get tasks assigned to current user"""
    tasks = TaskService.get_user_tasks(db, current_user_id)
    return tasks


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: str,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update task"""
    task = TaskService.get_task_by_id(db, task_id)
    updated_task = TaskService.update_task(db, task_id, task_update)
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Delete task (soft delete)"""
    task = TaskService.get_task_by_id(db, task_id)
    TaskService.soft_delete_task(db, task_id)
