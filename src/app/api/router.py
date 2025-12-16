from fastapi import APIRouter
from .endpoints import auth, dashboard

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(dashboard.router, prefix= "", tags=["dashboard"])