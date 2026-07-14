from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Compound

router = APIRouter(prefix="/compounds", tags=["compounds"])


@router.get("", response_class=HTMLResponse)
async def list_compounds(
    request: Request,
    page: int = 1,
    herb_id: int = None,
    db: Session = Depends(get_db),
):
    per_page = 20
    q = db.query(Compound)
    if herb_id:
        q = q.filter(Compound.herbs.any(id=herb_id))
    total = q.count()
    compounds = q.offset((page - 1) * per_page).limit(per_page).all()
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "compounds/list.html",
        {"request": request, "compounds": compounds, "page": page, "total": total, "per_page": per_page, "user": user},
    )


@router.get("/{compound_id}", response_class=HTMLResponse)
async def detail_compound(request: Request, compound_id: int, db: Session = Depends(get_db)):
    compound = db.query(Compound).filter(Compound.id == compound_id).first()
    if not compound:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/compounds", status_code=303)
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "compounds/detail.html",
        {"request": request, "compound": compound, "user": user},
    )
