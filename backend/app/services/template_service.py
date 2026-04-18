from sqlalchemy.orm import Session
from app.models import Template, TemplateTask
from app.schemas import TemplateCreate, TemplateUpdate
from fastapi import HTTPException, status
from uuid import UUID


class TemplateService:
    @staticmethod
    def get_all_templates(db: Session, skip: int = 0, limit: int = 100) -> list[Template]:
        """Get all public templates"""
        templates = db.query(Template).filter(
            Template.is_public == True
        ).offset(skip).limit(limit).all()
        return templates

    @staticmethod
    def get_template_by_id(db: Session, template_id: str) -> Template:
        """Get template by ID"""
        try:
            # Validate UUID
            UUID(template_id)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid template ID format"
            )
        
        template = db.query(Template).filter(Template.id == template_id).first()
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )
        return template

    @staticmethod
    def create_template(db: Session, template: TemplateCreate, user_id: str) -> Template:
        """Create a new template with tasks"""
        try:
            # Create template
            db_template = Template(
                name=template.name,
                description=template.description,
                is_public=template.is_public,
                created_by=user_id
            )
            db.add(db_template)
            db.flush()

            # Add template tasks if provided
            if template.tasks:
                for task_data in template.tasks:
                    template_task = TemplateTask(
                        template_id=db_template.id,
                        name=task_data.name,
                        description=task_data.description,
                        priority=task_data.priority,
                        estimated_time=task_data.estimated_time,
                        suggested_role=task_data.suggested_role,
                        order=task_data.order
                    )
                    db.add(template_task)

            db.commit()
            db.refresh(db_template)
            return db_template
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to create template: {str(e)}"
            )

    @staticmethod
    def update_template(
        db: Session,
        template_id: str,
        template_update: TemplateUpdate,
        user_id: str
    ) -> Template:
        """Update template"""
        try:
            # Validate UUID
            UUID(template_id)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid template ID format"
            )

        db_template = db.query(Template).filter(Template.id == template_id).first()
        if not db_template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )

        # Check authorization
        if db_template.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only template creator can update"
            )

        # Update fields
        update_data = template_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_template, field, value)

        db.add(db_template)
        db.commit()
        db.refresh(db_template)
        return db_template

    @staticmethod
    def delete_template(db: Session, template_id: str, user_id: str) -> None:
        """Delete template"""
        try:
            # Validate UUID
            UUID(template_id)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid template ID format"
            )

        db_template = db.query(Template).filter(Template.id == template_id).first()
        if not db_template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )

        # Check authorization
        if db_template.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only template creator can delete"
            )

        # Delete associated template tasks
        db.query(TemplateTask).filter(TemplateTask.template_id == template_id).delete()
        
        # Delete template
        db.delete(db_template)
        db.commit()

    @staticmethod
    def get_template_tasks(db: Session, template_id: str) -> list[TemplateTask]:
        """Get all tasks for a template"""
        try:
            UUID(template_id)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid template ID format"
            )

        tasks = db.query(TemplateTask).filter(
            TemplateTask.template_id == template_id
        ).order_by(TemplateTask.order).all()
        return tasks

    @staticmethod
    def get_user_templates(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> list[Template]:
        """Get templates created by a specific user"""
        templates = db.query(Template).filter(
            Template.created_by == user_id
        ).offset(skip).limit(limit).all()
        return templates
