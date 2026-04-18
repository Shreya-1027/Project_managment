from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse
from app.services import ProjectService
from app.utils import get_current_user_id
from app.database import get_db

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new project"""
    db_project = ProjectService.create_project(db, project, current_user_id)
    return db_project


@router.get("", response_model=list[ProjectResponse])
def get_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all projects"""
    projects = ProjectService.get_all_projects(db, skip, limit)
    return projects


@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(project_id: str, db: Session = Depends(get_db)):
    """Get project details"""
    project = ProjectService.get_project_by_id(db, project_id)
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update project"""
    project = ProjectService.get_project_by_id(db, project_id)
    if project.created_by != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project creator can update"
        )
    
    updated_project = ProjectService.update_project(db, project_id, project_update)
    return updated_project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Delete project"""
    project = ProjectService.get_project_by_id(db, project_id)
    if project.created_by != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project creator can delete"
        )
    
    ProjectService.delete_project(db, project_id)


@router.put("/{project_id}/status", response_model=ProjectResponse)
def update_project_status(
    project_id: str,
    status_update: dict,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update project status (active, completed, on-hold, archived)"""
    project = ProjectService.get_project_by_id(db, project_id)
    
    new_status = status_update.get("status")
    if not new_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status is required"
        )
    
    # Update project status - allow any authenticated user to change status
    from app.schemas import ProjectUpdate
    from datetime import datetime
    
    # Track who archived the project and when
    if new_status == "archived":
        updated_project = ProjectService.update_project(
            db, 
            project_id, 
            ProjectUpdate(status=new_status),
            archived_by=current_user_id,
            archived_at=datetime.utcnow()
        )
    else:
        updated_project = ProjectService.update_project(
            db, 
            project_id, 
            ProjectUpdate(status=new_status),
            archived_by=None,
            archived_at=None
        )
    
    return updated_project


@router.put("/{project_id}/unarchive", response_model=ProjectResponse)
def unarchive_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Unarchive a project - MANAGER ONLY"""
    from app.models import User
    from app.schemas import ProjectUpdate
    
    # Check if user is a manager
    current_user = db.query(User).filter(User.id == current_user_id).first()
    if not current_user or current_user.app_role != "manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can unarchive projects"
        )
    
    project = ProjectService.get_project_by_id(db, project_id)
    
    if project.status != "archived":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project is not archived"
        )
    
    # Unarchive and clear audit trail
    updated_project = ProjectService.update_project(
        db,
        project_id,
        ProjectUpdate(status="active"),
        archived_by=None,
        archived_at=None
    )
    return updated_project


@router.post("/{project_id}/members/{user_id}")
def add_team_member(
    project_id: str,
    user_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Add team member to project"""
    project = ProjectService.get_project_by_id(db, project_id)
    ProjectService.add_team_member(db, project_id, user_id)
    return {"message": "Member added successfully"}


@router.delete("/{project_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_team_member(
    project_id: str,
    user_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Remove team member from project"""
    project = ProjectService.get_project_by_id(db, project_id)
    ProjectService.remove_team_member(db, project_id, user_id)
