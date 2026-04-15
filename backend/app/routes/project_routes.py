from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse
from app.services import ProjectService
from app.utils import get_current_user_id
from app.database import get_db

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new project"""
    db_project = ProjectService.create_project(db, project, current_user_id)
    return db_project


@router.get("/", response_model=list[ProjectResponse])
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
