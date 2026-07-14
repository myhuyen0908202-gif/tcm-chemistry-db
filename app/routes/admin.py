import csv
import io
import json
import logging
from fastapi import APIRouter, Request, Depends, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import (
    Herb, Compound, ChemicalReaction, DecoctionProcess,
    Activity, Target, CompoundTarget, Formula, User, AuditLog,
    herb_compound, reaction_reactant, reaction_product, reaction_herb
)
from app.auth import hash_password, verify_password, create_session_token, get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])
logger = logging.getLogger("tcm.admin")


def _write_audit(db: Session, user_id: int, entity_type: str, entity_id: int, field_name: str, old_val: str, new_val: str):
    log = AuditLog(user_id=user_id, entity_type=entity_type, entity_id=entity_id,
                   field_name=field_name, old_value=str(old_val)[:2000] if old_val else None,
                   new_value=str(new_val)[:2000] if new_val else None)
    db.add(log)
    db.commit()


async def _require_user(request: Request, db: Session):
    """Return (user_data_dict, user_orm) or redirect/raise."""
    user_data = await get_current_user(request)
    if not user_data:
        return None, None
    user = db.query(User).filter(User.id == user_data["uid"]).first()
    return user_data, user


# ---------------------------------------------------------------------------
# Auth pages (registers FIRST)
# ---------------------------------------------------------------------------

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return request.app.extra["templates"].TemplateResponse("admin/login.html", {"request": request})


@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return request.app.extra["templates"].TemplateResponse(
            "admin/login.html", {"request": request, "error": "Invalid username or password"}
        )
    token = create_session_token(user.id, user.role)
    resp = RedirectResponse("/admin", status_code=303)
    resp.set_cookie("tcm_session", token, httponly=True, samesite="lax", max_age=86400)
    return resp


