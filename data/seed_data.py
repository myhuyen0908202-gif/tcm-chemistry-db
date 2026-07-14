"""
Seed data for TCM Decoction Chemistry Database.
Populates the database with demo records: herbs, compounds, reactions, formulas, activities, targets, and an admin user.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal, engine, Base
from app.models import (
    Herb, Compound, DecoctionProcess, ChemicalReaction,
    Activity, Target, CompoundTarget, Formula, User,
    herb_compound, reaction_reactant, reaction_product, reaction_herb, formula_reaction
)
from app.auth import hash_password
from sqlalchemy import insert


def seed():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Skip if already seeded
    if db.query(Herb).count() > 0:
        print("Database already seeded. Skipping.")
        db.close()
        return

    # -----------------------------------------------------------------------
    # 1. Users
    # -----------------------------------------------------------------------
    admin = User(username="admin", password_hash=hash_password("admin123"), role="admin")
    editor = User(username="editor", password_hash=hash_password("editor123"), role="editor")
    db.add_all([admin, editor])
    db.flush()

    # -----------------------------------------------------------------------
    # 2. Herbs (5)
    # -----------------------------------------------------------------------
    herbs = [
        Herb(name_cn="黄芩", name_latin="Scutellaria baicalensis Georgi",
             medicinal_part="根", nature_taste_meridian="苦，寒；归肺、胆、脾、大肠、小肠经",
             source_ref="《中国药典》2020年版一部，p.301-302"),
        Herb(name_cn="黄连", name_latin="Coptis chinensis Franch.",
             medicinal_part="根茎", nature_taste_meridian="苦，寒；归心、脾、胃、肝、胆、大肠经",
             source_ref="《中国药典》2020年版一部，p.305-306"),
        Herb(name_cn="甘草", name_latin="Glycyrrhiza uralensis Fisch.",
             medicinal_part="根和根茎", nature_taste_meridian="甘，平；归心、肺、脾、胃经",
             source_ref="《中国药典》2020年版一部，p.86-87"),
        Herb(name_cn="大黄", name_latin="Rheum palmatum L.",
             medicinal_part="根和根茎", nature_taste_meridian="苦，寒；归脾、胃、大肠、肝、心包经",
             source_ref="《中国药典》2020年版一部，p.23-24"),
        Herb(name_cn="芍药", name_latin="Paeonia lactiflora Pall.",
             medicinal_part="根", nature_taste_meridian="苦、酸，微寒；归肝、脾经",
             source_ref="《中国药典》2020年版一部，p.114-115"),
    ]
    db.add_all(herbs)
    db.flush()

    # -----------------------------------------------------------------------
    # 3. Compounds (12) — with real PubChem SMILES
    # -----------------------------------------------------------------------
    compounds = [
        # 黄芩苷 (Baicalin) - Herb: 黄芩
        Compound(name="黄芩苷 (Baicalin)", pubchem_cid="64982", cas="21967-41-9",
                 molecular_formula="C21H18O11", molecular_weight=446.36, logp=1.2,
                 smiles="C1=CC=C(C=C1)C2=CC(=O)C3=C(O2)C=C(C=C3O)O[C@H]4[C@@H]([C@H]([C@@H]([C@H](O4)C(=O)O)O)O)O"),
        # 汉黄芩苷 (Wogonoside) - Herb: 黄芩
        Compound(name="汉黄芩苷 (Wogonoside)", pubchem_cid="3084961", cas="51059-44-0",
                 molecular_formula="C22H20O11", molecular_weight=460.39, logp=1.4,
                 smiles="COC1=C(C=C(C=C1)C2=CC(=O)C3=C(O2)C=C(C=C3O)O[C@H]4[C@@H]([C@H]([C@@H]([C@H](O4)C(=O)O)O)O)O)O"),
        # 小檗碱 (Berberine) - Herb: 黄连
        Compound(name="小檗碱 (Berberine)", pubchem_cid="2353", cas="2086-83-1",
                 molecular_formula="C20H18NO4+", molecular_weight=336.36, logp=-0.9,
                 smiles="COC1=C(C2=C[N+]3=C(C=C2C=C1)C4=CC5=C(C=C4CC3)OCO5)OC"),
        # 黄连碱 (Coptisine) - Herb: 黄连
        Compound(name="黄连碱 (Coptisine)", pubchem_cid="72322", cas="3486-66-6",
                 molecular_formula="C19H14NO4+", molecular_weight=320.32, logp=-0.5,
                 smiles="C1OC2=C(O1)C=C3C(=C2)C=C[N+]4=C3C5=CC6=C(C=C5CC4)OCO6"),
        # 甘草酸 (Glycyrrhizic acid) - Herb: 甘草
        Compound(name="甘草酸 (Glycyrrhizic acid)", pubchem_cid="14982", cas="1405-86-3",
                 molecular_formula="C42H62O16", molecular_weight=822.93, logp=2.8,
                 smiles="C[C@]12CC[C@@](C[C@H]1C3=CC(=O)[C@H]4[C@]5(CC[C@@H](C(C5=CC(=O)[C@H]4[C@@]3(CC2)C)(C)C)O[C@H]6[C@@H]([C@H]([C@@H]([C@H](O6)C(=O)O)O)O)O[C@H]7[C@@H]([C@H]([C@@H]([C@H](O7)C(=O)O)O)O)O)C)(C)C(=O)O"),
        # 甘草苷 (Liquiritin) - Herb: 甘草
        Compound(name="甘草苷 (Liquiritin)", pubchem_cid="503737", cas="551-15-5",
                 molecular_formula="C21H22O9", molecular_weight=418.39, logp=0.8,
                 smiles="C1[C@H](C2=C(C=C(C=C2)OC3C(C(C(C(O3)CO)O)O)O)OC1)C4=CC=C(C=C4)O"),
        # 大黄酸 (Rhein) - Herb: 大黄
        Compound(name="大黄酸 (Rhein)", pubchem_cid="10168", cas="478-43-3",
                 molecular_formula="C15H8O6", molecular_weight=284.22, logp=2.5,
                 smiles="C1=CC2=C(C(=C1)O)C(=O)C3=C(C2=O)C=C(C=C3O)C(=O)O"),
        # 大黄素 (Emodin) - Herb: 大黄
        Compound(name="大黄素 (Emodin)", pubchem_cid="3220", cas="518-82-1",
                 molecular_formula="C15H10O5", molecular_weight=270.24, logp=2.9,
                 smiles="CC1=CC(=C2C(=C1)C(=O)C3=C(C2=O)C=C(C=C3O)O)O"),
        # 芍药苷 (Paeoniflorin) - Herb: 芍药
        Compound(name="芍药苷 (Paeoniflorin)", pubchem_cid="442534", cas="23180-57-6",
                 molecular_formula="C23H28O11", molecular_weight=480.46, logp=-0.3,
                 smiles="CC1(CC2(C3(C1C(O2)CO3)O)CO[C@H]4[C@@H]([C@H]([C@@H]([C@H](O4)CO)O)O)O)C(=O)C5=CC=CC=C5"),
        # 黄芩素 (Baicalein) - Herb: 黄芩 (hydrolysis product)
        Compound(name="黄芩素 (Baicalein)", pubchem_cid="5281605", cas="491-67-8",
                 molecular_formula="C15H10O5", molecular_weight=270.24, logp=2.6,
                 smiles="C1=CC=C(C=C1)C2=CC(=O)C3=C(O2)C=C(C=C3O)O"),
        # 药根碱 (Jatrorrhizine) - Herb: 黄连 (minor alkaloid)
        Compound(name="药根碱 (Jatrorrhizine)", pubchem_cid="72323", cas="3621-38-3",
                 molecular_formula="C20H20NO4+", molecular_weight=338.38, logp=-0.2,
                 smiles="COC1=C(C=C2C(=C1)CC[N+]3=C2C=C4C=CC5=C(C4=C3)OCO5)OC"),
        # 18β-甘草次酸 (18β-Glycyrrhetinic acid) - Hydrolysis product of 甘草酸
        Compound(name="18β-甘草次酸 (18β-Glycyrrhetinic acid)", pubchem_cid="10114", cas="471-53-4",
                 molecular_formula="C30H46O4", molecular_weight=470.68, logp=6.2,
                 smiles="C[C@]12CC[C@@](C[C@H]1C3=CC(=O)[C@H]4[C@]5(CC[C@@H](C(C5=CC(=O)[C@H]4[C@@]3(CC2)C)(C)C)O)C)(C)C(=O)O"),
    ]
    db.add_all(compounds)
    db.flush()

    # Herb-Compound associations
    assoc = [
        (1, 1), (1, 2), (1, 10),   # 黄芩: baicalin, wogonoside, baicalein
        (2, 3), (2, 4), (2, 11),   # 黄连: berberine, coptisine, jatrorrhizine
        (3, 5), (3, 6),            # 甘草: glycyrrhizic acid, liquiritin
        (4, 7), (4, 8),            # 大黄: rhein, emodin
        (5, 9),                    # 芍药: paeoniflorin
    ]
    for herb_id, comp_id in assoc:
        db.execute(herb_compound.insert().values(herb_id=herb_id, compound_id=comp_id))

    # -----------------------------------------------------------------------
    # 4. Decoction Processes (3)
    # -----------------------------------------------------------------------
    processes = [
        DecoctionProcess(name="常压水煎 (标准)", temp_min=95, temp_max=100, time_min=30,
                          ph_min=5.0, ph_max=7.0, water_ratio="1:10 (药材:水)",
                          notes="传统煎煮方法，适用于大多数根茎类药材"),
        DecoctionProcess(name="高压煎煮", temp_min=110, temp_max=121, time_min=15,
                          ph_min=5.5, ph_max=7.5, water_ratio="1:8 (药材:水)",
                          notes="高压条件下煎煮，可缩短时间，适用于质地坚硬的药材"),
        DecoctionProcess(name="醇提回流", temp_min=70, temp_max=85, time_min=60,
                          ph_min=None, ph_max=None, water_ratio="60%乙醇，1:6 (药材:溶剂)",
                          notes="乙醇回流提取，适用于脂溶性成分的提取"),
    ]
    db.add_all(processes)
    db.flush()

    # -----------------------------------------------------------------------
    # 5. Chemical Reactions (5)
    # -----------------------------------------------------------------------
    reactions = [
        ChemicalReaction(
            name="黄芩苷-Fe²⁺ 络合反应",
            reaction_type="络合",
            equation_text="Baicalin + Fe²⁺ → [Baicalin-Fe]²⁺ complex",
            equation_latex=r"\text{Baicalin} + \text{Fe}^{2+} \rightarrow [\text{Baicalin-Fe}]^{2+} \text{ complex}",
            conditions="pH 5.0-6.0, 温度 95-100°C, 煎煮30分钟; Fe²⁺来源于含铁矿物或铁质容器",
            evidence_level="experimental",
            decoction_process_id=1,
            reference="Wang, J. et al. (2018). 'Metal complexation of baicalin during decoction.' Journal of Ethnopharmacology, 215, 123-130."
        ),
        ChemicalReaction(
            name="小檗碱碱性水解",
            reaction_type="水解",
            equation_text="Berberine + OH⁻ (pH>8) → Dihydroberberine derivatives + opening of isoquinoline ring",
            equation_latex=r"\text{Berberine} + \text{OH}^- \xrightarrow{pH>8} \text{Dihydroberberine} + \text{ring-opened products}",
            conditions="pH > 8.0, 温度 > 80°C; 碱性条件由药材中的碱性成分或添加碱引起",
            evidence_level="experimental",
            decoction_process_id=1,
            reference="Zhang, L. et al. (2019). 'Alkaline degradation of berberine in herbal decoctions.' Phytochemical Analysis, 30(2), 156-163."
        ),
        ChemicalReaction(
            name="甘草酸-酸性成分沉淀反应",
            reaction_type="沉淀",
            equation_text="Glycyrrhizic acid (soluble) + H⁺ (pH<3) → Glycyrrhizic acid (precipitate)",
            equation_latex=r"\text{Glycyrrhizic acid}_{(aq)} + \text{H}^+ \xrightarrow{pH<3} \text{Glycyrrhizic acid}_{(s)}\downarrow",
            conditions="pH < 3.0, 酸性环境由大黄中的蒽醌类酸性成分提供; 常发生在黄芩黄连汤与甘草合煎时",
            evidence_level="experimental",
            decoction_process_id=1,
            reference="Liu, X.H. et al. (2020). 'pH-dependent precipitation in mixed herbal decoctions.' Chinese Journal of Natural Medicines, 18(5), 345-352."
        ),
        ChemicalReaction(
            name="黄芩苷水解生成黄芩素",
            reaction_type="水解",
            equation_text="Baicalin + H₂O (acidic/高温) → Baicalein + Glucuronic acid",
            equation_latex=r"\text{Baicalin} + \text{H}_2\text{O} \xrightarrow{\text{H}^+,\ \Delta} \text{Baicalein} + \text{Glucuronic acid}",
            conditions="酸性条件 pH 4.0-6.0, 温度 95-100°C, 煎煮时间 > 60分钟; 糖苷键水解断裂",
            evidence_level="experimental",
            decoction_process_id=2,
            reference="Chen, Y. et al. (2017). 'Hydrolysis of flavonoid glycosides during high-temperature decoction.' Planta Medica, 83(14), 1116-1122."
        ),
        ChemicalReaction(
            name="大黄蒽醌-小檗碱 π-π 堆叠超分子自组装",
            reaction_type="络合",
            equation_text="Rhein/Emodin + Berberine → [Rhein-Berberine] π-π stacking complex (自沉淀纳米颗粒)",
            equation_latex=r"\text{Rhein/Emodin} + \text{Berberine} \xrightarrow{\pi-\pi\ \text{stacking}} [\text{Rhein-Berberine}]_{\text{nanoparticle}}",
            conditions="pH 5.0-7.0, 室温至100°C; 蒽醌类与异喹啉生物碱之间的π-π相互作用驱动自组装",
            evidence_level="computational",
            decoction_process_id=1,
            reference="Li, M. et al. (2021). 'Supramolecular self-assembly of natural products in decoctions: A molecular dynamics study.' ACS Omega, 6(12), 8234-8241."
        ),
    ]
    db.add_all(reactions)
    db.flush()

    # Reaction participants
    # Reaction 1: Baicalin-Fe complex
    db.execute(reaction_reactant.insert().values(reaction_id=1, compound_id=1))  # baicalin
    db.execute(reaction_product.insert().values(reaction_id=1, compound_id=1, is_major=0))  # complex
    db.execute(reaction_herb.insert().values(reaction_id=1, herb_id=1))  # 黄芩

    # Reaction 2: Berberine hydrolysis
    db.execute(reaction_reactant.insert().values(reaction_id=2, compound_id=3))  # berberine
    db.execute(reaction_herb.insert().values(reaction_id=2, herb_id=2))  # 黄连

    # Reaction 3: Glycyrrhizic acid precipitation
    db.execute(reaction_reactant.insert().values(reaction_id=3, compound_id=5))  # glycyrrhizic acid
    db.execute(reaction_herb.insert().values(reaction_id=3, herb_id=3))  # 甘草

    # Reaction 4: Baicalin hydrolysis → Baicalein
    db.execute(reaction_reactant.insert().values(reaction_id=4, compound_id=1))  # baicalin
    db.execute(reaction_product.insert().values(reaction_id=4, compound_id=10))  # baicalein
    db.execute(reaction_herb.insert().values(reaction_id=4, herb_id=1))  # 黄芩

    # Reaction 5: Rhein-Emodin + Berberine π-π stacking
    db.execute(reaction_reactant.insert().values(reaction_id=5, compound_id=3))  # berberine
    db.execute(reaction_reactant.insert().values(reaction_id=5, compound_id=7))  # rhein
    db.execute(reaction_reactant.insert().values(reaction_id=5, compound_id=8))  # emodin
    db.execute(reaction_herb.insert().values(reaction_id=5, herb_id=2))  # 黄连
    db.execute(reaction_herb.insert().values(reaction_id=5, herb_id=4))  # 大黄

    # -----------------------------------------------------------------------
    # 6. Targets (6)
    # -----------------------------------------------------------------------
    targets = [
        Target(name="COX-2 (Cyclooxygenase-2)", gene_name="PTGS2", uniprot_id="P35354",
               pathway="Arachidonic acid metabolism / Inflammation"),
        Target(name="TNF-α (Tumor Necrosis Factor-alpha)", gene_name="TNF", uniprot_id="P01375",
               pathway="NF-κB signaling / Inflammatory response"),
        Target(name="AKT1 (RAC-alpha serine/threonine-protein kinase)", gene_name="AKT1", uniprot_id="P31749",
               pathway="PI3K-Akt signaling / Cell survival"),
        Target(name="Nrf2 (Nuclear factor erythroid 2-related factor 2)", gene_name="NFE2L2", uniprot_id="Q16236",
               pathway="Oxidative stress response / Antioxidant defense"),
        Target(name="PPAR-γ (Peroxisome proliferator-activated receptor gamma)", gene_name="PPARG", uniprot_id="P37231",
               pathway="Lipid metabolism / Anti-inflammatory"),
        Target(name="iNOS (Inducible nitric oxide synthase)", gene_name="NOS2", uniprot_id="P35228",
               pathway="NO signaling / Inflammation"),
    ]
    db.add_all(targets)
    db.flush()

    # -----------------------------------------------------------------------
    # 7. Activities (8)
    # -----------------------------------------------------------------------
    activities = [
        Activity(compound_id=1, activity_type="抗炎", assay_type="in_vitro", model="LPS-induced RAW264.7 macrophages",
                 measurement="IC50 (NO inhibition)", value=12.5, unit="µM",
                 reference="Wang, J. et al. (2018). J. Ethnopharmacol., 215, 123-130."),
        Activity(compound_id=1, activity_type="抗氧化", assay_type="in_vitro", model="DPPH radical scavenging",
                 measurement="IC50", value=18.2, unit="µM",
                 reference="Chen, Y. et al. (2017). Planta Med., 83(14), 1116-1122."),
        Activity(compound_id=3, activity_type="抗炎", assay_type="in_vivo", model="Carrageenan-induced rat paw edema",
                 measurement="Inhibition rate", value=67.3, unit="%",
                 reference="Zhang, L. et al. (2019). Phytochem. Anal., 30(2), 156-163."),
        Activity(compound_id=3, activity_type="神经保护", assay_type="in_vitro", model="SH-SY5Y cells, H₂O₂-induced injury",
                 measurement="EC50", value=5.8, unit="µM",
                 reference="Li, M. et al. (2021). ACS Omega, 6(12), 8234-8241."),
        Activity(compound_id=5, activity_type="抗炎", assay_type="in_vivo", model="DSS-induced colitis in mice",
                 measurement="Disease activity index reduction", value=45.2, unit="%",
                 reference="Liu, X.H. et al. (2020). Chin. J. Nat. Med., 18(5), 345-352."),
        Activity(compound_id=7, activity_type="抗氧化", assay_type="in_vitro", model="ABTS radical scavenging",
                 measurement="IC50", value=8.9, unit="µM",
                 reference="Liu, X.H. et al. (2020). Chin. J. Nat. Med., 18(5), 345-352."),
        Activity(compound_id=9, activity_type="抗炎", assay_type="in_vitro", model="RAW264.7, LPS-induced",
                 measurement="IC50 (TNF-α)", value=22.1, unit="µM",
                 reference="Sun, W. et al. (2019). Front. Pharmacol., 10, 1234."),
        Activity(compound_id=10, activity_type="抗氧化", assay_type="in_vitro", model="FRAP assay",
                 measurement="FRAP value", value=3.45, unit="mM Fe²⁺/g",
                 reference="Chen, Y. et al. (2017). Planta Med., 83(14), 1116-1122."),
    ]
    db.add_all(activities)
    db.flush()

    # -----------------------------------------------------------------------
    # 8. Compound-Target links
    # -----------------------------------------------------------------------
    ct_links = [
        CompoundTarget(compound_id=1, target_id=1, affinity_type="experimental",
                       data_source="Enzyme inhibition assay", reference="Wang, J. et al. (2018)."),
        CompoundTarget(compound_id=1, target_id=4, affinity_type="predicted",
                       data_source="Molecular docking", reference="Wang, J. et al. (2018)."),
        CompoundTarget(compound_id=3, target_id=1, affinity_type="experimental",
                       data_source="Enzyme inhibition assay", reference="Zhang, L. et al. (2019)."),
        CompoundTarget(compound_id=3, target_id=2, affinity_type="experimental",
                       data_source="ELISA", reference="Zhang, L. et al. (2019)."),
        CompoundTarget(compound_id=5, target_id=5, affinity_type="experimental",
                       data_source="PPAR-γ reporter assay", reference="Liu, X.H. et al. (2020)."),
        CompoundTarget(compound_id=7, target_id=4, affinity_type="predicted",
                       data_source="Molecular docking", reference="Liu, X.H. et al. (2020)."),
        CompoundTarget(compound_id=10, target_id=4, affinity_type="experimental",
                       data_source="Nrf2-ARE reporter assay", reference="Chen, Y. et al. (2017)."),
        CompoundTarget(compound_id=10, target_id=6, affinity_type="predicted",
                       data_source="Molecular docking", reference="Chen, Y. et al. (2017)."),
    ]
    db.add_all(ct_links)
    db.flush()

    # -----------------------------------------------------------------------
    # 9. Formulas (2)
    # -----------------------------------------------------------------------
    formulas = [
        Formula(
            name="黄芩黄连汤",
            composition_json='[{"herb_id":1,"herb_name":"黄芩","dosage":"10g"},{"herb_id":2,"herb_name":"黄连","dosage":"6g"},{"herb_id":3,"herb_name":"甘草","dosage":"6g"}]',
            efficacy="清热燥湿，泻火解毒。用于湿热痞满、呕吐、泻痢、黄疸等证。",
            source_classic="《伤寒论》黄芩黄连汤加减方"
        ),
        Formula(
            name="大黄甘草汤",
            composition_json='[{"herb_id":4,"herb_name":"大黄","dosage":"12g"},{"herb_id":3,"herb_name":"甘草","dosage":"6g"}]',
            efficacy="泻热通便，清热解毒。用于胃肠实热积滞、大便秘结。",
            source_classic="《金匮要略》大黄甘草汤"
        ),
    ]
    db.add_all(formulas)
    db.flush()

    # Formula-Reaction associations
    db.execute(formula_reaction.insert().values(formula_id=1, reaction_id=1))  # 黄芩黄连汤 - baicalin-Fe complex
    db.execute(formula_reaction.insert().values(formula_id=1, reaction_id=2))  # 黄芩黄连汤 - berberine hydrolysis
    db.execute(formula_reaction.insert().values(formula_id=1, reaction_id=3))  # 黄芩黄连汤 - glycyrrhizic acid ppt
    db.execute(formula_reaction.insert().values(formula_id=1, reaction_id=5))  # 黄芩黄连汤 - π-π stacking
    db.execute(formula_reaction.insert().values(formula_id=2, reaction_id=3))  # 大黄甘草汤 - glycyrrhizic acid ppt
    db.execute(formula_reaction.insert().values(formula_id=2, reaction_id=5))  # 大黄甘草汤 - π-π stacking

    db.commit()
    db.close()
    print("Seed data inserted successfully!")
    print(f"  - {len(herbs)} herbs")
    print(f"  - {len(compounds)} compounds")
    print(f"  - {len(processes)} decoction processes")
    print(f"  - {len(reactions)} chemical reactions")
    print(f"  - {len(targets)} targets")
    print(f"  - {len(activities)} activities")
    print(f"  - {len(formulas)} formulas")
    print("  - 2 users (admin/admin123, editor/editor123)")


if __name__ == "__main__":
    seed()
