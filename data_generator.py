"""
nsclc/data_generator.py
Generates synthetic NSCLC patient biomarker data for 100 patients.
"""

import random
import uuid
from datetime import date, timedelta

random.seed(42)

# --- Realistic prevalence weights (based on published NSCLC literature) ---
EGFR_OPTIONS = [
    ("None",           0.55),
    ("Exon 19 del",    0.15),
    ("L858R",          0.10),
    ("T790M",          0.06),
    ("Exon 20 ins",    0.04),
]

ALK_OPTIONS = [
    ("None",           0.96),
    ("EML4-ALK",       0.035),
    ("Other ALK",      0.005),
]

KRAS_OPTIONS = [
    ("None",           0.70),
    ("G12C",           0.13),
    ("G12D",           0.09),
    ("Other KRAS",     0.08),
]

PDL1_OPTIONS = [
    ("Negative (<1%)", 0.35),
    ("Low (1-49%)",    0.35),
    ("High (>=50%)",   0.30),
]

OTHER_OPTIONS = [
    ("None",           0.95),
    ("ROS1 fusion",    0.02),
    ("MET exon 14",    0.02),
    ("RET fusion",     0.01),
]

HISTOLOGY_OPTIONS = [
    ("Adenocarcinoma", 0.60),
    ("Squamous cell",  0.30),
    ("Large cell",     0.10),
]

STAGE_OPTIONS = [
    ("IIIA", 0.20),
    ("IIIB", 0.15),
    ("IVA",  0.35),
    ("IVB",  0.30),
]

SMOKING = [("Current/Former", 0.65), ("Never", 0.35)]
SEX     = [("Male", 0.52), ("Female", 0.48)]

THERAPY_MAP = {
    # (egfr, alk, kras, pdl1, other) -> therapy
}


def weighted_choice(options):
    labels, weights = zip(*options)
    return random.choices(labels, weights=weights, k=1)[0]


def classify(egfr, alk, kras, pdl1, other):
    """Rule-based classifier mirroring the JS widget logic."""
    sensitizing = {"Exon 19 del", "L858R"}
    if egfr in sensitizing:
        return "EGFR-mutant (sensitizing)", "Osimertinib / Erlotinib / Gefitinib", 97
    if egfr == "T790M":
        return "EGFR T790M resistance", "Osimertinib", 94
    if alk != "None":
        return "ALK-rearranged", "Alectinib / Brigatinib / Lorlatinib", 96
    if kras == "G12C":
        return "KRAS G12C", "Sotorasib / Adagrasib", 91
    if kras != "None":
        return "KRAS-mutant (non-G12C)", "Chemotherapy + immunotherapy", 82
    if other == "ROS1 fusion":
        return "ROS1-rearranged", "Entrectinib / Crizotinib", 95
    if other == "MET exon 14":
        return "MET exon 14 skipping", "Tepotinib / Capmatinib", 90
    if other == "RET fusion":
        return "RET-fusion", "Selpercatinib / Pralsetinib", 93
    if pdl1 == "High (>=50%)":
        return "PD-L1 high (no driver)", "Pembrolizumab monotherapy", 88
    return "No actionable driver", "Platinum-doublet + immunotherapy", 72


def random_dob():
    start = date(1940, 1, 1)
    end   = date(1980, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def generate_patients(n=100):
    patients = []
    for _ in range(n):
        egfr    = weighted_choice(EGFR_OPTIONS)
        alk     = weighted_choice(ALK_OPTIONS)
        kras    = weighted_choice(KRAS_OPTIONS)
        pdl1    = weighted_choice(PDL1_OPTIONS)
        other   = weighted_choice(OTHER_OPTIONS)
        histo   = weighted_choice(HISTOLOGY_OPTIONS)
        stage   = weighted_choice(STAGE_OPTIONS)
        smoke   = weighted_choice(SMOKING)
        sex     = weighted_choice(SEX)
        dob     = random_dob()
        age     = (date.today() - dob).days // 365

        # Enforce biological constraints
        if alk != "None" and egfr != "None":
            egfr = "None"   # ALK/EGFR co-mutations are extremely rare
        if kras != "None" and egfr != "None":
            egfr = "None"   # KRAS and EGFR are mutually exclusive

        classification, therapy, confidence = classify(egfr, alk, kras, pdl1, other)

        # Simulate a simple TMB score (mut/Mb)
        tmb_base = {"Squamous cell": 12, "Adenocarcinoma": 7, "Large cell": 9}
        tmb = round(random.gauss(tmb_base[histo], 4), 1)
        tmb = max(0.5, tmb)

        patients.append({
            "patient_id":     str(uuid.uuid4())[:8].upper(),
            "age":            age,
            "sex":            sex,
            "smoking_status": smoke,
            "histology":      histo,
            "stage":          stage,
            "egfr":           egfr,
            "alk":            alk,
            "kras":           kras,
            "pdl1":           pdl1,
            "other_markers":  other,
            "tmb_score":      tmb,
            "classification": classification,
            "therapy":        therapy,
            "confidence_pct": confidence,
        })
    return patients


PATIENTS = generate_patients(100)
