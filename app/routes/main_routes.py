import json
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.database import get_db
from app.models import Herb, Compound, ChemicalReaction, Formula, Target, Activity, SiteConfig

router = APIRouter(tags=["public"])


@router.get("/", response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    herb_count = db.query(func.count(Herb.id)).scalar()
    compound_count = db.query(func.count(Compound.id)).scalar()
    reaction_count = db.query(func.count(ChemicalReaction.id)).scalar()
    formula_count = db.query(func.count(Formula.id)).scalar()
    target_count = db.query(func.count(Target.id)).scalar()

    latest_reactions = (
        db.query(ChemicalReaction)
        .order_by(ChemicalReaction.created_at.desc())
        .limit(5)
        .all()
    )

    from app.auth import get_current_user
    user = await get_current_user(request)

    return request.app.extra["templates"].TemplateResponse(
        "index.html",
        {
            "request": request,
            "herb_count": herb_count,
            "compound_count": compound_count,
            "reaction_count": reaction_count,
            "formula_count": formula_count,
            "target_count": target_count,
            "latest_reactions": latest_reactions,
            "user": user,
        },
    )


@router.get("/search", response_class=HTMLResponse)
async def search(
    request: Request,
    q: str = "",
    entity_type: str = "all",
    db: Session = Depends(get_db),
):
    results = {"herbs": [], "compounds": [], "reactions": [], "formulas": [], "targets": []}
    from app.auth import get_current_user
    user = await get_current_user(request)

    if q:
        if entity_type in ("all", "herb"):
            results["herbs"] = (
                db.query(Herb)
                .filter(or_(Herb.name_cn.ilike(f"%{q}%"), Herb.name_latin.ilike(f"%{q}%")))
                .all()
            )
        if entity_type in ("all", "compound"):
            results["compounds"] = (
                db.query(Compound)
                .filter(
                    or_(
                        Compound.name.ilike(f"%{q}%"),
                        Compound.molecular_formula.ilike(f"%{q}%"),
                        Compound.cas.ilike(f"%{q}%"),
                    )
                )
                .all()
            )
        if entity_type in ("all", "reaction"):
            results["reactions"] = (
                db.query(ChemicalReaction)
                .filter(
                    or_(
                        ChemicalReaction.name.ilike(f"%{q}%"),
                        ChemicalReaction.reaction_type.ilike(f"%{q}%"),
                    )
                )
                .all()
            )
        if entity_type in ("all", "formula"):
            results["formulas"] = (
                db.query(Formula)
                .filter(or_(Formula.name.ilike(f"%{q}%"), Formula.efficacy.ilike(f"%{q}%")))
                .all()
            )
        if entity_type in ("all", "target"):
            results["targets"] = (
                db.query(Target)
                .filter(or_(Target.name.ilike(f"%{q}%"), Target.gene_name.ilike(f"%{q}%")))
                .all()
            )

    return request.app.extra["templates"].TemplateResponse(
        "search.html",
        {"request": request, "results": results, "query": q, "entity_type": entity_type, "user": user},
    )


@router.get("/robots.txt")
async def robots():
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "robots.txt")
    if os.path.exists(path):
        return FileResponse(path)
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse("User-agent: *\nAllow: /\n")


@router.get("/sitemap.xml")
async def sitemap(request: Request, db: Session = Depends(get_db)):
    herbs = db.query(Herb).all()
    compounds = db.query(Compound).all()
    reactions = db.query(ChemicalReaction).all()
    formulas = db.query(Formula).all()
    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    base = str(request.base_url).rstrip("/")
    for h in herbs:
        sitemap_xml += f"  <url><loc>{base}/herbs/{h.id}</loc></url>\n"
    for c in compounds:
        sitemap_xml += f"  <url><loc>{base}/compounds/{c.id}</loc></url>\n"
    for r in reactions:
        sitemap_xml += f"  <url><loc>{base}/reactions/{r.id}</loc></url>\n"
    for f in formulas:
        sitemap_xml += f"  <url><loc>{base}/formulas/{f.id}</loc></url>\n"
    sitemap_xml += "</urlset>"
    from fastapi.responses import Response
    return Response(content=sitemap_xml, media_type="application/xml")
