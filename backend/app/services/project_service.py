from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Project, Task, ProjectUserMapping
from app.schemas import ProjectCreate, ProjectUpdate
from fastapi import HTTPException, status
from datetime import datetime


class ProjectService:
    @staticmethod
    def create_project(db: Session, project: ProjectCreate, user_id: str) -> Project:
        try:
            # Validate and handle template_id
            if project.template_id:
                try:
                    from app.models import Template
                    from uuid import UUID
                    # Validate it's a valid UUID
                    UUID(project.template_id)
                    template = db.query(Template).filter(Template.id == project.template_id).first()
                    if not template:
                        # Template not found, skip it
                        import logging
                        logging.warning(f"Template with ID '{project.template_id}' not found")
                        project.template_id = None
                except (ValueError, TypeError):
                    # Invalid UUID format, skip silently
                    import logging
                    logging.warning(f"Template ID '{project.template_id}' is not a valid UUID, skipping")
                    project.template_id = None
            
            db_project = Project(
                name=project.name,
                description=project.description,
                status=project.status,
                template_id=project.template_id,
                start_date=project.start_date,
                end_date=project.end_date,
                created_by=user_id
            )
            db.add(db_project)
            db.flush()

            # Add creator to team
            if user_id:
                project_user = ProjectUserMapping(project_id=db_project.id, user_id=user_id)
                db.add(project_user)

            # Add team members
            if project.team_member_ids and len(project.team_member_ids) > 0:
                for member_id in project.team_member_ids:
                    try:
                        # Validate user exists
                        from app.models import User
                        user = db.query(User).filter(User.id == member_id).first()
                        if not user:
                            raise HTTPException(
                                status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"User with ID '{member_id}' not found"
                            )
                        project_user = ProjectUserMapping(project_id=db_project.id, user_id=member_id)
                        db.add(project_user)
                    except HTTPException:
                        raise
                    except Exception as e:
                        import logging
                        logging.warning(f"Failed to add team member {member_id}: {str(e)}")
                        # Skip invalid member IDs

            # Add labels - skip invalid IDs gracefully
            if project.label_ids and len(project.label_ids) > 0:
                try:
                    from app.models import Label
                    from uuid import UUID
                    # Filter out invalid UUIDs
                    valid_label_ids = []
                    for lid in project.label_ids:
                        try:
                            UUID(str(lid))
                            valid_label_ids.append(str(lid))
                        except (ValueError, TypeError):
                            import logging
                            logging.warning(f"Label ID '{lid}' is not a valid UUID, skipping")
                    
                    if valid_label_ids:
                        labels = db.query(Label).filter(Label.id.in_(valid_label_ids)).all()
                        if labels:
                            db_project.labels = labels
                except Exception as e:
                    import logging
                    logging.error(f"Error processing labels: {str(e)}")
                    # Skip labels if there's any error

            db.commit()
            db.refresh(db_project)
            return db_project
        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            import logging
            logging.error(f"Error creating project: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create project: {str(e)}"
            )

    @staticmethod
    def get_project_by_id(db: Session, project_id: str) -> Project:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        return project

    @staticmethod
    def get_all_projects(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Project).offset(skip).limit(limit).all()

    @staticmethod
    def update_project(db: Session, project_id: str, project_update: ProjectUpdate, archived_by: str = None, archived_at: datetime = None) -> Project:
        db_project = ProjectService.get_project_by_id(db, project_id)

        update_data = project_update.model_dump(exclude_unset=True)
        
        # Handle label_ids separately
        label_ids = update_data.pop("label_ids", None)
        if label_ids is not None:
            from app.models import Label
            labels = db.query(Label).filter(Label.id.in_(label_ids)).all()
            db_project.labels = labels

        # Handle team_member_ids separately
        team_member_ids = update_data.pop("team_member_ids", None)
        if team_member_ids is not None:
            db.query(ProjectUserMapping).filter(ProjectUserMapping.project_id == project_id).delete()
            for member_id in team_member_ids:
                project_user = ProjectUserMapping(project_id=project_id, user_id=member_id)
                db.add(project_user)

        for field, value in update_data.items():
            if value is not None:
                setattr(db_project, field, value)

        # Set archive tracking fields
        if archived_by is not None:
            db_project.archived_by = archived_by
        if archived_at is not None:
            db_project.archived_at = archived_at

        # Update progress based on tasks
        if "progress" not in update_data:
            db_project.progress = ProjectService.calculate_project_progress(db, project_id)

        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def delete_project(db: Session, project_id: str):
        db_project = ProjectService.get_project_by_id(db, project_id)
        db.delete(db_project)
        db.commit()

    @staticmethod
    def calculate_project_progress(db: Session, project_id: str) -> int:
        tasks = db.query(Task).filter(
            and_(Task.project_id == project_id, Task.is_deleted == False)
        ).all()
        
        if not tasks:
            return 0

        completed = sum(1 for t in tasks if t.status in ["done", "completed"])
        return int((completed / len(tasks)) * 100)

    @staticmethod
    def add_team_member(db: Session, project_id: str, user_id: str):
        # Check if user already in project
        existing = db.query(ProjectUserMapping).filter(
            and_(
                ProjectUserMapping.project_id == project_id,
                ProjectUserMapping.user_id == user_id
            )
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already in project"
            )

        project_user = ProjectUserMapping(project_id=project_id, user_id=user_id)
        db.add(project_user)
        db.commit()

    @staticmethod
    def remove_team_member(db: Session, project_id: str, user_id: str):
        db.query(ProjectUserMapping).filter(
            and_(
                ProjectUserMapping.project_id == project_id,
                ProjectUserMapping.user_id == user_id
            )
        ).delete()
        db.commit()
