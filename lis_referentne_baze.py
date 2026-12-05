from typing import Dict, Tuple, Optional, List

# Exact parameter names, units of measurement, and LIS reference ranges
# Value format: (min_val, max_val, unit, category, note)
LIS_PARAMETRI_REF: Dict[str, Tuple[Optional[float], Optional[float], str, str, str]] = {
    # ---------------- HEMATOLOGY (B - Blood) ----------------
    "White Blood Cells (WBC)": (4.0, 10.0, "10^9/L", "Hematology", ""),
    "Neutrophils %": (44.0, 72.0, "%", "Hematology", ""),
    "Lymphocytes %": (20.0, 46.0, "%", "Hematology", ""),
    "Monocytes %": (2.0, 12.0, "%", "Hematology", ""),
    "Eosinophils %": (0.0, 7.0, "%", "Hematology", ""),
    "Basophils %": (0.0, 1.8, "%", "Hematology", ""),
    "Neutrophils #": (2.06, 6.50, "10^9/L", "Hematology", ""),
    "Lymphocytes #": (1.20, 5.00, "10^9/L", "Hematology", ""),
    "Monocytes #": (0.10, 0.95, "10^9/L", "Hematology", ""),
    "Eosinophils #": (0.00, 0.50, "10^9/L", "Hematology", ""),
    "Basophils #": (0.000, 0.200, "10^9/L", "Hematology", ""),
    "Red Blood Cells (RBC)": (3.80, 5.10, "10^12/L", "Hematology", ""),
    "Hemoglobin": (120.0, 157.0, "g/L", "Hematology", ""),
    "Hematocrit": (0.35, 0.47, "L/L", "Hematology", ""),
    "MCV": (80.0, 97.0, "fL", "Hematology", ""),
    "MCH": (26.0, 33.5, "pg", "Hematology", ""),
    "MCHC": (310.0, 360.0, "g/L", "Hematology", ""),
    "Platelets": (140.0, 400.0, "10^9/L", "Hematology", ""),
    "MPV": (6.9, 10.6, "fL", "Hematology", ""),

    # ---------------- BIOCHEMISTRY (S - Serum) ----------------
    "Glucose": (4.1, 5.9, "mmol/L", "Biochemistry", ""),
    "Urea": (2.5, 7.7, "mmol/L", "Biochemistry", ""),
    "Creatinine": (43.0, 88.0, "umol/L", "Biochemistry", ""),
    "Uric Acid": (155.0, 387.0, "umol/L", "Biochemistry", ""),
    "Total Bilirubin": (3.0, 21.0, "umol/L", "Biochemistry", ""),
    "Total Protein": (64.0, 82.0, "g/L", "Biochemistry", ""),
    "Albumin": (34.0, 52.0, "g/L", "Biochemistry", ""),
    "Sodium": (136.0, 146.0, "mmol/L", "Biochemistry", ""),
    "Potassium": (3.5, 5.1, "mmol/L", "Biochemistry", ""),
    "Chloride": (98.0, 109.0, "mmol/L", "Biochemistry", ""),
    "Iron": (9.0, 30.4, "umol/L", "Biochemistry", ""),
    "AST": (0.0, 40.0, "U/L", "Biochemistry", ""),
    "ALT": (0.0, 55.0, "U/L", "Biochemistry", ""),
    "LDH": (35.0, 248.0, "U/L", "Biochemistry", ""),
    "CRP": (None, 6.0, "mg/L", "Biochemistry", "Reference range: < 6.0 mg/L"),

    # ---------------- URINALYSIS - CHEMICAL (U - Urine) ----------------
    "Urine pH": (4.7, 7.8, "", "Urinalysis (Chemical)", "Lab report: pH"),
    "Urine Specific Gravity": (1.003, 1.040, "", "Urinalysis (Chemical)", "Lab report: Specific Gravity"),
    "Urine Protein": (None, 0.1, "g/L", "Urinalysis (Chemical)", "Lab report: Protein (< 0.1 g/L, Neg)"),
    "Urobilinogen": (0.0, 17.0, "umol/L", "Urinalysis (Chemical)", ""),
    "Urine Bilirubin": (0.0, 17.0, "", "Urinalysis (Chemical)", "Lab report: Bilirubin (0 - 17, Neg)"),
    "Urine Ascorbic Acid": (0.0, 6.0, "", "Urinalysis (Chemical)", "Lab report: Ascorbic Acid (0 - 6)"),

    # ---------------- URINE SEDIMENT (U - Urine) ----------------
    "Sediment Erythrocytes": (0.0, 17.0, "Ery/uL", "Urine Sediment", "Lab report: Erythrocytes / RBC (0 - 17 Ery/uL)"),
    "Sediment Leukocytes": (0.0, 28.0, "Leu/uL", "Urine Sediment", "Lab report: Leukocytes / WBC (0 - 28 Leu/uL)"),
    "Squamous Epithelial Cells": (0.0, 28.0, "", "Urine Sediment", "Lab report: Squamous ep. cells (0 - 28)"),
    "Mucus": (0.0, 28.0, "", "Urine Sediment", "Lab report: Mucus (0 - 28)"),
    "Bacteria": (0.0, 20.0, "", "Urine Sediment", "Lab report: Bacteria (0 - 20)"),
    "Calcium Oxalate Crystals": (0.0, 17.0, "", "Urine Sediment", "Lab report: Ca oxalate crystals (0 - 17)"),
}

