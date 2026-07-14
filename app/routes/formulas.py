from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Formula

router = APIRouter(prefix="/formulas", tags=["formulas"])


@router.get("", response_class=HTMLResponse)
async def list_formulas(request: Request, page: int = 1, db: Session = Depends(get_db)):
    per_page = 20
    total = db.query(Formula.id).count()
    formulas = db.query(Formula).offset((page - 1) * per_page).limit(per_page).all()
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "formulas/list.html",
        {"request": request, "formulas": formulas, "page": page, "total": total, "per_page": per_page, "user": user},
    )


@router.get("/{formula_id}", response_class=HTMLResponse)
async def detail_formula(request: Request, formula_id: int, db: Session = Depends(get_db)):
    formula = db.query(Formula).filter(Formula.id == formula_id).first()
    if not formula:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/formulas", status_code=303)
    import json
    composition = json.loads(formula.composition_json) if formula.composition_json else []
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "formulas/detail.html",
        {"request": request, "formula": formula, "composition": composition, "user": user},
    )
