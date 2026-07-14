from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Target

router = APIRouter(prefix="/targets", tags=["targets"])


@router.get("", response_class=HTMLResponse)
async def list_targets(request: Request, page: int = 1, db: Session = Depends(get_db)):
    per_page = 20
    total = db.query(Target.id).count()
    targets = db.query(Target).offset((page - 1) * per_page).limit(per_page).all()
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "targets/list.html",
        {"request": request, "targets": targets, "page": page, "total": total, "per_page": per_page, "user": user},
    )


@router.get("/{target_id}", response_class=HTMLResponse)
async def detail_target(request: Request, target_id: int, db: Session = Depends(get_db)):
    target = db.query(Target).filter(Target.id == target_id).first()
    if not target:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/targets", status_code=303)
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "targets/detail.html",
        {"request": request, "target": target, "user": user},
    )