@router.get("/logout")
async def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("tcm_session")
    return resp


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@router.get("", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    counts = {
        "herbs": db.query(func.count(Herb.id)).scalar(),
        "compounds": db.query(func.count(Compound.id)).scalar(),
        "reactions": db.query(func.count(ChemicalReaction.id)).scalar(),
        "formulas": db.query(func.count(Formula.id)).scalar(),
        "targets": db.query(func.count(Target.id)).scalar(),
        "activities": db.query(func.count(Activity.id)).scalar(),
        "processes": db.query(func.count(DecoctionProcess.id)).scalar(),
    }
    recent_logs = db.query(AuditLog).order_by(AuditLog.changed_at.desc()).limit(10).all()
    for log in recent_logs:
        log._user = db.query(User).filter(User.id == log.user_id).first()
    return request.app.extra["templates"].TemplateResponse(
        "admin/dashboard.html",
        {"request": request, "user": user, "counts": counts, "recent_logs": recent_logs},
    )


# ---------------------------------------------------------------------------
# Bulk Import — MUST be before /{entity} parameterized routes
# ---------------------------------------------------------------------------

@router.get("/import", response_class=HTMLResponse)
async def import_page(request: Request, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    return request.app.extra["templates"].TemplateResponse(
        "admin/import.html", {"request": request, "user": user}
    )


@router.post("/import")
async def import_data(request: Request, file: UploadFile = File(...), entity: str = Form(...), db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin/import", status_code=303)
    meta = ENTITY_META[entity]
    content = await file.read()
    imported = 0
    errors = []
    if file.filename.endswith(".csv"):
        text = content.decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))
        for row in reader:
            try:
                kwargs = {}
                for f in meta["fields"]:
                    val = row.get(f)
                    if val is None or val == "":
                        kwargs[f] = None
                    elif f in ("molecular_weight", "logp", "value"):
                        try:
                            kwargs[f] = float(val)
                        except (ValueError, TypeError):
                            kwargs[f] = None
                    else:
                        kwargs[f] = val
                item = meta["model"](**kwargs)
                db.add(item)
                imported += 1
            except Exception as e:
                errors.append(str(e))
    elif file.filename.endswith(".json"):
        data = json.loads(content.decode("utf-8"))
        if not isinstance(data, list):
            data = [data]
        for row in data:
            try:
                kwargs = {}
                for f in meta["fields"]:
                    val = row.get(f)
                    kwargs[f] = val if val is not None and val != "" else None
                item = meta["model"](**kwargs)
                db.add(item)
                imported += 1
            except Exception as e:
                errors.append(str(e))
    db.commit()
    _write_audit(db, user.id, entity, 0, "__bulk_import__", None, f"Imported {imported} records")
    return request.app.extra["templates"].TemplateResponse(
        "admin/import.html", {"request": request, "user": user, "imported": imported, "errors": errors}
    )


# ---------------------------------------------------------------------------
# Audit Log — MUST be before /{entity} parameterized routes
# ---------------------------------------------------------------------------

@router.get("/audit-log", response_class=HTMLResponse)
async def audit_log(request: Request, page: int = 1, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    per_page = 50
    total = db.query(func.count(AuditLog.id)).scalar()
    logs = db.query(AuditLog).order_by(AuditLog.changed_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    for log in logs:
        log._user = db.query(User).filter(User.id == log.user_id).first()
    return request.app.extra["templates"].TemplateResponse(
        "admin/audit_log.html",
        {"request": request, "user": user, "logs": logs, "page": page, "total": total, "per_page": per_page},
    )


# ---------------------------------------------------------------------------
# Data Export — MUST be before /{entity} parameterized routes
# ---------------------------------------------------------------------------

@router.get("/export/{entity}")
async def export_data(entity: str, db: Session = Depends(get_db)):
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    items = db.query(meta["model"]).all()
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=meta["fields"])
    writer.writeheader()
    for item in items:
        row = {}
        for f in meta["fields"]:
            row[f] = getattr(item, f, None)
        writer.writerow(row)
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename={entity}.csv"})


# ---------------------------------------------------------------------------
# Entity metadata
# ---------------------------------------------------------------------------

ENTITY_META = {
    "herbs": {"model": Herb, "fields": ["name_cn", "name_latin", "medicinal_part", "nature_taste_meridian", "source_ref"]},
    "compounds": {"model": Compound, "fields": ["name", "pubchem_cid", "cas", "molecular_formula", "molecular_weight", "logp", "smiles", "structure_image_url"]},
    "reactions": {"model": ChemicalReaction, "fields": ["name", "reaction_type", "equation_text", "equation_latex", "conditions", "evidence_level", "decoction_process_id", "reference"]},
    "formulas": {"model": Formula, "fields": ["name", "composition_json", "efficacy", "source_classic"]},
    "targets": {"model": Target, "fields": ["name", "gene_name", "uniprot_id", "pathway"]},
    "activities": {"model": Activity, "fields": ["compound_id", "activity_type", "assay_type", "model", "measurement", "value", "unit", "reference"]},
    "processes": {"model": DecoctionProcess, "fields": ["name", "temp_min", "temp_max", "time_min", "ph_min", "ph_max", "water_ratio", "notes"]},
}


# ---------------------------------------------------------------------------
# Generic CRUD (parameterized) — registered LAST
# ---------------------------------------------------------------------------

@router.get("/{entity}", response_class=HTMLResponse)
async def admin_list(request: Request, entity: str, page: int = 1, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    per_page = 30
    total = db.query(func.count(meta["model"].id)).scalar()
    items = db.query(meta["model"]).offset((page - 1) * per_page).limit(per_page).all()
    return request.app.extra["templates"].TemplateResponse(
        "admin/edit_list.html",
        {"request": request, "user": user, "entity": entity, "items": items, "fields": meta["fields"],
         "page": page, "total": total, "per_page": per_page, "entity_title": entity.replace("_", " ").title()},
    )


@router.get("/{entity}/new", response_class=HTMLResponse)
async def admin_create_form(request: Request, entity: str, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    all_herbs = db.query(Herb).all()
    all_compounds = db.query(Compound).all()
    all_processes = db.query(DecoctionProcess).all()
    return request.app.extra["templates"].TemplateResponse(
        "admin/edit_form.html",
        {"request": request, "user": user, "entity": entity, "fields": ENTITY_META[entity]["fields"], "item": None,
         "all_herbs": all_herbs, "all_compounds": all_compounds, "all_processes": all_processes},
    )


@router.post("/{entity}/new")
async def admin_create(request: Request, entity: str, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    form = await request.form()
    kwargs = {}
    for f in meta["fields"]:
        val = form.get(f)
        if val == "" or val is None:
            kwargs[f] = None
        elif f in ("molecular_weight", "logp", "temp_min", "temp_max", "ph_min", "ph_max", "value"):
            try:
                kwargs[f] = float(val)
            except (ValueError, TypeError):
                kwargs[f] = None
        elif f in ("time_min", "compound_id", "decoction_process_id"):
            try:
                kwargs[f] = int(val)
            except (ValueError, TypeError):
                kwargs[f] = None
        else:
            kwargs[f] = val
    item = meta["model"](**kwargs)
    db.add(item)
    db.flush()
    _write_audit(db, user.id, entity, item.id, "__all__", None, "Created")
    if entity == "compounds":
        herb_ids = form.getlist("herb_ids")
        for hid in herb_ids:
            try:
                db.execute(herb_compound.insert().values(herb_id=int(hid), compound_id=item.id))
            except Exception:
                pass
    if entity == "reactions":
        reactant_ids = form.getlist("reactant_ids")
        product_ids = form.getlist("product_ids")
        herb_ids = form.getlist("herb_ids")
        for rid in reactant_ids:
            try:
                db.execute(reaction_reactant.insert().values(reaction_id=item.id, compound_id=int(rid)))
            except Exception:
                pass
        for pid in product_ids:
            try:
                db.execute(reaction_product.insert().values(reaction_id=item.id, compound_id=int(pid)))
            except Exception:
                pass
        for hid in herb_ids:
            try:
                db.execute(reaction_herb.insert().values(reaction_id=item.id, herb_id=int(hid)))
            except Exception:
                pass
    db.commit()
    return RedirectResponse(f"/admin/{entity}", status_code=303)


@router.get("/{entity}/{item_id}/edit", response_class=HTMLResponse)
async def admin_edit_form(request: Request, entity: str, item_id: int, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    item = db.query(meta["model"]).filter(meta["model"].id == item_id).first()
    if not item:
        return RedirectResponse(f"/admin/{entity}", status_code=303)
    all_herbs = db.query(Herb).all()
    all_compounds = db.query(Compound).all()
    all_processes = db.query(DecoctionProcess).all()
    return request.app.extra["templates"].TemplateResponse(
        "admin/edit_form.html",
        {"request": request, "user": user, "entity": entity, "fields": meta["fields"], "item": item,
         "all_herbs": all_herbs, "all_compounds": all_compounds, "all_processes": all_processes},
    )


@router.post("/{entity}/{item_id}/edit")
async def admin_edit(request: Request, entity: str, item_id: int, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    item = db.query(meta["model"]).filter(meta["model"].id == item_id).first()
    if not item:
        return RedirectResponse(f"/admin/{entity}", status_code=303)
    form = await request.form()
    for f in meta["fields"]:
        old_val = getattr(item, f, None)
        new_val = form.get(f)
        if new_val == "" or new_val is None:
            new_val = None
        elif f in ("molecular_weight", "logp", "temp_min", "temp_max", "ph_min", "ph_max", "value"):
            try:
                new_val = float(new_val)
            except (ValueError, TypeError):
                new_val = None
        elif f in ("time_min", "compound_id", "decoction_process_id"):
            try:
                new_val = int(new_val)
            except (ValueError, TypeError):
                new_val = None
        if str(old_val) != str(new_val):
            _write_audit(db, user.id, entity, item_id, f, old_val, new_val)
            setattr(item, f, new_val)
    db.commit()
    return RedirectResponse(f"/admin/{entity}", status_code=303)


@router.post("/{entity}/{item_id}/delete")
async def admin_delete(request: Request, entity: str, item_id: int, db: Session = Depends(get_db)):
    _, user = await _require_user(request, db)
    if not user:
        return RedirectResponse("/admin/login", status_code=303)
    if entity not in ENTITY_META:
        return RedirectResponse("/admin", status_code=303)
    meta = ENTITY_META[entity]
    item = db.query(meta["model"]).filter(meta["model"].id == item_id).first()
    if item:
        _write_audit(db, user.id, entity, item_id, "__all__", "Deleted", None)
        db.delete(item)
        db.commit()
    return RedirectResponse(f"/admin/{entity}", status_code=303)
