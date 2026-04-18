from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from app.config.config import get_settings

settings = get_settings()
# Python 3.13 + passlib/bcrypt can fail at runtime in some environments.
# Use pbkdf2_sha256 for stable hashing without native bcrypt backend issues.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
security = HTTPBearer()


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        print(f"[AUTH DEBUG] Token decoded successfully. Payload: {payload}")
        return payload
    except JWTError as e:
        print(f"[AUTH DEBUG] JWT decode error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_id(credentials = Depends(security)) -> str:
    token = credentials.credentials
    print(f"[AUTH DEBUG] Received token: {token[:50]}...")
    payload = decode_token(token)
    user_id: str = payload.get("user_id")
    print(f"[AUTH DEBUG] Extracted user_id: {user_id}")
    if user_id is None:
        print("[AUTH DEBUG] user_id is None in payload!")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    return user_id
