from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChemicalReaction

router = APIRouter(prefix="/reactions", tags=["reactions"])


@router.get("", response_class=HTMLResponse)
async def list_reactions(
    request: Request,
    page: int = 1,
    reaction_type: str = "",
    db: Session = Depends(get_db),
):
    per_page = 20
    q = db.query(ChemicalReaction)
    if reaction_type:
        q = q.filter(ChemicalReaction.reaction_type == reaction_type)
    total = q.count()
    reactions = q.order_by(ChemicalReaction.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "reactions/list.html",
        {"request": request, "reactions": reactions, "page": page, "total": total, "per_page": per_page, "reaction_type": reaction_type, "user": user},
    )


@router.get("/{reaction_id}", response_class=HTMLResponse)
async def detail_reaction(request: Request, reaction_id: int, db: Session = Depends(get_db)):
    reaction = db.query(ChemicalReaction).filter(ChemicalReaction.id == reaction_id).first()
    if not reaction:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/reactions", status_code=303)
    from app.auth import get_current_user
    user = await get_current_user(request)
    return request.app.extra["templates"].TemplateResponse(
        "reactions/detail.html",
        {"request": request, "reaction": reaction, "user": user},
    )
