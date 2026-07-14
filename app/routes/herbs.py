from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Herb

router = APIRouter(prefix="/herbs", tags=["herbs"])


@router.get("", response_class=HTMLResponse)
async def list_herbs(request: Request, page: int = 1, db: Session = Depends(get_db)):
    per_page = 20
    total = db.query(Herb.id).count()
    herbs = db.query(Herb).offset((page - 1) * per_page).limit(per_page).all()
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "herbs/list.html",
        {"request": request, "herbs": herbs, "page": page, "total": total, "per_page": per_page, "user": user},
    )


@router.get("/{herb_id}", response_class=HTMLResponse)
async def detail_herb(request: Request, herb_id: int, db: Session = Depends(get_db)):
    herb = db.query(Herb).filter(Herb.id == herb_id).first()
    if not herb:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/herbs", status_code=303)
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "herbs/detail.html",
        {"request": request, "herb": herb, "user": user},
    )
