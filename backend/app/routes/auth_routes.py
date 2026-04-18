from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from app.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from app.services import UserService
from app.utils import create_access_token, get_current_user_id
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
    
    access_token_expires = timedelta(hours=8)
    access_token = create_access_token(
        data={"user_id": str(user.id), "email": user.email},
        expires_delta=access_token_expires
    )
    
    return TokenResponse(access_token=access_token, user=UserResponse.from_orm(user))


@router.post("/refresh")
def refresh_token(current_user_id: str = Depends(get_current_user_id)):
    """Refresh access token"""
    # This is a simplified version - you might want to add refresh token logic
    access_token = create_access_token(data={"user_id": current_user_id})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def get_current_auth_user(
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get current authenticated user"""
    from app.services import UserService
    user = UserService.get_user_by_id(db, current_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user