LIS_KVALITATIVNI_URIN: Dict[str, str] = {
    "Glucose (urine)": "Negative",
    "Ketones - Acetone": "Negative / +- (sample dependent)",
    "Nitrites": "Negative (-)",
    "Hemoglobin (urine)": "Negative (-)",
    "Leukocyte Esterase": "Negative (-)",
}

LIS_ALIASI: Dict[str, str] = {
    "leukociti": "White Blood Cells (WBC)",
    "wbc": "White Blood Cells (WBC)",
    "white blood cells": "White Blood Cells (WBC)",
    "neutrofili %": "Neutrophils %",
    "limfociti %": "Lymphocytes %",
    "monociti %": "Monocytes %",
    "eozinofili %": "Eosinophils %",
    "bazofili %": "Basophils %",
    "neutrofili #": "Neutrophils #",
    "limfociti #": "Lymphocytes #",
    "monociti #": "Monocytes #",
    "eozinofili #": "Eosinophils #",
    "bazofili #": "Basophils #",
    "eritrociti": "Red Blood Cells (RBC)",
    "rbc": "Red Blood Cells (RBC)",
    "red blood cells": "Red Blood Cells (RBC)",
    "hematokrit": "Hematocrit",
    "trombociti": "Platelets",
    "plt": "Platelets",
    "glukoza": "Glucose",
    "kreatinin": "Creatinine",
    "mokraćna kiselina": "Uric Acid",
    "mokracna kiselina": "Uric Acid",
    "uric acid": "Uric Acid",
    "bilirubin ukupni": "Total Bilirubin",
    "total bilirubin": "Total Bilirubin",
    "ukupni proteini": "Total Protein",
    "total protein": "Total Protein",
    "natrijum": "Sodium",
    "kalijum": "Potassium",
    "hloridi": "Chloride",
    "gvožđe": "Iron",
    "gvozdje": "Iron",
    "iron": "Iron",
    "fe": "Iron",
    "ph": "Urine pH",
    "specifična težina": "Urine Specific Gravity",
    "specificna tezina": "Urine Specific Gravity",
    "specific gravity": "Urine Specific Gravity",
    "proteini": "Urine Protein",
    "protein": "Urine Protein",
    "askorbinska kiselina": "Urine Ascorbic Acid",
    "ascorbic acid": "Urine Ascorbic Acid",
    "skvamozne ep. ćelije": "Squamous Epithelial Cells",
    "skvamozne ep. celije": "Squamous Epithelial Cells",
    "squamous epithelial cells": "Squamous Epithelial Cells",
    "sluz": "Mucus",
    "bakterije": "Bacteria",
    "kristali ca oksalata": "Calcium Oxalate Crystals",
    "ca oxalate crystals": "Calcium Oxalate Crystals",
}


def normalizuj_naziv_parametra(naziv: str) -> str:
    if not naziv:
        return naziv
    cist = naziv.strip()
    if cist in LIS_PARAMETRI_REF:
        return cist
    low = cist.lower()
    if low in LIS_ALIASI:
        return LIS_ALIASI[low]
    for k in LIS_PARAMETRI_REF:
        if k.lower() == low:
            return k
    return cist


def dohvati_lis_opseg(naziv: str) -> Optional[Tuple[Optional[float], Optional[float], str, str, str]]:
    kanon = normalizuj_naziv_parametra(naziv)
    return LIS_PARAMETRI_REF.get(kanon)


def grupisi_lis_parametre() -> Dict[str, List[str]]:
    grupe: Dict[str, List[str]] = {}
    for naziv, (_, _, _, kat, _) in LIS_PARAMETRI_REF.items():
        grupe.setdefault(kat, []).append(naziv)
    return grupe


def formatiraj_ref_tekst(naziv: str) -> str:
    podaci = dohvati_lis_opseg(naziv)
    if not podaci:
        return "Ref: -"
    min_v, max_v, jed, _, _ = podaci
    jed_str = f" {jed}".strip()
    if min_v is not None and max_v is not None:
        return f"Ref: {min_v} - {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is None and max_v is not None:
        return f"Ref: < {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is not None and max_v is None:
        return f"Ref: > {min_v}{(' ' + jed_str) if jed_str else ''}"
    return "Ref: -"


def oceni_lis_vrednost(naziv: str, vrednost: float) -> str:
    podaci = dohvati_lis_opseg(naziv)
    if not podaci:
        return "Unknown range"
    min_v, max_v, _, _, _ = podaci
    if min_v is not None and vrednost < min_v:
        return "Below reference range (L)"
    if max_v is not None and vrednost > max_v:
        return "Above reference range (H)"
    return "Within reference range"
