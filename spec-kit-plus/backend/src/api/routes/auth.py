"""
Authentication routes.

This module provides endpoints for user authentication including
registration, login, token refresh, and logout.
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr

from src.config import settings
from src.db import database

router = APIRouter()

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenResponse(BaseModel):
    """Response model for authentication endpoints."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserCreate(BaseModel):
    """Request model for user registration."""

    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    """Request model for user login."""

    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Request model for token refresh."""

    refresh_token: str


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(learner_id: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)

    to_encode = {
        "sub": learner_id,
        "exp": expire,
        "type": "access",
    }
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(learner_id: str) -> str:
    """Create a JWT refresh token."""
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_DAYS)
    to_encode = {
        "sub": learner_id,
        "exp": expire,
        "type": "refresh",
    }
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register a new learner."""
    # Check if email already exists
    existing = await database.fetch_one(
        "SELECT id FROM learners WHERE email = :email",
        {"email": user_data.email},
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash password
    hashed_password = get_password_hash(user_data.password)

    # Create learner
    learner_id = await database.insert(
        """
        INSERT INTO learners (email, name, password_hash, created_at, updated_at)
        VALUES (:email, :name, :hash, NOW(), NOW())
        RETURNING id
        """,
        {
            "email": user_data.email,
            "name": user_data.name,
            "hash": hashed_password,
        },
    )

    # Generate tokens
    access_token = create_access_token(learner_id)
    refresh_token = create_refresh_token(learner_id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_EXPIRATION_HOURS * 3600,
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Authenticate a learner and return tokens."""
    # Get learner by email
    learner = await database.fetch_one(
        """
        SELECT id, email, password_hash, name
        FROM learners
        WHERE email = :email
        """,
        {"email": credentials.email},
    )

    if not learner:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Verify password
    if not verify_password(credentials.password, learner["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Generate tokens
    access_token = create_access_token(learner["id"])
    refresh_token = create_refresh_token(learner["id"])

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_EXPIRATION_HOURS * 3600,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh an access token using a refresh token."""
    try:
        payload = jwt.decode(
            request.refresh_token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        learner_id = payload.get("sub")
        if not learner_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        # Verify learner exists
        learner = await database.fetch_one(
            "SELECT id FROM learners WHERE id = :id",
            {"id": learner_id},
        )
        if not learner:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Learner not found",
            )

        # Generate new tokens
        access_token = create_access_token(learner_id)
        refresh_token = create_refresh_token(learner_id)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.JWT_EXPIRATION_HOURS * 3600,
        )

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired",
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )


@router.post("/logout")
async def logout():
    """Logout a learner (client should discard tokens)."""
    # In a production system, you would:
    # 1. Add the token to a blacklist in Redis
    # 2. Invalidate any server-side sessions
    # For this implementation, logout is handled client-side
    return {"message": "Successfully logged out"}
