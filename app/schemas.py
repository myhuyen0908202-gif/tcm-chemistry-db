from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class HerbCreate(BaseModel):
    name_cn: str = Field(..., min_length=1, max_length=100)
    name_latin: Optional[str] = None
    medicinal_part: Optional[str] = None
    nature_taste_meridian: Optional[str] = None
    source_ref: Optional[str] = None


class HerbUpdate(HerbCreate):
    pass


class CompoundCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=300)
    pubchem_cid: Optional[str] = None
    cas: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    logp: Optional[float] = None
    smiles: Optional[str] = None
    structure_image_url: Optional[str] = None
    herb_ids: list[int] = []


class CompoundUpdate(CompoundCreate):
    pass


class DecoctionProcessCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    temp_min: Optional[float] = None
    temp_max: Optional[float] = None
    time_min: Optional[int] = None
    ph_min: Optional[float] = None
    ph_max: Optional[float] = None
    water_ratio: Optional[str] = None
    notes: Optional[str] = None


class ReactionCreate(BaseModel):
    name: str = Field(..., max_length=300)
    reaction_type: str
    equation_text: Optional[str] = None
    equation_latex: Optional[str] = None
    conditions: Optional[str] = None
    evidence_level: str = "experimental"
    decoction_process_id: Optional[int] = None
    reference: Optional[str] = None
    reactant_ids: list[int] = []
    product_ids: list[int] = []
    herb_ids: list[int] = []


class ActivityCreate(BaseModel):
    compound_id: int
    activity_type: str = Field(..., max_length=100)
    assay_type: Optional[str] = None
    model: Optional[str] = None
    measurement: Optional[str] = None
    value: Optional[float] = None
    unit: Optional[str] = None
    reference: Optional[str] = None


class TargetCreate(BaseModel):
    name: str = Field(..., max_length=200)
    gene_name: Optional[str] = None
    uniprot_id: Optional[str] = None
    pathway: Optional[str] = None


class CompoundTargetCreate(BaseModel):
    compound_id: int
    target_id: int
    affinity_type: Optional[str] = None
    data_source: Optional[str] = None
    reference: Optional[str] = None


class FormulaCreate(BaseModel):
    name: str = Field(..., max_length=300)
    composition_json: Optional[str] = None
    efficacy: Optional[str] = None
    source_classic: Optional[str] = None
    reaction_ids: list[int] = []


class LoginForm(BaseModel):
    username: str
    password: str
