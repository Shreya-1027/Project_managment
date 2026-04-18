from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.schemas import TemplateCreate, TemplateUpdate, TemplateResponse
from app.database import get_db
from app.utils import get_current_user_id
from app.services.template_service import TemplateService

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("", response_model=list[TemplateResponse])
def get_templates(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all public templates"""
    return TemplateService.get_all_templates(db, skip, limit)


@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(template_id: str, db: Session = Depends(get_db)):
    """Get template by ID"""
    return TemplateService.get_template_by_id(db, template_id)


@router.post("", response_model=TemplateResponse)
def create_template(
    template: TemplateCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new template"""
    return TemplateService.create_template(db, template, current_user_id)


@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: str,
    template_update: TemplateUpdate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update template"""
    return TemplateService.update_template(db, template_id, template_update, current_user_id)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Delete template"""
    TemplateService.delete_template(db, template_id, current_user_id)


@router.get("/{template_id}/tasks", response_model=list)
def get_template_tasks(template_id: str, db: Session = Depends(get_db)):
    """Get all tasks for a template"""
    return TemplateService.get_template_tasks(db, template_id)


@router.get("/user/my-templates", response_model=list[TemplateResponse])
def get_my_templates(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Get templates created by current user"""
    return TemplateService.get_user_templates(db, current_user_id, skip, limit)
