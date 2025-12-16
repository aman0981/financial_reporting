from fastapi import  Request, Form, Depends, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from ...services.user_service import UserService
from ...db.postgresql.database import get_database
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
from pathlib import Path
from fastapi.templating import Jinja2Templates
from ...core.security import create_access_token


BASE_DIR = Path(__file__).resolve().parent.parent.parent  # Adjust up to reach 'src/app'
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
router = APIRouter()
user_service = UserService()

@router.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_database)
):
    
    # user = await user_service.authenticate_user(db, email, password)
    # if user:
    #     request.session['user_email'] = user.email
    #     response = RedirectResponse(url="/dashboard", status_code=303)
    #     return response
    # return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
    user = await user_service.authenticate_user(db, email, password)
    if user:
        # Session for HTML + JWT for API
        request.session["user_email"] = user.email
        access_token = create_access_token(data={"sub": user.email})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_email": user.email,
            "redirect": "/dashboard"  # For HTML forms
        }
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})


@router.get("/register", response_class=HTMLResponse)
async def register_form(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    full_name: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_database)
):
    user = await user_service.create_user(db, email, password, full_name)
    response = RedirectResponse(url="/auth/login", status_code=303)
    return response




    