from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import AiTaskGenerationRequest, AiTaskGenerationResponse
from app.services import TaskService
from app.utils import get_current_user_id, get_ai_service
from app.database import get_db
from app.models import Activity, ActivityEventType

router = APIRouter(prefix="/api/ai", tags=["ai"])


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
            metadata={"prompt": request.prompt, "count": len(created_tasks)}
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
