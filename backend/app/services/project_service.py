from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Project, Task, ProjectUserMapping
from app.schemas import ProjectCreate, ProjectUpdate
from fastapi import HTTPException, status
from datetime import datetime


class ProjectService:
    @staticmethod
    def create_project(db: Session, project: ProjectCreate, user_id: str) -> Project:
        db_project = Project(
            name=project.name,
            description=project.description,
            status=project.status,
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
        if project.team_member_ids:
            for member_id in project.team_member_ids:
                project_user = ProjectUserMapping(project_id=db_project.id, user_id=member_id)
                db.add(project_user)

        # Add labels
        if project.label_ids:
            from app.models import Label
            labels = db.query(Label).filter(Label.id.in_(project.label_ids)).all()
            db_project.labels = labels

        db.commit()
        db.refresh(db_project)
        return db_project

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
    def update_project(db: Session, project_id: str, project_update: ProjectUpdate) -> Project:
        db_project = ProjectService.get_project_by_id(db, project_id)

        update_data = project_update.dict(exclude_unset=True)
        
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
