from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from app.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from app.services import UserService
from app.utils import create_access_token
from app.database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    db_user = UserService.create_user(db, user)
    return db_user


@router.post("/login", response_model=TokenResponse)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """Login user and get access token"""
    user = UserService.authenticate_user(db, user_login.email, user_login.password)
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"user_id": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    return TokenResponse(access_token=access_token, user=UserResponse.from_orm(user))


@router.post("/refresh")
def refresh_token(current_user_id: str = Depends(__import__('app.utils', fromlist=['get_current_user_id']).get_current_user_id)):
    """Refresh access token"""
    # This is a simplified version - you might want to add refresh token logic
    access_token = create_access_token(data={"user_id": current_user_id})
    return {"access_token": access_token, "token_type": "bearer"}
