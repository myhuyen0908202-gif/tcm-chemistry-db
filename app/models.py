from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey, Table, CheckConstraint, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Junction / association tables
# ---------------------------------------------------------------------------

herb_compound = Table(
    "herb_compound", Base.metadata,
    Column("herb_id", Integer, ForeignKey("herbs.id", ondelete="CASCADE"), primary_key=True),
    Column("compound_id", Integer, ForeignKey("compounds.id", ondelete="CASCADE"), primary_key=True),
)

reaction_reactant = Table(
    "reaction_reactant", Base.metadata,
    Column("reaction_id", Integer, ForeignKey("chemical_reactions.id", ondelete="CASCADE"), primary_key=True),
    Column("compound_id", Integer, ForeignKey("compounds.id", ondelete="CASCADE"), primary_key=True),
    Column("is_catalyst", Integer, default=0),
)

reaction_product = Table(
    "reaction_product", Base.metadata,
    Column("reaction_id", Integer, ForeignKey("chemical_reactions.id", ondelete="CASCADE"), primary_key=True),
    Column("compound_id", Integer, ForeignKey("compounds.id", ondelete="CASCADE"), primary_key=True),
    Column("is_major", Integer, default=1),
)

reaction_herb = Table(
    "reaction_herb", Base.metadata,
    Column("reaction_id", Integer, ForeignKey("chemical_reactions.id", ondelete="CASCADE"), primary_key=True),
    Column("herb_id", Integer, ForeignKey("herbs.id", ondelete="CASCADE"), primary_key=True),
)

formula_reaction = Table(
    "formula_reaction", Base.metadata,
    Column("formula_id", Integer, ForeignKey("formulas.id", ondelete="CASCADE"), primary_key=True),
    Column("reaction_id", Integer, ForeignKey("chemical_reactions.id", ondelete="CASCADE"), primary_key=True),
)


# ---------------------------------------------------------------------------
# Entity models
# ---------------------------------------------------------------------------

class Herb(Base):
    __tablename__ = "herbs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name_cn = Column(String(100), nullable=False, unique=True, index=True)
    name_latin = Column(String(200), nullable=True)
    medicinal_part = Column(String(200), nullable=True)
    nature_taste_meridian = Column(String(200), nullable=True)
    source_ref = Column(Text, nullable=True)

    compounds = relationship("Compound", secondary=herb_compound, back_populates="herbs")
    reaction_links = relationship("ChemicalReaction", secondary=reaction_herb, back_populates="herbs")

    def __repr__(self):
        return f"<Herb {self.name_cn}>"


class Compound(Base):
    __tablename__ = "compounds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(300), nullable=False, index=True)
    pubchem_cid = Column(String(20), nullable=True)
    cas = Column(String(30), nullable=True)
    molecular_formula = Column(String(100), nullable=True)
    molecular_weight = Column(Float, nullable=True)
    logp = Column(Float, nullable=True)
    smiles = Column(Text, nullable=True)
    structure_image_url = Column(String(500), nullable=True)

    herbs = relationship("Herb", secondary=herb_compound, back_populates="compounds")
    activities = relationship("Activity", back_populates="compound", cascade="all, delete-orphan")
    target_links = relationship("CompoundTarget", back_populates="compound", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Compound {self.name}>"


class DecoctionProcess(Base):
    __tablename__ = "decoction_processes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    temp_min = Column(Float, nullable=True)
    temp_max = Column(Float, nullable=True)
    time_min = Column(Integer, nullable=True)
    ph_min = Column(Float, nullable=True)
    ph_max = Column(Float, nullable=True)
    water_ratio = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)

    reactions = relationship("ChemicalReaction", back_populates="process")

    def __repr__(self):
        return f"<DecoctionProcess {self.name}>"


class ChemicalReaction(Base):
    __tablename__ = "chemical_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(300), nullable=False, index=True)
    reaction_type = Column(
        String(50), nullable=False,
        # 酸碱 / 氧化还原 / 水解 / 取代 / 络合 / 沉淀 / 其他
    )
    equation_text = Column(Text, nullable=True)
    equation_latex = Column(Text, nullable=True)
    conditions = Column(Text, nullable=True)
    evidence_level = Column(
        String(20), nullable=False, default="experimental"
        # experimental / computational / review
    )
    decoction_process_id = Column(Integer, ForeignKey("decoction_processes.id"), nullable=True)
    reference = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    process = relationship("DecoctionProcess", back_populates="reactions")
    herbs = relationship("Herb", secondary=reaction_herb, back_populates="reaction_links")
    reactants = relationship("Compound", secondary=reaction_reactant, backref="reactions_as_reactant")
    products = relationship("Compound", secondary=reaction_product, backref="reactions_as_product")
    formula_links = relationship("Formula", secondary=formula_reaction, back_populates="reactions")

    def __repr__(self):
        return f"<Reaction {self.name}>"


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    compound_id = Column(Integer, ForeignKey("compounds.id"), nullable=False)
    activity_type = Column(String(100), nullable=False)
    assay_type = Column(String(30), nullable=True)  # in_vitro / in_vivo
    model = Column(Text, nullable=True)
    measurement = Column(String(100), nullable=True)
    value = Column(Float, nullable=True)
    unit = Column(String(30), nullable=True)
    reference = Column(Text, nullable=True)

    compound = relationship("Compound", back_populates="activities")

    def __repr__(self):
        return f"<Activity {self.activity_type}>"


class Target(Base):
    __tablename__ = "targets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    gene_name = Column(String(50), nullable=True)
    uniprot_id = Column(String(20), nullable=True)
    pathway = Column(String(300), nullable=True)

    compound_links = relationship("CompoundTarget", back_populates="target", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Target {self.name}>"


class CompoundTarget(Base):
    __tablename__ = "compound_targets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    compound_id = Column(Integer, ForeignKey("compounds.id"), nullable=False)
    target_id = Column(Integer, ForeignKey("targets.id"), nullable=False)
    affinity_type = Column(String(30), nullable=True)  # experimental / predicted
    data_source = Column(String(300), nullable=True)
    reference = Column(Text, nullable=True)

    compound = relationship("Compound", back_populates="target_links")
    target = relationship("Target", back_populates="compound_links")


class Formula(Base):
    __tablename__ = "formulas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(300), nullable=False, index=True)
    composition_json = Column(Text, nullable=True)  # JSON: [{"herb_id":1, "dosage":"10g"}, ...]
    efficacy = Column(Text, nullable=True)
    source_classic = Column(String(500), nullable=True)

    reactions = relationship("ChemicalReaction", secondary=formula_reaction, back_populates="formula_links")

    def __repr__(self):
        return f"<Formula {self.name}>"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), nullable=False, unique=True, index=True)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), nullable=False, default="editor")  # admin / editor / viewer

    def __repr__(self):
        return f"<User {self.username}>"


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=True)
    field_name = Column(String(100), nullable=True)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    changed_at = Column(DateTime, default=utcnow)

    user = relationship("User")


class SiteConfig(Base):
    __tablename__ = "site_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), nullable=False, unique=True)
    value = Column(Text, nullable=True)
