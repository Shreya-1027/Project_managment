from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas import LabelCreate, LabelUpdate, LabelResponse
from app.database import get_db
from app.models import Label
import uuid

router = APIRouter(prefix="/api/labels", tags=["labels"])


@router.get("", response_model=list[LabelResponse])
def get_labels(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all labels"""
    labels = db.query(Label).offset(skip).limit(limit).all()
    return labels


@router.get("/{label_id}", response_model=LabelResponse)
def get_label(label_id: str, db: Session = Depends(get_db)):
    """Get label by ID"""
    label = db.query(Label).filter(Label.id == label_id).first()
    if not label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found"
        )
    return label


@router.post("", response_model=LabelResponse)
def create_label(label: LabelCreate, db: Session = Depends(get_db)):
    """Create a new label"""
    db_label = Label(
        name=label.name,
        color=label.color,
        category=label.category
    )
    db.add(db_label)
    db.commit()
    db.refresh(db_label)
    return db_label


@router.put("/{label_id}", response_model=LabelResponse)
def update_label(label_id: str, label_update: LabelUpdate, db: Session = Depends(get_db)):
    """Update label"""
    db_label = db.query(Label).filter(Label.id == label_id).first()
    if not db_label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found"
        )
    
    update_data = label_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_label, field, value)
    
    db.add(db_label)
    db.commit()
    db.refresh(db_label)
    return db_label


@router.delete("/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_label(label_id: str, db: Session = Depends(get_db)):
    """Delete label"""
    db_label = db.query(Label).filter(Label.id == label_id).first()
    if not db_label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Label not found"
        )
    db.delete(db_label)
    db.commit()
