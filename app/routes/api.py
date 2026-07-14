import json
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.database import get_db
from app.models import (
    Herb, Compound, ChemicalReaction, Formula, Target,
    Activity, DecoctionProcess, CompoundTarget,
)

router = APIRouter(prefix="/api/v1", tags=["api"])


@router.get("/herbs")
def api_herbs(
    page: int = 1,
    limit: int = 20,
    search: str = "",
    db: Session = Depends(get_db),
):
    q = db.query(Herb)
    if search:
        q = q.filter(or_(Herb.name_cn.ilike(f"%{search}%"), Herb.name_latin.ilike(f"%{search}%")))
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "data": [{"id": h.id, "name_cn": h.name_cn, "name_latin": h.name_latin,
                   "medicinal_part": h.medicinal_part, "nature_taste_meridian": h.nature_taste_meridian} for h in items],
    }


@router.get("/herbs/{herb_id}")
def api_herb_detail(herb_id: int, db: Session = Depends(get_db)):
    herb = db.query(Herb).filter(Herb.id == herb_id).first()
    if not herb:
        return {"error": "Not found"}
    return {
        "id": herb.id,
        "name_cn": herb.name_cn,
        "name_latin": herb.name_latin,
        "medicinal_part": herb.medicinal_part,
        "nature_taste_meridian": herb.nature_taste_meridian,
        "source_ref": herb.source_ref,
        "compounds": [{"id": c.id, "name": c.name} for c in herb.compounds],
        "reactions": [{"id": r.id, "name": r.name} for r in herb.reaction_links],
    }


@router.get("/compounds")
def api_compounds(
    page: int = 1,
    limit: int = 20,
    search: str = "",
    herb_id: int = None,
    db: Session = Depends(get_db),
):
    q = db.query(Compound)
    if search:
        q = q.filter(or_(Compound.name.ilike(f"%{search}%"), Compound.molecular_formula.ilike(f"%{search}%")))
    if herb_id:
        q = q.filter(Compound.herbs.any(id=herb_id))
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "data": [{
            "id": c.id, "name": c.name, "pubchem_cid": c.pubchem_cid,
            "molecular_formula": c.molecular_formula, "molecular_weight": c.molecular_weight,
            "smiles": c.smiles, "logp": c.logp,
            "herbs": [{"id": h.id, "name_cn": h.name_cn} for h in c.herbs],
        } for c in items],
    }


@router.get("/compounds/{compound_id}")
def api_compound_detail(compound_id: int, db: Session = Depends(get_db)):
    c = db.query(Compound).filter(Compound.id == compound_id).first()
    if not c:
        return {"error": "Not found"}
    return {
        "id": c.id, "name": c.name, "pubchem_cid": c.pubchem_cid,
        "cas": c.cas, "molecular_formula": c.molecular_formula,
        "molecular_weight": c.molecular_weight, "logp": c.logp,
        "smiles": c.smiles, "structure_image_url": c.structure_image_url,
        "herbs": [{"id": h.id, "name_cn": h.name_cn} for h in c.herbs],
        "activities": [{"id": a.id, "activity_type": a.activity_type, "value": a.value, "unit": a.unit} for a in c.activities],
        "targets": [{"id": t.target.id, "name": t.target.name, "affinity_type": t.affinity_type} for t in c.target_links],
        "reactant_in": [{"id": r.id, "name": r.name} for r in c.reactions_as_reactant],
        "product_in": [{"id": r.id, "name": r.name} for r in c.reactions_as_product],
    }


