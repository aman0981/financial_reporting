from fastapi import APIRouter, Request, File, UploadFile, Form, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from typing import Optional
from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.templating import Jinja2Templates
from ...services.dashboard_service import DashboardService
from motor.motor_asyncio import AsyncIOMotorDatabase
from ...db.mongodb.client import get_database
from ...db.mongodb.repositories.response_repo import save_upload_response
from ...core.auth import get_current_user

router = APIRouter()
BASE_DIR = Path(__file__).resolve().parent.parent.parent  # Adjust up to reach 'src/app'
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
dashboard_service = DashboardService()

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, current_user: str = Depends(get_current_user),):
    
    # email = request.session.get('user_email')
    return templates.TemplateResponse("dashboard.html", {"request": request, "email": current_user})


@router.post("/upload")
async def upload(
    request: Request,
    file: Optional[UploadFile] = File(None),
    html_text: Optional[str] = Form(None),
    current_user:str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    print(request)
    if file and file.filename.lower().endswith(".csv"):
        raw_bytes = await file.read()
        csv_text = raw_bytes.decode("utf-8", errors="ignore")
        df = dashboard_service.parse_financial_csv(csv_text)
        summary = {}
        if "category" in df.columns and "amount" in df.columns:
            grouped = df.groupby("category")["amount"].sum()
            summary = grouped.to_dict()
        response_data= {
                "rows": len(df),
                "columns": list(df.columns),
                "total_by_category": summary,
            }
        response = JSONResponse(response_data)
        await save_upload_response(db, current_user, '.csv', response_data)
        return response
        
        
    elif html_text:
        contents = html_text
        if contents:
            rows = dashboard_service.parse_financial_html(html_text)
            total_amount = sum(r.get("amount") or 0 for r in rows)
            response_data = {
                    "rows": rows,
                    "total_amount": total_amount,
                    "row_count": len(rows),
                }
            response = JSONResponse(response_data)
            await save_upload_response(db, current_user, input_type='html', response_data=response_data, raw_input=html_text)
        return response       
            
    else:
        return {"error": "No file or html_text provided"}

