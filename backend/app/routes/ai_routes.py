from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import AiTaskGenerationRequest, AiTaskGenerationResponse, TaskCreate, TaskResponse, ProjectCreate, ProjectResponse
from app.services import TaskService, ProjectService
from app.utils import get_current_user_id, get_ai_service
from app.database import get_db
from app.models import Activity, ActivityEventType
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/ai", tags=["ai"])


class AiProjectCreationRequest(BaseModel):
    """Request to create a project via AI"""
    name: str
    description: str
    number_of_tasks: int = 5
    suggested_role: Optional[str] = "developer"


class AiProjectCreationResponse(BaseModel):
    """Response from AI project creation"""
    project: ProjectResponse
    tasks: list[TaskResponse]
    total_tasks_created: int


@router.post("/generate-tasks", response_model=AiTaskGenerationResponse)
def generate_tasks(
    request: AiTaskGenerationRequest,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Generate tasks using AI (Groq Llama 3)"""
    try:
        ai_service = get_ai_service()
        
        # Generate tasks from AI
        tasks_data = ai_service.generate_tasks(
            request.prompt,
            request.number_of_tasks,
            request.suggested_role
        )

        # Create tasks in database
        created_tasks = TaskService.bulk_create_tasks(
            db, tasks_data, request.project_id, current_user_id
        )

        # Record activity
        activity = Activity(
            type=ActivityEventType.AI_TASKS_GENERATED,
            message=f"Generated {len(created_tasks)} AI tasks",
            user_id=current_user_id,
            project_id=request.project_id,
            meta_data={"prompt": request.prompt, "count": len(created_tasks)}
        )
        db.add(activity)
        db.commit()

        return AiTaskGenerationResponse(
            tasks=[TaskCreate(**task) for task in tasks_data],
            total_generated=len(created_tasks)
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating tasks: {str(e)}"
        )


@router.post("/create-project", response_model=AiProjectCreationResponse)
def ai_create_project(
    request: AiProjectCreationRequest,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """AI automatically creates a project with tasks based on description"""
    try:
        ai_service = get_ai_service()
        
        # Step 1: Create the project
        project_data = ProjectCreate(
            name=request.name,
            description=request.description,
            status="active"
        )
        db_project = ProjectService.create_project(db, project_data, current_user_id)
        
        # Step 2: Generate tasks based on the description
        tasks_data = ai_service.generate_tasks(
            request.description,
            request.number_of_tasks,
            request.suggested_role
        )
        
        # Step 3: Create tasks in the project
        created_tasks = TaskService.bulk_create_tasks(
            db, tasks_data, db_project.id, current_user_id
        )
        
        # Mark tasks as AI-generated
        for task in created_tasks:
            task.ai_generated = True
        db.commit()
        
        # Record activity
        activity = Activity(
            type=ActivityEventType.AI_TASKS_GENERATED,
            message=f"AI created project with {len(created_tasks)} tasks",
            user_id=current_user_id,
            project_id=db_project.id,
            meta_data={"prompt": request.description, "count": len(created_tasks), "auto_created": True}
        )
        db.add(activity)
        db.commit()
        
        # Refresh and return
        db.refresh(db_project)
        
        return AiProjectCreationResponse(
            project=db_project,
            tasks=[TaskResponse.model_validate(task) for task in created_tasks],
            total_tasks_created=len(created_tasks)
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating AI project: {str(e)}"
        )