@router.get("/reactions")
def api_reactions(
    page: int = 1,
    limit: int = 20,
    reaction_type: str = "",
    herb_id: int = None,
    compound_id: int = None,
    db: Session = Depends(get_db),
):
    q = db.query(ChemicalReaction)
    if reaction_type:
        q = q.filter(ChemicalReaction.reaction_type == reaction_type)
    if herb_id:
        q = q.filter(ChemicalReaction.herbs.any(id=herb_id))
    if compound_id:
        from app.models import reaction_reactant
        q = q.filter(
            or_(
                ChemicalReaction.reactants.any(id=compound_id),
                ChemicalReaction.products.any(id=compound_id),
            )
        )
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "data": [{
            "id": r.id, "name": r.name, "reaction_type": r.reaction_type,
            "equation_text": r.equation_text, "evidence_level": r.evidence_level,
            "conditions": r.conditions, "reference": r.reference,
            "reactants": [{"id": c.id, "name": c.name} for c in r.reactants],
            "products": [{"id": c.id, "name": c.name} for c in r.products],
        } for r in items],
    }


@router.get("/reactions/{reaction_id}")
def api_reaction_detail(reaction_id: int, db: Session = Depends(get_db)):
    r = db.query(ChemicalReaction).filter(ChemicalReaction.id == reaction_id).first()
    if not r:
        return {"error": "Not found"}
    return {
        "id": r.id, "name": r.name, "reaction_type": r.reaction_type,
        "equation_text": r.equation_text, "equation_latex": r.equation_latex,
        "conditions": r.conditions, "evidence_level": r.evidence_level,
        "reference": r.reference, "created_at": str(r.created_at),
        "reactants": [{"id": c.id, "name": c.name} for c in r.reactants],
        "products": [{"id": c.id, "name": c.name} for c in r.products],
        "herbs": [{"id": h.id, "name_cn": h.name_cn} for h in r.herbs],
        "process": {"id": r.process.id, "name": r.process.name} if r.process else None,
    }


@router.get("/activities")
def api_activities(
    page: int = 1,
    limit: int = 20,
    compound_id: int = None,
    activity_type: str = "",
    db: Session = Depends(get_db),
):
    q = db.query(Activity)
    if compound_id:
        q = q.filter(Activity.compound_id == compound_id)
    if activity_type:
        q = q.filter(Activity.activity_type == activity_type)
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total, "page": page, "limit": limit,
        "data": [{"id": a.id, "compound_id": a.compound_id, "activity_type": a.activity_type,
                   "assay_type": a.assay_type, "model": a.model, "measurement": a.measurement,
                   "value": a.value, "unit": a.unit, "reference": a.reference} for a in items],
    }


@router.get("/targets")
def api_targets(
    page: int = 1,
    limit: int = 20,
    search: str = "",
    db: Session = Depends(get_db),
):
    q = db.query(Target)
    if search:
        q = q.filter(or_(Target.name.ilike(f"%{search}%"), Target.gene_name.ilike(f"%{search}%")))
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total, "page": page, "limit": limit,
        "data": [{"id": t.id, "name": t.name, "gene_name": t.gene_name,
                   "uniprot_id": t.uniprot_id, "pathway": t.pathway} for t in items],
    }


@router.get("/targets/{target_id}")
def api_target_detail(target_id: int, db: Session = Depends(get_db)):
    t = db.query(Target).filter(Target.id == target_id).first()
    if not t:
        return {"error": "Not found"}
    return {
        "id": t.id, "name": t.name, "gene_name": t.gene_name,
        "uniprot_id": t.uniprot_id, "pathway": t.pathway,
        "compounds": [{"id": ct.compound.id, "name": ct.compound.name,
                        "affinity_type": ct.affinity_type} for ct in t.compound_links],
    }


@router.get("/formulas")
def api_formulas(
    page: int = 1,
    limit: int = 20,
    search: str = "",
    db: Session = Depends(get_db),
):
    q = db.query(Formula)
    if search:
        q = q.filter(or_(Formula.name.ilike(f"%{search}%"), Formula.efficacy.ilike(f"%{search}%")))
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total, "page": page, "limit": limit,
        "data": [{"id": f.id, "name": f.name, "efficacy": f.efficacy,
                   "source_classic": f.source_classic} for f in items],
    }
