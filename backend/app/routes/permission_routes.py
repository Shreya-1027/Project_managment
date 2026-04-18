from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import PermissionCreate, PermissionUpdate
from app.database import get_db
from app.models import Permission
from app.utils import get_current_user_id

router = APIRouter(prefix="/api/permissions", tags=["permissions"])


@router.get("")
def get_permissions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all permissions"""
    permissions = db.query(Permission).offset(skip).limit(limit).all()
    return permissions


@router.get("/{user_id}")
def get_user_permissions(user_id: str, db: Session = Depends(get_db)):
    """Get permissions for a specific user"""
    permissions = db.query(Permission).filter(Permission.user_id == user_id).all()
    return permissions


@router.get("/{user_id}/{resource}")
def get_user_resource_permission(
    user_id: str,
    resource: str,
    db: Session = Depends(get_db)
):
    """Get permission for user and specific resource"""
    permission = db.query(Permission).filter(
        Permission.user_id == user_id,
        Permission.resource == resource
    ).first()
    
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.post("")
def create_permission(
    permission: PermissionCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Create a new permission"""
    # Check if permission already exists
    existing = db.query(Permission).filter(
        Permission.user_id == permission.user_id,
        Permission.resource == permission.resource
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Permission already exists"
        )
    
    db_permission = Permission(
        user_id=permission.user_id,
        resource=permission.resource,
        read=permission.read,
        write=permission.write,
        admin=permission.admin
    )
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission


@router.put("/{user_id}/{resource}")
def update_permission(
    user_id: str,
    resource: str,
    permission_update: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Update permission for user and resource"""
    db_permission = db.query(Permission).filter(
        Permission.user_id == user_id,
        Permission.resource == resource
    ).first()
    
    if not db_permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    
    update_data = permission_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(db_permission, field, value)
    
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission


@router.delete("/{user_id}/{resource}", status_code=status.HTTP_204_NO_CONTENT)
def delete_permission(
    user_id: str,
    resource: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user_id)
):
    """Delete permission"""
    db_permission = db.query(Permission).filter(
        Permission.user_id == user_id,
        Permission.resource == resource
    ).first()
    
    if not db_permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    
    db.delete(db_permission)
    db.commit()
