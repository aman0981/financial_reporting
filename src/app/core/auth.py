# src/app/core/auth.py
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from .security import verify_token
from ..db.postgresql.database import get_database

security = HTTPBearer()

async def get_current_user_session(request: Request, db: AsyncSession = Depends(get_database)) -> Optional[str]:
    """Session auth for HTML forms"""
    email = request.session.get("user_email")
    if email:
        return email
    return None

async def get_current_user_jwt(credentials: HTTPAuthorizationCredentials = Depends(security), db: AsyncSession = Depends(get_database)) -> Optional[str]:
    """JWT Bearer token auth for API clients"""
    email = verify_token(credentials.credentials)
    if email:
        return email
    return None

async def get_current_user(  # Unified dependency
    session_email: Optional[str] = Depends(get_current_user_session),
    jwt_email: Optional[str] = Depends(get_current_user_jwt),
    db: AsyncSession = Depends(get_database)
) -> str:
    """Accepts either session OR JWT"""
    print("get_current_user gets executed")
    if session_email:
        return session_email
    if jwt_email:
        return jwt_email
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
