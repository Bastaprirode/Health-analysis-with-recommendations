import io
import os
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from typing import Dict, Any, List, Tuple, Optional

from tumacenja_parametara import TUMACENJA_PARAMETARA, dohvati_detaljno_tumacenje
from lis_referentne_baze import (
    LIS_PARAMETRI_REF,
    LIS_KVALITATIVNI_URIN,
    normalizuj_naziv_parametra,
    dohvati_lis_opseg,
    grupisi_lis_parametre,
    formatiraj_ref_tekst,
    oceni_lis_vrednost,
)

SMBK_KATALOG: List[Dict[str, str]] = [
    {
        "id": "brezin_sok",
        "naziv": "Birch Sap (5L)",
        "oznaka": "100% Pure Natural Birch Sap",
        "cena": "4,500 RSD",
        "indikacija": "Supports natural detoxification, kidney & urinary tract comfort, fluid balance, and overall vitality.",
        "upotreba": "Recommended daily moderate intake according to the instructions enclosed with your report.",
        "link": "https://www.smbk.rs/shop/",
    },
    {
        "id": "tinktura_veselka",
        "naziv": "Phallus Impudicus (Stinkhorn) Mushroom Tincture",
        "oznaka": "Herbal Extract",
        "cena": "on inquiry / smbk.rs",
        "indikacija": "Natural support for the immune system, body resilience, and overall vitality.",
        "upotreba": "Taken in drops diluted in a small amount of water or herbal tea as directed.",
        "link": "https://www.smbk.rs/shop/",
    },
    {
        "id": "tinktura_sikavica",
        "naziv": "Milk Thistle Seed Tincture (100 ml)",
        "oznaka": "Silymarin / Liver Support",
        "cena": "on inquiry / smbk.rs",
        "indikacija": "Traditional herbal support for liver health and regeneration, bile flow, and digestion.",
        "upotreba": "Taken in drops before meals in consultation with a qualified professional.",
        "link": "https://www.smbk.rs/shop/",
    },
]

SIMPTOMI_VODIC: Dict[str, Dict[str, Any]] = {
    "Fatigue, weakness, and low energy": {
        "savet": "For chronic fatigue, it is helpful to check a complete blood count (RBC, hemoglobin, hematocrit, MCV, MCH, MCHC), blood glucose, liver enzymes, and core electrolytes.",
        "preporuke_zdravlje": "Establish a regular sleep schedule (7–8 hours), a light morning walk in daylight, breakfast with complex carbohydrates and protein, and steady hydration throughout the day. Avoid skipping meals and excess caffeine late in the day.",
        "analize": ["Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "Glucose", "Iron", "AST", "ALT"],
        "proizvod_id": "tinktura_veselka",
    },
    "Fluid retention, urinary tract, and kidney workload": {
        "savet": "To evaluate kidney function and the urinary tract, check urea, creatinine, electrolytes, plus chemical urinalysis and urine sediment.",
        "preporuke_zdravlje": "Drink water steadily throughout the day (avoid large amounts right before bedtime), reduce excess table salt and processed foods, and do not delay urination. Seek medical care if burning or lower back pain occurs.",
        "analize": ["Urea", "Creatinine", "Sodium", "Potassium", "Urine pH", "Urine Specific Gravity", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes"],
        "proizvod_id": "brezin_sok",
    },
    "Stomach heaviness, digestion, and liver support": {
        "savet": "For digestive discomfort and liver workload, monitor transaminases (AST, ALT), bilirubin, total protein, albumin, LDH, and CRP.",
        "preporuke_zdravlje": "Eat smaller, more frequent, lighter meals; limit fried, very fatty foods, alcohol, and sugary sodas; and include vegetables, fiber, and bitter/culinary herbs as tolerated. Take a gentle walk after larger meals instead of lying down.",
        "analize": ["AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Dizziness, unsteadiness, and lightheadedness": {
        "savet": "With dizziness and unsteadiness, it is important to assess CBC, hemoglobin, and blood glucose levels alongside hydration and blood pressure.",
        "preporuke_zdravlje": "Rise slowly from lying or sitting positions, maintain steady fluid intake and regular meals to keep blood sugar stable. Sit down immediately if sudden vertigo occurs and avoid driving or heights until evaluated.",
        "analize": ["Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "Glucose", "Sodium", "Potassium"],
        "proizvod_id": "tinktura_veselka",
    },
    "Pale skin/mucosa and shortness of breath on exertion": {
        "savet": "Pallor and tiring quickly on stairs or inclines warrant checking red blood cell parameters and serum iron.",
        "preporuke_zdravlje": "Pair iron-rich foods with vitamin C sources (bell peppers, citrus, cabbage), while spacing coffee and black tea at least 1–2 hours away from main meals. Pace physical activity to current tolerance and review results with a doctor.",
        "analize": ["Red Blood Cells (RBC)", "Hemoglobin", "Hematocrit", "MCV", "MCH", "MCHC", "Iron"],
        "proizvod_id": "tinktura_veselka",
    },
    "Headaches, tension, and eye fatigue": {
        "savet": "For frequent headaches, checking a basic CBC, blood glucose, electrolytes, and inflammatory markers is useful if symptoms persist.",
        "preporuke_zdravlje": "Take regular screen breaks (20-20-20 rule), check workspace lighting, drink enough water, and relax neck and shoulder muscles. Seek urgent emergency care for any sudden, severe thunderclap headache or neurological symptoms.",
        "analize": ["White Blood Cells (WBC)", "Hemoglobin", "Glucose", "Sodium", "CRP"],
        "proizvod_id": "brezin_sok",
    },
    "Post-meal drowsiness and energy swings": {
        "savet": "Pronounced sleepiness after eating is often linked to blood glucose regulation, meal composition, and overall metabolic status.",
        "preporuke_zdravlje": "Include protein, healthy fats, and fiber in every meal while reducing refined sugars and oversized portions. A brief 10–15 minute walk after eating supports steadier energy levels.",
        "analize": ["Glucose", "AST", "ALT", "Hemoglobin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Bloating, gas, and early fullness": {
        "savet": "With bloating and sluggish digestion, checking liver function markers, basic biochemistry, and general inflammatory markers is helpful.",
        "preporuke_zdravlje": "Eat slowly, chew food thoroughly, and track trigger foods (legumes, cabbage, carbonated drinks, artificial sweeteners). Incorporate regular moderate exercise and avoid heavy late-night dinners.",
        "analize": ["AST", "ALT", "Total Bilirubin", "Total Protein", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Muscle cramps and nighttime calf tightness": {
        "savet": "Muscle cramps often accompany electrolyte imbalances, dehydration, or kidney/metabolic strain.",
        "preporuke_zdravlje": "Replenish fluids throughout the day, especially in warm weather or during exercise, and include potassium- and magnesium-rich foods. Do gentle calf stretches before bed and keep legs warm.",
        "analize": ["Sodium", "Potassium", "Chloride", "Urea", "Creatinine", "Glucose"],
        "proizvod_id": "brezin_sok",
    },
    "Increased thirst, dry mouth, and frequent urination": {
        "savet": "Excessive thirst and frequent urination call for checking blood glucose, kidney markers, electrolytes, and a full urinalysis.",
        "preporuke_zdravlje": "Cut out sugary beverages and excess salt, monitor daily fluid intake, and note urination frequency and volume. Consult a doctor if symptoms last more than a few days or are accompanied by weight loss.",
        "analize": ["Glucose", "Urea", "Creatinine", "Sodium", "Urine pH", "Urine Specific Gravity", "Urine Protein"],
        "proizvod_id": "brezin_sok",
    },
    "Burning or frequent urination and strong urine odor": {
        "savet": "Urinary discomfort warrants chemical urinalysis and urine sediment microscopy (RBCs, WBCs, bacteria, crystals) with medical evaluation.",
        "preporuke_zdravlje": "Increase water intake to naturally flush the urinary tract, maintain good personal hygiene, and do not hold urine. Seek prompt medical care if fever, chills, or flank pain develops.",
        "analize": ["Urine pH", "Urine Specific Gravity", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes", "Bacteria"],
        "proizvod_id": "brezin_sok",
    },
    "Cloudy urine or urinary sediment / crystals": {
        "savet": "With cloudy urine or suspected sand/crystals, perform a full urinalysis and sediment exam alongside urea, creatinine, and uric acid.",
        "preporuke_zdravlje": "Maintain steady hydration all day, limit high-oxalate and high-purine foods (organ meats, concentrated broths, excess sugary drinks), and tailor your diet to urinalysis findings.",
        "analize": ["Urine pH", "Urine Specific Gravity", "Sediment Erythrocytes", "Sediment Leukocytes", "Calcium Oxalate Crystals", "Uric Acid", "Creatinine"],
        "proizvod_id": "brezin_sok",
    },
    "Swelling of ankles, feet, or eyelids (water retention)": {
        "savet": "Soft-tissue swelling calls for checking kidney markers, serum total protein and albumin, electrolytes, CRP, and urine protein.",
        "preporuke_zdravlje": "Limit sodium intake, elevate legs periodically when sitting or lying down, and avoid prolonged motionless sitting or standing. Seek immediate medical care for sudden single-leg swelling, pain, or shortness of breath.",
        "analize": ["Creatinine", "Urea", "Total Protein", "Albumin", "Sodium", "Potassium", "CRP", "Urine Protein"],
        "proizvod_id": "brezin_sok",
    },
    "Frequent colds, low immunity, and recurrent infections": {
        "savet": "For recurrent infections or slow recovery, check a complete blood count with white blood cell differential and CRP.",
        "preporuke_zdravlje": "Prioritize restorative sleep, daily fresh air, and a varied diet rich in vegetables, fruits, quality protein, and zinc. Avoid overwork and chronic stress, and monitor fevers with a physician.",
        "analize": ["White Blood Cells (WBC)", "Neutrophils %", "Lymphocytes %", "Monocytes %", "Neutrophils #", "Lymphocytes #", "CRP"],
        "proizvod_id": "tinktura_veselka",
    },
    "Allergic reactions, skin itching, or sneezing": {
        "savet": "For allergic symptoms and skin reactions, checking a complete blood count (especially eosinophils and basophils) and CRP is helpful.",
        "preporuke_zdravlje": "Minimize exposure to known allergens (pollen, dust mites, pet dander), ventilate rooms regularly, and use gentle fragrance-free skincare. Seek emergency care for shortness of breath or lip/tongue swelling.",
        "analize": ["White Blood Cells (WBC)", "Eosinophils %", "Basophils %", "Eosinophils #", "Basophils #", "CRP"],
        "proizvod_id": "tinktura_veselka",
    },
    "Joint or back pain and stiffness": {
        "savet": "For joint and spinal pain or stiffness, check inflammatory markers (CRP, LDH), uric acid, and a basic complete blood count.",
        "preporuke_zdravlje": "Combine gentle, safe mobility and core-stabilizing exercises with short walks while avoiding sudden twists or heavy bent-over lifting. See Tab 4 for targeted musculoskeletal exercise programs.",
        "analize": ["CRP", "LDH", "Uric Acid", "White Blood Cells (WBC)", "Platelets"],
        "proizvod_id": "tinktura_veselka",
    },
    "Right upper quadrant heaviness or nausea after fatty meals": {
        "savet": "These symptoms warrant checking liver enzymes (AST, ALT, LDH), bilirubin, total protein, albumin, and CRP.",
        "preporuke_zdravlje": "Choose boiled, steamed, or baked dishes with minimal oil, avoid deep-fried foods, heavy sauces, and alcohol, and eat smaller meals. See a doctor promptly for sharp right-sided abdominal pain, jaundice, or vomiting.",
        "analize": ["AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Easy bruising or prolonged bleeding": {
        "savet": "Frequent bruising without significant trauma or prolonged bleeding requires checking platelet count and a full CBC.",
        "preporuke_zdravlje": "Avoid high-impact activities, be cautious with supplements or medications affecting clotting, and get a blood count promptly. Seek urgent medical care for spontaneous nosebleeds, gum bleeding, or dark stools.",
        "analize": ["Platelets", "MPV", "Red Blood Cells (RBC)", "Hemoglobin", "Hematocrit", "White Blood Cells (WBC)"],
        "proizvod_id": "tinktura_veselka",
    },
    "Heart palpitations, nervousness, and inner restlessness": {
        "savet": "With palpitations and tension, checking electrolytes (potassium, sodium, chloride), blood glucose, basic CBC, and CRP is useful.",
        "preporuke_zdravlje": "Limit caffeine, energy drinks, nicotine, and alcohol; practice slow breathing exercises and daily outdoor walks. Seek urgent evaluation if palpitations are accompanied by chest pain, shortness of breath, or fainting.",
        "analize": ["Potassium", "Sodium", "Chloride", "Glucose", "Hemoglobin", "CRP"],
        "proizvod_id": "brezin_sok",
    },
    "Poor sleep, morning fatigue, and difficulty waking up": {
        "savet": "For persistent poor sleep and morning exhaustion, check a complete blood count, blood glucose, liver enzymes, and basic electrolytes.",
        "preporuke_zdravlje": "Keep consistent bed and wake times daily, turn off bright screens 45–60 minutes before sleep, and keep the bedroom cool, quiet, and dark. Avoid heavy meals and caffeine later in the day.",
        "analize": ["Hemoglobin", "White Blood Cells (WBC)", "Glucose", "AST", "ALT", "Sodium"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Dry skin, cracked lips, and brittle nails": {
        "savet": "Dry skin and brittle nails may reflect low hydration, micronutrient deficiencies, or metabolic workload.",
        "preporuke_zdravlje": "Drink adequate water daily, use mild syndet cleansers instead of harsh soaps, and apply moisturizer right after showering while skin is damp. Include healthy fats, vegetables, and adequate protein in your diet.",
        "analize": ["Hemoglobin", "Iron", "Total Protein", "Albumin", "Glucose", "Urine Specific Gravity"],
        "proizvod_id": "brezin_sok",
    },
    "Poor concentration, distraction, and 'brain fog'": {
        "savet": "For reduced focus and mental fatigue, check hemoglobin, iron, blood glucose, basic CBC, and liver function tests.",
        "preporuke_zdravlje": "Work in focused blocks with short breaks, prioritize regular sleep and hydration, and avoid long stretches without rest. A brief walk or stretch during the day often restores mental clarity.",
        "analize": ["Hemoglobin", "Red Blood Cells (RBC)", "MCV", "Iron", "Glucose", "AST", "ALT"],
        "proizvod_id": "tinktura_veselka",
    },
}


def grupisi_sve_parametre() -> Dict[str, List[str]]:
    return grupisi_lis_parametre()


def dohvati_opseg(param: str, pol: str = "Male") -> Optional[Tuple[Optional[float], Optional[float], str]]:
    podaci = dohvati_lis_opseg(param)
    if not podaci:
        return None
    min_v, max_v, jed, _, _ = podaci
    return (min_v, max_v, jed)


def _dostupni_tesseract_jezici() -> str:
    """Checks installed Tesseract OCR languages on the system (eng+srp or eng fallback)."""
    try:
        import pytesseract  # type: ignore
        langs = set(pytesseract.get_languages(config=""))
        if "eng" in langs and "srp" in langs:
            return "eng+srp"
        if "eng" in langs:
            return "eng"
        if "srp" in langs:
            return "srp"
    except Exception:
        pass
    return "eng"


def _pripremi_sliku_za_ocr(img, binarizuj: bool = False):
    """
    Preprocesses a lab report photo (EXIF orientation, upscaling to min 2200px width,
    contrast enhancement, and optional adaptive binarization for thin printer fonts).
    """
    from PIL import Image, ImageOps, ImageEnhance  # type: ignore
    img = ImageOps.exif_transpose(img)
    gray = ImageOps.grayscale(img)
    w, h = gray.size
    if w < 2200:
        scale = 2200.0 / max(w, 1)
        gray = gray.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.35)
    gray = ImageEnhance.Sharpness(gray).enhance(1.25)
    if binarizuj:
        try:
            import numpy as np  # type: ignore
            arr = np.array(gray, dtype=np.float32)
            small = gray.resize((max(1, gray.width // 32), max(1, gray.height // 32)), Image.Resampling.BILINEAR)
            bg = np.array(small.resize(gray.size, Image.Resampling.BILINEAR), dtype=np.float32)
            diff = bg - arr
            bw = np.where(diff > 14.0, 0, 255).astype(np.uint8)
            return Image.fromarray(bw, mode="L")
        except Exception:
            return gray.point(lambda p: 0 if p < 165 else 255, mode="L")
    return gray


def _izvuci_redove_sa_koordinatama(img, lang_str: str = "eng", psm: int = 6) -> List[str]:
    """
    Uses pytesseract image_to_data to reconstruct table rows by Y-coordinate,
    preventing adjacent rows in lab tables from merging.
    """
    import pytesseract  # type: ignore
    cfg = f"--oem 3 --psm {psm}"
    try:
        data = pytesseract.image_to_data(img, lang=lang_str, config=cfg, output_type=pytesseract.Output.DICT)
    except Exception:
        data = pytesseract.image_to_data(img, lang="eng", config=cfg, output_type=pytesseract.Output.DICT)

    n = len(data.get("text", []))
    reci = []
    for i in range(n):
        txt = (data["text"][i] or "").strip()
        if not txt:
            continue
        conf_raw = str(data["conf"][i]).strip()
        try:
            conf = float(conf_raw)
        except ValueError:
            conf = 0.0
        if conf < 10 and len(txt) > 2 and not any(c.isdigit() for c in txt):
            continue
        x = int(data["left"][i])
        y = int(data["top"][i])
        w = int(data["width"][i])
        h = int(data["height"][i])
        reci.append({"text": txt, "x": x, "y": y, "yc": y + h / 2.0, "xc": x + w / 2.0, "h": h, "w": w})

    if not reci:
        return []

    prosecna_visina = sum(r["h"] for r in reci) / max(len(reci), 1)
    prag_y = max(9.0, prosecna_visina * 0.58)

    reci.sort(key=lambda r: (r["yc"], r["x"]))
    redovi_reci: List[List[Dict[str, Any]]] = []
    for r in reci:
        najbolji_idx = -1
        najmanja_razlika = prag_y + 1.0
        for idx_red, red in enumerate(redovi_reci):
            yc_reda = sum(item["yc"] for item in red) / len(red)
            razlika = abs(r["yc"] - yc_reda)
            if razlika <= prag_y and razlika < najmanja_razlika:
                najmanja_razlika = razlika
                najbolji_idx = idx_red
        if najbolji_idx >= 0:
            redovi_reci[najbolji_idx].append(r)
        else:
            redovi_reci.append([r])

    redovi_reci.sort(key=lambda red: sum(item["yc"] for item in red) / len(red))
    linije_out: List[str] = []
    for red in redovi_reci:
        red.sort(key=lambda item: item["x"])
        linije_out.append(" ".join(item["text"] for item in red))
    return linije_out


def _ocr_putem_easyocr_ili_rapidocr(file_bytes: bytes) -> List[str]:
    """Optional fallback if Tesseract is unavailable and rapidocr_onnxruntime is installed."""
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore
        import numpy as np  # type: ignore
        from PIL import Image, ImageOps  # type: ignore
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(file_bytes))).convert("RGB")
        engine = RapidOCR()
        res, _ = engine(np.array(img))
        if not res:
            return []
        stavke = []
        for box, txt, score in res:
            ys = [pt[1] for pt in box]
            xs = [pt[0] for pt in box]
            yc = sum(ys) / len(ys)
            h = max(ys) - min(ys)
            stavke.append({"text": txt.strip(), "x": min(xs), "yc": yc, "h": max(h, 12.0)})
        stavke.sort(key=lambda r: (r["yc"], r["x"]))
        prag = max(10.0, (sum(s["h"] for s in stavke) / len(stavke)) * 0.58)
        redovi: List[List[Dict[str, Any]]] = []
        for s in stavke:
            smesten = False
            for red in redovi:
                yc_r = sum(i["yc"] for i in red) / len(red)
                if abs(s["yc"] - yc_r) <= prag:
                    red.append(s)
                    smesten = True
                    break
            if not smesten:
                redovi.append([s])
        redovi.sort(key=lambda r: sum(i["yc"] for i in r) / len(r))
        return [" ".join(i["text"] for i in sorted(r, key=lambda k: k["x"])) for r in redovi]
    except Exception:
        return []


def ekstraktuj_tekst_iz_fajla(file_bytes: bytes, filename: str) -> str:
    fname_low = (filename or "").lower()
    if fname_low.endswith(".pdf"):
        try:
            import pypdf  # type: ignore
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            tekst = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
            if tekst:
                return tekst
        except Exception:
            pass
    try:
        from PIL import Image, ImageOps  # type: ignore
        import pytesseract  # type: ignore
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(file_bytes)))
        lang_str = _dostupni_tesseract_jezici()

        pripremljena = _pripremi_sliku_za_ocr(img, binarizuj=False)
        redovi_1 = _izvuci_redove_sa_koordinatama(pripremljena, lang_str=lang_str, psm=6)

        binarizovana = _pripremi_sliku_za_ocr(img, binarizuj=True)
        redovi_2 = _izvuci_redove_sa_koordinatama(binarizovana, lang_str=lang_str, psm=6)

        redovi_3 = _izvuci_redove_sa_koordinatama(img, lang_str=lang_str, psm=4)

        kombinovano = []
        if redovi_1:
            kombinovano.append("=== OCR_PASS_1 ===")
            kombinovano.extend(redovi_1)
        if redovi_2:
            kombinovano.append("=== OCR_PASS_2 ===")
            kombinovano.extend(redovi_2)
        if redovi_3:
            kombinovano.append("=== OCR_PASS_3 ===")
            kombinovano.extend(redovi_3)

        if kombinovano:
            return "\n".join(kombinovano)

        tekst_fallback = pytesseract.image_to_string(img, lang=lang_str)
        if tekst_fallback and tekst_fallback.strip():
            return tekst_fallback
    except Exception:
        pass

    rapid_redovi = _ocr_putem_easyocr_ili_rapidocr(file_bytes)
    if rapid_redovi:
        return "=== OCR_PASS_1 ===\n" + "\n".join(rapid_redovi)
    return ""


def _koriguj_izgubljenu_decimalnu_tacku(kanon_param: str, val: float, izvorni_token: str) -> float:
    """
    Restores dropped decimal points from OCR readings (e.g., '215' -> '21.5',
    '103' -> '1.03' for Urine Specific Gravity) into physiological LIS bounds.
    """
    if "." in izvorni_token or "," in izvorni_token:
        return round(val, 2)

    lis_info = dohvati_lis_opseg(kanon_param)
    if not lis_info:
        return round(val, 2)
    min_v, max_v, _, _, _ = lis_info

    if izvorni_token.startswith("0") and len(izvorni_token) >= 2:
        try:
            cand_zero = round(float("0." + izvorni_token[1:]), 2)
            if _je_fizioloski_validno(kanon_param, cand_zero):
                return cand_zero
        except ValueError:
            pass

    if kanon_param == "Urine Specific Gravity":
        if 100 <= val <= 106:
            return round(val / 100.0, 2)
        if 1000 <= val <= 1060:
            return round(val / 1000.0, 2)
        return round(val, 2)

    if kanon_param == "Basophils #":
        if val > 0.25:
            for div in (1000.0, 100.0, 10.0):
                cand = round(val / div, 2)
                if 0.01 <= cand <= 0.25:
                    return cand
        return round(val, 2)

    celobrojni_parametri = {
        "Hemoglobin",
        "MCHC",
        "Platelets",
        "Creatinine",
        "Uric Acid",
        "Total Protein",
        "Albumin",
        "Sodium",
        "Chloride",
        "AST",
        "ALT",
        "LDH",
        "Sediment Erythrocytes",
        "Sediment Leukocytes",
        "Squamous Epithelial Cells",
        "Mucus",
        "Bacteria",
        "Calcium Oxalate Crystals",
    }
    if kanon_param in celobrojni_parametri:
        return round(val, 2)

    gornja = max_v if max_v is not None else 10.0
    donja = min_v if min_v is not None else 0.0
    if donja * 0.5 <= val <= gornja * 1.35:
        return round(val, 2)

    for div in (10.0, 100.0):
        cand = round(val / div, 2)
        if donja * 0.4 <= cand <= gornja * 1.4:
            return cand

    return round(val, 2)


def _je_fizioloski_validno(kanon_param: str, val: float) -> bool:
    """Checks whether a parsed numeric value is physiologically plausible."""
    if val <= 0.0:
        return False
    granice_razuma = {
        "White Blood Cells (WBC)": (0.5, 100.0),
        "Neutrophils %": (1.0, 99.0),
        "Lymphocytes %": (1.0, 99.0),
        "Monocytes %": (0.1, 50.0),
        "Eosinophils %": (0.01, 50.0),
        "Basophils %": (0.01, 20.0),
        "Neutrophils #": (0.05, 80.0),
        "Lymphocytes #": (0.05, 50.0),
        "Monocytes #": (0.01, 15.0),
        "Eosinophils #": (0.01, 15.0),
        "Basophils #": (0.01, 5.0),
        "Red Blood Cells (RBC)": (1.0, 10.0),
        "Hemoglobin": (30.0, 250.0),
        "Hematocrit": (0.10, 0.80),
        "MCV": (40.0, 150.0),
        "MCH": (10.0, 50.0),
        "MCHC": (200.0, 450.0),
        "Platelets": (10.0, 1500.0),
        "MPV": (3.0, 20.0),
        "Glucose": (1.0, 50.0),
        "Urea": (0.5, 60.0),
        "Creatinine": (10.0, 1500.0),
        "Uric Acid": (30.0, 1200.0),
        "Total Bilirubin": (0.5, 500.0),
        "Total Protein": (20.0, 130.0),
        "Albumin": (10.0, 80.0),
        "Sodium": (100.0, 180.0),
        "Potassium": (1.5, 9.0),
        "Chloride": (60.0, 140.0),
        "Iron": (1.0, 80.0),
        "AST": (1.0, 2000.0),
        "ALT": (1.0, 2000.0),
        "LDH": (20.0, 3000.0),
        "CRP": (0.01, 500.0),
        "Urine pH": (4.0, 9.5),
        "Urine Specific Gravity": (1.000, 1.050),
        "Urobilinogen": (0.01, 200.0),
        "Urine Ascorbic Acid": (0.01, 100.0),
        "Sediment Erythrocytes": (0.0, 500.0),
        "Sediment Leukocytes": (0.0, 500.0),
        "Squamous Epithelial Cells": (0.0, 500.0),
        "Mucus": (0.0, 500.0),
        "Bacteria": (0.0, 500.0),
        "Calcium Oxalate Crystals": (0.0, 500.0),
    }
    if kanon_param in granice_razuma:
        lo, hi = granice_razuma[kanon_param]
        return lo <= val <= hi
    return True


def _izvuci_rezultat_iz_linije(ostatak: str) -> Optional[Tuple[float, str]]:
    """Extracts the first valid result number after the parameter name, before the reference range."""
    ociscen = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\.?\b", " ", ostatak)
    ociscen = re.sub(r"\b10\s*\^?\s*(?:9|12)\s*/\s*[lL]\b", " ", ociscen)

    m_ref = re.search(r"(?:(?<![a-zA-Z0-9_])\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?\b|<\s*\d+(?:[.,]\d+)?)", ociscen)
    if m_ref and m_ref.start() > 0:
        prefiks = ociscen[:m_ref.start()].strip()
        if prefiks:
            ociscen = prefiks

    if re.search(r"\b(neg|negative|negativan|positive|pozitivan|pos|poz)\b", ociscen, flags=re.IGNORECASE):
        return None

    tokeni = re.findall(r"(?<![a-zA-Z0-9_])[-+]?\d+[.,]\d+(?=[lLhH]?\b|[^0-9.,])|(?<![a-zA-Z0-9_])[-+]?\d+(?=[lLhH]?\b|[^0-9.,])", ociscen)
    for tok in tokeni:
        try:
            val = float(tok.replace(",", "."))
            if val >= 0.0:
                return (val, tok)
        except ValueError:
            continue
    return None


def _normalizuj_liniju_za_naziv(lin: str) -> str:
    s = lin.lower()
    cir_map = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e",
        "ж": "z", "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj",
        "м": "m", "н": "n", "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s",
        "т": "t", "ћ": "c", "у": "u", "ф": "f", "х": "h", "ц": "c", "ч": "c",
        "џ": "dz", "ш": "s",
    }
    for k, v in cir_map.items():
        s = s.replace(k, v)
    repl = {"č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj"}
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"(?<=[a-z])0(?=[a-z])", "o", s)
    s = re.sub(r"(?<=[a-z])1(?=[a-z])", "l", s)
    return s


def _poklopi_naziv_fuzzy(tekst_naziva: str, kandidat_alias: str) -> bool:
    t = _normalizuj_liniju_za_naziv(tekst_naziva).strip()
    a = _normalizuj_liniju_za_naziv(kandidat_alias).strip()
    if not t or not a:
        return False
    if a in t:
        return True

    t_alpha = re.sub(r"[^a-z\s.]", "", t).strip()
    a_alpha = re.sub(r"[^a-z\s.]", "", a).strip()
    if not t_alpha or not a_alpha:
        return False

    if len(a_alpha) <= 4:
        reci = t_alpha.split()
        for r in reci:
            if r == a_alpha:
                return True
            if len(a_alpha) >= 3 and len(r) == len(a_alpha) and SequenceMatcher(None, r, a_alpha).ratio() >= 0.75:
                return True
        return False

    if len(a_alpha) >= 5 and len(t_alpha) >= 4:
        ratio = SequenceMatcher(None, t_alpha, a_alpha).ratio()
        if ratio >= 0.74:
            return True
    return False


def _detektuj_sekciju_po_ref_opsegu(lin_norm: str) -> Optional[str]:
    if re.search(r"4[.,]0\s*[-–]\s*10[.,]0", lin_norm) or re.search(r"3[.,]80\s*[-–]\s*5[.,]10", lin_norm):
        return "Hematology"
    if re.search(r"120\s*[-–]\s*157", lin_norm) or re.search(r"0[.,]35\s*[-–]\s*0[.,]47", lin_norm):
        return "Hematology"
    if re.search(r"80[.,]0\s*[-–]\s*97[.,]0", lin_norm) or re.search(r"26[.,]0\s*[-–]\s*33[.,]5", lin_norm):
        return "Hematology"
    if re.search(r"310\s*[-–]\s*360", lin_norm) or re.search(r"140\s*[-–]\s*400", lin_norm) or re.search(r"6[.,]9\s*[-–]\s*10[.,]6", lin_norm):
        return "Hematology"

    if re.search(r"4[.,]1\s*[-–]\s*5[.,]9", lin_norm) or re.search(r"2[.,]5\s*[-–]\s*7[.,]7", lin_norm):
        return "Biochemistry"
    if re.search(r"43\s*[-–]\s*88", lin_norm) or re.search(r"155\s*[-–]\s*387", lin_norm):
        return "Biochemistry"
    if re.search(r"3[.,]0\s*[-–]\s*21[.,]0", lin_norm) or re.search(r"64\s*[-–]\s*82", lin_norm) or re.search(r"34\s*[-–]\s*52", lin_norm):
        return "Biochemistry"
    if re.search(r"136\s*[-–]\s*146", lin_norm) or re.search(r"3[.,]5\s*[-–]\s*5[.,]1", lin_norm) or re.search(r"98\s*[-–]\s*109", lin_norm):
        return "Biochemistry"
    if re.search(r"9[.,]0\s*[-–]\s*30[.,]4", lin_norm) or re.search(r"0\s*[-–]\s*40\b", lin_norm) or re.search(r"0\s*[-–]\s*55\b", lin_norm):
        return "Biochemistry"
    if re.search(r"35\s*[-–]\s*248", lin_norm) or re.search(r"<\s*6[.,]0", lin_norm):
        return "Biochemistry"

    if re.search(r"4[.,]7\s*[-–]\s*7[.,]8", lin_norm) or re.search(r"1[.,]003\s*[-–]\s*1[.,]04", lin_norm):
        return "Urinalysis (Chemical)"
    if re.search(r"<\s*0[.,]1\b", lin_norm) or re.search(r"0[.,]0\s*[-–]\s*17[.,]0", lin_norm) or re.search(r"0\s*[-–]\s*6\b", lin_norm):
        return "Urinalysis (Chemical)"

    if "ery/ul" in lin_norm or "leu/ul" in lin_norm:
        return "Urine Sediment"
    if re.search(r"0\s*[-–]\s*28\b", lin_norm) or re.search(r"0\s*[-–]\s*20\b", lin_norm):
        return "Urine Sediment"
    if re.search(r"(?<!\.)\b0\s*[-–]\s*17\b(?!\.)", lin_norm) and "neg" not in lin_norm:
        return "Urine Sediment"

    return None


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    """
    Parses parameter name-value pairs from OCR text (supports both English and bilingual/European LIS reports).
    """
    rezultati: Dict[str, float] = {}
    if not tekst:
        return rezultati

    aktivna_sekcija = "Hematology"

    sekcijski_kandidati: Dict[str, List[Tuple[str, str]]] = {
        "Hematology": [
            ("White Blood Cells", "White Blood Cells (WBC)"),
            ("WBC", "White Blood Cells (WBC)"),
            ("Leukociti", "White Blood Cells (WBC)"),
            ("Leukocytes", "White Blood Cells (WBC)"),
            ("Neutrophils %", "Neutrophils %"),
            ("Neutrofili %", "Neutrophils %"),
            ("Lymphocytes %", "Lymphocytes %"),
            ("Limfociti %", "Lymphocytes %"),
            ("Monocytes %", "Monocytes %"),
            ("Monociti %", "Monocytes %"),
            ("Eosinophils %", "Eosinophils %"),
            ("Eozinofili %", "Eosinophils %"),
            ("Basophils %", "Basophils %"),
            ("Bazofili %", "Basophils %"),
            ("Neutrophils #", "Neutrophils #"),
            ("Neutrofili #", "Neutrophils #"),
            ("Lymphocytes #", "Lymphocytes #"),
            ("Limfociti #", "Lymphocytes #"),
            ("Monocytes #", "Monocytes #"),
            ("Monociti #", "Monocytes #"),
            ("Eosinophils #", "Eosinophils #"),
            ("Eozinofili #", "Eosinophils #"),
            ("Basophils #", "Basophils #"),
            ("Bazofili #", "Basophils #"),
            ("Red Blood Cells", "Red Blood Cells (RBC)"),
            ("RBC", "Red Blood Cells (RBC)"),
            ("Eritrociti", "Red Blood Cells (RBC)"),
            ("Erythrocytes", "Red Blood Cells (RBC)"),
            ("Hemoglobin", "Hemoglobin"),
            ("Hematocrit", "Hematocrit"),
            ("Hematokrit", "Hematocrit"),
            ("MCV", "MCV"),
            ("MCHC", "MCHC"),
            ("MCH", "MCH"),
            ("Platelets", "Platelets"),
            ("PLT", "Platelets"),
            ("Trombociti", "Platelets"),
            ("MPV", "MPV"),
        ],
        "Biochemistry": [
            ("Glucose", "Glucose"),
            ("Glukoza", "Glucose"),
            ("Urea", "Urea"),
            ("Creatinine", "Creatinine"),
            ("Kreatinin", "Creatinine"),
            ("Uric Acid", "Uric Acid"),
            ("Mokracna kiselina", "Uric Acid"),
            ("Total Bilirubin", "Total Bilirubin"),
            ("Bilirubin ukupni", "Total Bilirubin"),
            ("Total Protein", "Total Protein"),
            ("Ukupni proteini", "Total Protein"),
            ("Albumin", "Albumin"),
            ("Sodium", "Sodium"),
            ("Natrijum", "Sodium"),
            ("Potassium", "Potassium"),
            ("Kalijum", "Potassium"),
            ("Chloride", "Chloride"),
            ("Hloridi", "Chloride"),
            ("Iron", "Iron"),
            ("Gvozdje", "Iron"),
            ("AST", "AST"),
            ("ALT", "ALT"),
            ("LDH", "LDH"),
            ("CRP", "CRP"),
        ],
        "Urinalysis (Chemical)": [
            ("Specific Gravity", "Urine Specific Gravity"),
            ("Specificna tezina", "Urine Specific Gravity"),
            ("Urobilinogen", "Urobilinogen"),
            ("Ascorbic Acid", "Urine Ascorbic Acid"),
            ("Askorbinska kiselina", "Urine Ascorbic Acid"),
            ("Protein", "Urine Protein"),
            ("Proteini", "Urine Protein"),
            ("Bilirubin", "Urine Bilirubin"),
            ("pH", "Urine pH"),
        ],
        "Urine Sediment": [
            ("Squamous Epithelial Cells", "Squamous Epithelial Cells"),
            ("Skvamozne ep. celije", "Squamous Epithelial Cells"),
            ("Calcium Oxalate Crystals", "Calcium Oxalate Crystals"),
            ("Kristali Ca oksalata", "Calcium Oxalate Crystals"),
            ("Erythrocytes", "Sediment Erythrocytes"),
            ("Eritrociti", "Sediment Erythrocytes"),
            ("RBC", "Sediment Erythrocytes"),
            ("Leukocytes", "Sediment Leukocytes"),
            ("Leukociti", "Sediment Leukocytes"),
            ("WBC", "Sediment Leukocytes"),
            ("Bacteria", "Bacteria"),
            ("Bakterije", "Bacteria"),
            ("Mucus", "Mucus"),
            ("Sluz", "Mucus"),
        ],
    }

    leuko_bez_znaka = {
        "neutrophils": ("Neutrophils %", "Neutrophils #"),
        "neutrofili": ("Neutrophils %", "Neutrophils #"),
        "lymphocytes": ("Lymphocytes %", "Lymphocytes #"),
        "limfociti": ("Lymphocytes %", "Lymphocytes #"),
        "monocytes": ("Monocytes %", "Monocytes #"),
        "monociti": ("Monocytes %", "Monocytes #"),
        "eosinophils": ("Eosinophils %", "Eosinophils #"),
        "eozinofili": ("Eosinophils %", "Eosinophils #"),
        "basophils": ("Basophils %", "Basophils #"),
        "bazofili": ("Basophils %", "Basophils #"),
    }

    linije = [l.strip() for l in tekst.splitlines() if l.strip()]
    for lin in linije:
        lin_norm = _normalizuj_liniju_za_naziv(lin)

        if "=== ocr_pass_" in lin_norm or lin.startswith("--- "):
            aktivna_sekcija = "Hematology"
            continue

        if any(skip in lin_norm for skip in [
            "mr ph", "biohemicar", "pr. datum", "vreme verifikacije",
            "licni broj", "lbo:", "dnevni br", "ext. id", "odeljenje:",
            "uputna dijagnoza", "lekar:", "izvestaj laboratorijskih",
            "rezultati analiza su kompjuterski", "ob jagodina", "laboratorija ambulanta"
        ]):
            continue

        if "sediment" in lin_norm:
            aktivna_sekcija = "Urine Sediment"
            continue
        if "chemical" in lin_norm or "hemijski" in lin_norm or ("urin" in lin_norm and ("analysis" in lin_norm or "pregled" in lin_norm)):
            aktivna_sekcija = "Urinalysis (Chemical)"
            continue
        if "biochem" in lin_norm or "biohem" in lin_norm:
            aktivna_sekcija = "Biochemistry"
            continue
        if "hematolog" in lin_norm or "haematolog" in lin_norm:
            aktivna_sekcija = "Hematology"
            continue

        sekcija_iz_ref = _detektuj_sekciju_po_ref_opsegu(lin_norm)
        if sekcija_iz_ref:
            aktivna_sekcija = sekcija_iz_ref
        elif re.match(r"^[uU]\s+", lin) and aktivna_sekcija not in ("Urinalysis (Chemical)", "Urine Sediment"):
            aktivna_sekcija = "Urinalysis (Chemical)"
        elif re.match(r"^[sS]\s+", lin) and aktivna_sekcija == "Hematology":
            aktivna_sekcija = "Biochemistry"

        m_prvi_broj = re.search(r"(?<![a-zA-Z0-9_])\d+(?:[.,]\d+)?(?=[lLhH]?\b|[^0-9.,])", lin)
        levo_od_broja = lin[:m_prvi_broj.start()].strip() if m_prvi_broj else lin
        levo_bez_prefiksa = re.sub(r"^[ksuKSU]\s+", "", levo_od_broja).strip()
        ostatak_posle_naziva = lin[m_prvi_broj.start():] if m_prvi_broj else ""

        kandidati = list(sekcijski_kandidati.get(aktivna_sekcija, []))
        if aktivna_sekcija in ("Hematology", "Biochemistry"):
            druga = "Biochemistry" if aktivna_sekcija == "Hematology" else "Hematology"
            kandidati.extend(sekcijski_kandidati[druga])
        elif aktivna_sekcija in ("Urinalysis (Chemical)", "Urine Sediment"):
            druga_urin = "Urine Sediment" if aktivna_sekcija == "Urinalysis (Chemical)" else "Urinalysis (Chemical)"
            kandidati.extend(sekcijski_kandidati[druga_urin])

        pronadjen_kanon: Optional[str] = None

        if aktivna_sekcija in ("Hematology", "Biochemistry"):
            levo_alpha = re.sub(r"[^a-z]", "", _normalizuj_liniju_za_naziv(levo_bez_prefiksa))
            for baza_naziv, (kanon_pct, kanon_hash) in leuko_bez_znaka.items():
                if baza_naziv in levo_alpha or (len(levo_alpha) >= 6 and SequenceMatcher(None, levo_alpha, baza_naziv).ratio() >= 0.78):
                    if "%" in levo_bez_prefiksa or "%" in lin:
                        pronadjen_kanon = kanon_pct
                    elif "#" in levo_bez_prefiksa or "10^9" in lin_norm or "109" in lin_norm:
                        pronadjen_kanon = kanon_hash
                    else:
                        pronadjen_kanon = kanon_pct if kanon_pct not in rezultati else kanon_hash
                    break

        if pronadjen_kanon is None:
            for alias, kanon in kandidati:
                if kanon in ("Neutrophils %", "Lymphocytes %", "Monocytes %", "Eosinophils %", "Basophils %",
                             "Neutrophils #", "Lymphocytes #", "Monocytes #", "Eosinophils #", "Basophils #"):
                    continue
                if kanon == "Urine pH":
                    m_ph = re.search(r"(?<![a-z])p\.?\s*h(?![a-z])", _normalizuj_liniju_za_naziv(levo_bez_prefiksa))
                    if m_ph:
                        pronadjen_kanon = "Urine pH"
                        break
                    continue
                if kanon in ("Red Blood Cells (RBC)", "White Blood Cells (WBC)") and aktivna_sekcija in ("Urinalysis (Chemical)", "Urine Sediment"):
                    continue
                if kanon in ("Sediment Erythrocytes", "Sediment Leukocytes") and aktivna_sekcija in ("Hematology", "Biochemistry"):
                    continue

                if _poklopi_naziv_fuzzy(levo_bez_prefiksa, alias):
                    pronadjen_kanon = kanon
                    break

        if pronadjen_kanon is not None and ostatak_posle_naziva:
            if pronadjen_kanon in ("Urine Protein", "Urine Bilirubin") and re.search(r"\b(neg|negative|negativan|pos|positive|pozitivan)\b", ostatak_posle_naziva, flags=re.IGNORECASE):
                continue
            pronadjen_broj = _izvuci_rezultat_iz_linije(ostatak_posle_naziva)
            if pronadjen_broj is not None:
                raw_val, tok = pronadjen_broj
                korigovana_val = round(_koriguj_izgubljenu_decimalnu_tacku(pronadjen_kanon, raw_val, tok), 2)
                if _je_fizioloski_validno(pronadjen_kanon, korigovana_val):
                    if pronadjen_kanon not in rezultati:
                        rezultati[pronadjen_kanon] = korigovana_val

    return rezultati


# =========================================================================
# EXTENDED KNOWLEDGE BASE: NUTRITION, 7-DAY MEAL PLAN & MEDICINAL HERBS / RECIPES
# =========================================================================

PRAVILA_ISHRANE_PO_PARAMETRU: Dict[str, Dict[str, Any]] = {
    "Hemoglobin": {
        "nisko": [
            "Include iron-rich foods (lean red meat in moderate portions, liver, dark leafy greens, lentils, beans, pumpkin seeds) paired with vitamin C sources (bell peppers, lemon, kiwi, cabbage) to boost absorption.",
            "Separate coffee, black tea, and large amounts of dairy by at least 1–2 hours from iron-rich meals, as phytates, tannins, and calcium reduce iron uptake."
        ],
        "visoko": [
            "Maintain steady, consistent hydration throughout the day, as elevated hemoglobin often accompanies dehydration or hemoconcentration.",
            "Avoid excess salt, alcohol, and sugary beverages that place extra strain on circulation and blood viscosity."
        ]
    },
    "Red Blood Cells (RBC)": {
        "nisko": [
            "Ensure adequate intake of iron, folate (dark leafy greens, legumes, avocado), and vitamin B12 through varied, nutrient-dense meals."
        ],
        "visoko": [
            "Drink plenty of water throughout the day and monitor fluid balance, especially in warm weather or during intense physical activity."
        ]
    },
    "Hematocrit": {
        "nisko": [
            "Combine quality proteins, leafy greens, and iron-rich foods with regular meals and adequate rest."
        ],
        "visoko": [
            "Higher hematocrit frequently indicates insufficient water intake — distribute fluid intake evenly across the day and limit excess salt and alcohol."
        ]
    },
    "MCV": {
        "nisko": [
            "Microcytosis (lower MCV) most commonly indicates iron deficiency — focus on iron + vitamin C and check ferritin/iron status with a physician."
        ],
        "visoko": [
            "Macrocytosis (higher MCV) may accompany vitamin B12/folate deficiency or liver strain/alcohol — limit alcohol and enrich your diet with vegetables and nutrient-dense whole foods."
        ]
    },
    "MCH": {
        "nisko": [
            "Lower hemoglobin content per red cell (lower MCH) suggests monitoring dietary iron and vitamin C intake with medical guidance."
        ],
        "visoko": [
            "Monitor alongside MCV, MCHC, and full CBC with a moderate, balanced diet."
        ]
    },
    "MCHC": {
        "nisko": [
            "Lower MCHC (hypochromia) is typically linked to reduced hemoglobin saturation in red cells due to iron deficiency."
        ],
        "visoko": [
            "Evaluate alongside other red blood cell indices and hydration status."
        ]
    },
    "Iron": {
        "nisko": [
            "Eat iron-rich meals paired with fresh vegetables high in vitamin C; avoid consuming large amounts of milk, tea, or coffee at the same meal."
        ],
        "visoko": [
            "Avoid self-prescribed iron supplements and iron-containing multivitamins until evaluated by a physician."
        ]
    },
    "Glucose": {
        "visoko": [
            "Choose low- and medium-glycemic foods (whole grains, legumes, vegetables, nuts) and always pair carbohydrates with protein, healthy fats, and fiber.",
            "Eliminate sugary sodas, sweets, white pastries, and refined snacks; a brief 10–15 minute walk after meals supports steadier blood sugar."
        ],
        "nisko": [
            "Eat regular, smaller meals every 3–4 hours and avoid skipping breakfast to prevent sudden drops in blood sugar.",
            "Keep a balanced snack handy (e.g., a handful of walnuts/almonds with fruit or whole-grain crackers with cheese), especially if taking blood-sugar medication."
        ]
    },
    "AST": {
        "visoko": [
            "Protect the liver by avoiding alcohol, deep-fried and breaded foods, heavy sauces/mayonnaise, and excess sugar or fructose.",
            "Incorporate steamed or lightly sautéed vegetables (broccoli, cauliflower, zucchini, beets, artichoke/dandelion), lean protein sources, and moderate portions."
        ],
        "nisko": [
            "Isolated lower AST rarely carries clinical significance, though maintaining a balanced diet with adequate protein and micronutrients remains important."
        ]
    },
    "ALT": {
        "visoko": [
            "Because ALT is more specific to the liver, reducing fatty/fried foods, alcohol, sugary drinks, and excess body weight through gradual lifestyle shifts is key.",
            "Focus on vegetables, fiber, olive oil in moderation, fish, and lean poultry."
        ],
        "nisko": [
            "Maintain balanced nutrition and proper hydration."
        ]
    },
    "LDH": {
        "visoko": [
            "Elevated LDH may accompany cellular stress, inflammation, or intense physical exertion — prioritize recovery, good hydration, and avoid extreme workouts until evaluated by a doctor."
        ],
        "nisko": [
            "No specific dietary restrictions."
        ]
    },
    "Total Bilirubin": {
        "visoko": [
            "Limit alcohol, heavy fatty meals, and prolonged fasting (extended fasting can temporarily raise indirect bilirubin).",
            "Eat regular, light meals with plenty of fluids and vegetables."
        ],
        "nisko": [
            "No specific dietary restrictions."
        ]
    },
    "Total Protein": {
        "nisko": [
            "Increase quality protein intake through eggs, fish, chicken/turkey, cottage cheese, yogurt, beans, lentils, and seeds while evaluating digestion and liver/kidney status."
        ],
        "visoko": [
            "Check hydration and drink adequate water throughout the day, consulting a physician to assess protein fractions and inflammation."
        ]
    },
    "Albumin": {
        "nisko": [
            "Support albumin synthesis through regular intake of quality proteins (fish, eggs, fermented dairy, legumes) and monitoring liver and kidney health."
        ],
        "visoko": [
            "Most commonly accompanies dehydration — increase daily water intake and monitor electrolytes."
        ]
    },
    "Urea": {
        "visoko": [
            "Reduce oversized meat portions and concentrated protein supplements, limit salt, and maintain steady hydration as advised by your doctor."
        ],
        "nisko": [
            "Ensure sufficient protein and energy intake through well-balanced meals."
        ]
    },
    "Creatinine": {
        "visoko": [
            "Avoid excessive red meat and creatine supplements, reduce salt intake, and review kidney function and urinalysis with a physician."
        ],
        "nisko": [
            "Often reflects lower muscle mass — maintain moderate physical activity and adequate dietary protein."
        ]
    },
    "Uric Acid": {
        "visoko": [
            "Limit purine-rich foods (organ meats, sardines, anchovies, meat extracts/concentrated broths), restrict alcohol (especially beer and spirits) and drinks sweetened with fructose/corn syrup.",
            "Drink plenty of water daily and include cherries/sour cherries, vegetables, and low-fat dairy products."
        ],
        "nisko": [
            "Maintain a standard, varied diet."
        ]
    },
    "Sodium": {
        "visoko": [
            "Reduce table salt, cured meats, salty cheeses, packaged snacks, and canned foods while increasing plain water intake throughout the day."
        ],
        "nisko": [
            "Avoid excessive plain water loading without electrolytes and consult a physician regarding sodium intake and medications (such as diuretics)."
        ]
    },
    "Potassium": {
        "visoko": [
            "Limit very high-potassium foods (dried fruits, large amounts of bananas, tomato paste, large portions of potatoes, potassium-based salt substitutes) and contact your physician promptly."
        ],
        "nisko": [
            "Include potassium-rich foods (spinach, Swiss chard, avocado, zucchini, beans, yogurt, moderate banana) under medical supervision."
        ]
    },
    "Chloride": {
        "visoko": [
            "Reduce salt and processed food intake and ensure adequate hydration."
        ],
        "nisko": [
            "Replenish fluids and electrolytes with balanced meals and review causes of fluid loss with a physician."
        ]
    },
    "CRP": {
        "visoko": [
            "Adopt an anti-inflammatory eating pattern: more dark leafy and colorful vegetables, berries, olive oil, oily fish, and seeds (flax, chia, walnuts).",
            "Reduce refined sugars, ultra-processed foods, trans/saturated fats, and alcohol."
        ],
        "nisko": [
            "Low CRP is a favorable sign — continue an anti-inflammatory, varied whole-food diet."
        ]
    },
    "White Blood Cells (WBC)": {
        "visoko": [
            "Support your body with adequate fluids, vitamins and minerals from vegetables and fruits, quality sleep, and rest until the underlying cause is identified."
        ],
        "nisko": [
            "Pay close attention to food and hand hygiene, avoid exposure to contagious illnesses, and prioritize nutrient-dense meals and rest."
        ]
    },
    "Platelets": {
        "visoko": [
            "Maintain good hydration and avoid smoking and dehydration, as reactive platelet elevation often accompanies inflammation or low fluid intake."
        ],
        "nisko": [
            "Avoid alcohol and high-impact activities carrying a risk of bruising or trauma, and monitor levels with a physician."
        ]
    },
    "Urine pH": {
        "nisko": [
            "More acidic urine can favor certain crystal formations — increase vegetables, fruits, and water while moderating excessive meat and sugary drinks."
        ],
        "visoko": [
            "More alkaline urine may reflect diet or urinary shifts — ensure good hydration and full urinalysis review."
        ]
    },
    "Urine Specific Gravity": {
        "visoko": [
            "Higher specific gravity typically points to concentrated urine and low water intake — gradually increase fluid intake throughout the day."
        ],
        "nisko": [
            "Align fluid intake with thirst and daily physical activity."
        ]
    },
    "Urine Protein": {
        "visoko": [
            "Limit salt intake, avoid excessive protein loads, and follow up on urinalysis and kidney function with a physician."
        ],
        "nisko": [
            "Normal finding."
        ]
    },
    "Sediment Leukocytes": {
        "visoko": [
            "Increase water intake to flush the urinary tract, limit alcohol, coffee, and spicy/acidic bladder irritants, and consult a doctor."
        ],
        "nisko": [
            "Normal finding."
        ]
    },
    "Sediment Erythrocytes": {
        "visoko": [
            "Maintain good hydration, avoid strenuous exertion until evaluated, and review urine sediment findings with a physician."
        ],
        "nisko": [
            "Normal finding."
        ]
    },
    "Calcium Oxalate Crystals": {
        "visoko": [
            "Increase water intake throughout the day (aiming for pale, dilute urine), moderate high-oxalate foods (spinach, beets, chocolate, peanuts, large amounts of almonds), and maintain normal dietary calcium with meals."
        ],
        "nisko": [
            "Normal finding."
        ]
    },
}


BAZA_RECEPATA_I_BILJA: Dict[str, Dict[str, Any]] = {
    "krv_gvozdje": {
        "naziv": "Nettle Leaf & Rosehip Tonic Infusion (support for lower iron/hemoglobin)",
        "sastojci": "1 tsp dried stinging nettle leaf, 1 tsp crushed rosehips, 250 ml boiling water",
        "priprema": "Pour boiling water over nettle leaf and rosehips, cover and steep for 10–15 minutes, then strain. Drink 1–2 cups daily between meals (spaced away from medications, coffee, or black tea).",
        "napomena": "Not a substitute for prescribed iron therapy; use caution with low blood pressure or sensitive stomach."
    },
    "jetra_varenje": {
        "naziv": "Liver & Digestion Herbal Blend (Milk Thistle, Dandelion & Peppermint)",
        "sastojci": "1 tsp ground milk thistle seed, 1 tsp dandelion root/leaf, 1/2 tsp peppermint leaf, 250 ml water",
        "priprema": "Pour hot water over herbs, cover for 10 minutes, and strain (milk thistle seed can be gently simmered for 3–5 minutes). Drink 1–2 times daily before main meals.",
        "napomena": "Avoid in acute biliary obstruction, gallstones without medical clearance, or pregnancy/breastfeeding without physician approval."
    },
    "urinarni_bubrezi": {
        "naziv": "Urinary Comfort & Hydration Herbal Infusion (Birch Leaf, Corn Silk & Parsley)",
        "sastojci": "1 tsp dried birch leaf, 1 tsp corn silk, a pinch of parsley leaf, 250 ml boiling water",
        "priprema": "Pour boiling water over herbs, steep covered for 10 minutes, and strain. Sip slowly during the morning and early afternoon alongside adequate water intake.",
        "napomena": "Do not use in severe cardiac or renal edema or kidney insufficiency without explicit physician approval."
    },
    "glukoza_metabolizam": {
        "naziv": "Bilberry Leaf & Ceylon Cinnamon Tea (metabolic balance support)",
        "sastojci": "1 tsp dried bilberry leaf, a pinch of Ceylon cinnamon, 250 ml water",
        "priprema": "Gently simmer bilberry leaf for 3 minutes, add cinnamon, remove from heat, steep covered for 10 minutes, and strain. Drink 1–2 cups daily.",
        "napomena": "If you take blood-glucose-lowering medications or insulin, monitor blood sugar closely as herbs may enhance glucose-lowering effects."
    },
    "upala_imunitet_stres": {
        "naziv": "Calming Lemon Balm, Chamomile & Yarrow Infusion",
        "sastojci": "1 tsp chamomile flowers, 1 tsp lemon balm leaf, 1/2 tsp yarrow herb, 250 ml hot water",
        "priprema": "Pour hot water over herbs, cover for 8–10 minutes, and strain. Ideal in the afternoon or evening for relaxation and restful sleep.",
        "napomena": "Use caution if allergic to plants in the Asteraceae family (ragweed, chamomile, yarrow)."
    },
    "mokracna_kiselina_zglobovi": {
        "naziv": "Nettle Leaf & Goldenrod Tea (excretion & joint comfort support)",
        "sastojci": "1 tsp stinging nettle leaf, 1 tsp goldenrod herb, 250 ml hot water",
        "priprema": "Pour hot water over herbs, steep covered for 10 minutes, and strain. Drink 1–2 times daily with ample water intake.",
        "napomena": "Consult a physician if you have chronic kidney conditions or take gout or blood-pressure medications."
    }
}


def _izracunaj_korelacione_uvide(
    svi_rezultati: List[Dict[str, Any]],
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
) -> List[Dict[str, str]]:
    mapa_status = {}
    for r in svi_rezultati:
        p = r.get("parametar")
        st_s = str(r.get("status", ""))
        if "Below" in st_s or "(L)" in st_s:
            mapa_status[p] = "L"
        elif "Above" in st_s or "(H)" in st_s:
            mapa_status[p] = "H"
        else:
            mapa_status[p] = "OK"

    uvidi: List[Dict[str, str]] = []

    krv_nisko = [p for p in ("Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "MCV", "MCH", "MCHC", "Iron") if mapa_status.get(p) == "L"]
    if len(krv_nisko) >= 2 or (len(krv_nisko) == 1 and any(w in simptomi_low for w in ["fatigue", "weak", "pale", "dizz", "shortness of breath"])):
        uvidi.append({
            "obrazac": "Reduced oxygen-carrying capacity / possible iron deficiency",
            "parametri": ", ".join(krv_nisko),
            "objasnjenje": "Simultaneous reduction across multiple red blood cell parameters (especially alongside fatigue, pallor, or shortness of breath) typically warrants checking serum ferritin, iron panel, vitamin B12, and folate with a physician.",
        })

    dehid_visoko = [p for p in ("Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "Sodium", "Urea", "Urine Specific Gravity", "Total Protein", "Albumin") if mapa_status.get(p) == "H"]
    if len(dehid_visoko) >= 2:
        uvidi.append({
            "obrazac": "Signs of hemoconcentration / low fluid intake",
            "parametri": ", ".join(dehid_visoko),
            "objasnjenje": "Concurrent elevation of multiple markers related to blood density and urine concentration is frequently observed with insufficient hydration. Steady water intake and follow-up testing are recommended.",
        })

    jetra_visoko = [p for p in ("AST", "ALT", "LDH", "Total Bilirubin") if mapa_status.get(p) == "H"]
    if len(jetra_visoko) >= 2 or (len(jetra_visoko) == 1 and any(w in simptomi_low for w in ["liver", "bile", "stomach", "bloat", "nausea", "right"])):
        uvidi.append({
            "obrazac": "Metabolic and hepatic workload",
            "parametri": ", ".join(jetra_visoko),
            "objasnjenje": "Elevated transaminases or bilirubin (particularly with post-meal heaviness or bloating) suggest lightening the diet by removing fried foods and alcohol and consulting a physician.",
        })

    urin_bub = [p for p in ("Urea", "Creatinine", "Uric Acid", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes", "Calcium Oxalate Crystals") if mapa_status.get(p) == "H"]
    if len(urin_bub) >= 2:
        uvidi.append({
            "obrazac": "Urinary tract / renal excretion workload",
            "parametri": ", ".join(urin_bub),
            "objasnjenje": "Multiple deviations in kidney biochemistry and urine sediment call for good hydration, considering a urine culture or renal ultrasound per medical advice, and monitoring electrolytes.",
        })

    upala_visoko = [p for p in ("CRP", "White Blood Cells (WBC)", "Neutrophils %", "Neutrophils #", "Platelets") if mapa_status.get(p) == "H"]
    if len(upala_visoko) >= 2:
        uvidi.append({
            "obrazac": "Activated inflammatory or infectious response",
            "parametri": ", ".join(upala_visoko),
            "objasnjenje": "Combined elevation of CRP and white blood cells/neutrophils points to an active inflammatory process in the body requiring medical evaluation.",
        })

    alerg_visoko = [p for p in ("Eosinophils %", "Eosinophils #", "Basophils %", "Basophils #") if mapa_status.get(p) == "H"]
    if alerg_visoko and (len(alerg_visoko) >= 2 or any(w in simptomi_low for w in ["allerg", "itch", "sneez", "rash"])):
        uvidi.append({
            "obrazac": "Possible allergic or hypersensitivity reaction",
            "parametri": ", ".join(alerg_visoko),
            "objasnjenje": "Elevated eosinophils/basophils alongside itching, sneezing, or skin reactions most commonly accompany allergic responses.",
        })

    return uvidi


def _napravi_jelovnik_i_kupovinu(
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
    rezim_ishrane: str = "Standard (Mediterranean-Home Style)",
) -> Dict[str, Any]:
    param_set = {o.get("parametar") for o in odstupanja}
    ima_glukoza = ("Glucose" in param_set) or any(w in simptomi_low for w in ["sugar", "glucose", "thirst", "drows"])
    ima_jetra = bool(param_set & {"AST", "ALT", "LDH", "Total Bilirubin"}) or any(w in simptomi_low for w in ["liver", "bile", "stomach", "digest", "bloat", "nausea"])
    ima_krv_gvozdje = bool(param_set & {"Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "MCV", "MCH", "MCHC", "Iron"}) or any(w in simptomi_low for w in ["weak", "fatigue", "pale", "iron", "anem", "dizz"])
    ima_urin_bubrezi = bool(param_set & {"Urea", "Creatinine", "Sodium", "Potassium", "Uric Acid", "Urine pH", "Urine Specific Gravity", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes", "Calcium Oxalate Crystals"}) or any(w in simptomi_low for w in ["kidney", "urin", "swell", "crystal", "gout"])

    rez_low = (rezim_ishrane or "").lower()
    if "plant" in rez_low or "fasting" in rez_low or "vegan" in rez_low:
        dani = [
            ["Day 1", "Water-cooked oatmeal with ground flaxseed, walnuts, and blueberries", "Lentil and carrot soup + green salad with lemon and olive oil", "Zucchini and broccoli cream soup + whole-grain toast with hummus"],
            ["Day 2", "Buckwheat porridge with pumpkin seeds, cinnamon, and grated apple", "Stewed beans with vegetables (no roux) + fresh cabbage salad", "Chickpea, cucumber, bell pepper, and fresh parsley salad"],
            ["Day 3", "Whole-grain bread with avocado/tahini spread and sliced tomatoes", "Baked mackerel or trout (or mushroom risotto) + green salad", "Cauliflower and celery cream soup + roasted sunflower seeds"],
            ["Day 4", "Cooked millet with prunes/apricots and sliced almonds", "Green beans stewed with carrots, garlic, and dill + whole-grain bread", "Roasted pumpkin or zucchini with olive oil and arugula"],
            ["Day 5", "Rolled oats with chia seeds, plant milk, and raspberries", "Grilled fish (hake/salmon) or green pea stew + cabbage salad", "Vegetable soup with buckwheat and fresh parsley"],
            ["Day 6", "Polenta with olive oil and toasted sesame seeds + herbal tea", "Braised cabbage with carrots and chickpeas + green salad", "Spinach/Swiss chard and potato soup + whole-grain crackers"],
            ["Day 7", "Whole-grain toast with red bean spread and bell pepper", "Oven-baked fish or stuffed peppers with rice and vegetables + salad", "Light vegetable broth and a handful of walnuts/almonds"],
        ]
        naslov = "7-Day Meal Plan — Plant-Forward / Fasting Focus (aligned with lab report)"
        kupovina = [
            "Vegetables: zucchini, broccoli, cauliflower, cabbage, carrots, spinach/chard, cucumber, bell peppers, mushrooms, lettuce",
            "Legumes & grains: lentils, beans, chickpeas, green peas, rolled oats, buckwheat, millet, brown rice, whole-grain bread",
            "Fish & plant proteins (optional): mackerel/trout/hake, hummus, tahini",
            "Fruits & seeds: lemons, apples, berries, walnuts, almonds, pumpkin seeds, flaxseed, chia, sesame",
            "Oils & herbs: cold-pressed olive oil, Ceylon cinnamon, parsley, dill, herbal teas",
        ]
    elif "budget" in rez_low or "simple" in rez_low or "econom" in rez_low:
        dani = [
            ["Day 1", "Rolled oats cooked in water/milk with grated apple and cinnamon", "Boiled chicken (drumstick/breast) with carrots, potatoes, and cabbage salad", "2 boiled eggs, cottage cheese, and a slice of whole-grain bread"],
            ["Day 2", "2-egg scramble with scallions/bell pepper + whole-grain bread", "Bean soup without roux + cabbage salad with oil and lemon/vinegar", "Yogurt or kefir with rolled oats"],
            ["Day 3", "Cornmeal polenta with cottage cheese and plain yogurt", "Sautéed chicken liver or chicken breast with rice and seasonal salad", "Mixed vegetable soup (carrots, potatoes, zucchini, celery)"],
            ["Day 4", "Whole-grain bread with cottage cheese and fresh cucumber/tomato", "Baked sardines or mackerel with boiled potatoes and Swiss chard/cabbage", "Omelet with cheese + green salad"],
            ["Day 5", "Oatmeal with a teaspoon of sunflower/flax seeds and apple", "Stewed green peas or green beans with diced chicken + cabbage salad", "Zucchini or potato soup with cultured buttermilk/yogurt"],
            ["Day 6", "Cornbread (proja) with cottage cheese and a cup of yogurt", "Boiled beef or chicken from broth with vegetables and horseradish/salad", "Whole-grain sandwich with hard-boiled egg and fresh salad"],
            ["Day 7", "Whole-grain/oat crepes filled with cottage cheese", "Oven-roasted chicken with root vegetables and mixed salad", "Light vegetable soup and chamomile/peppermint tea"],
        ]
        naslov = "7-Day Meal Plan — Simple & Budget-Friendly Home Meals"
        kupovina = [
            "Vegetables (seasonal & affordable): cabbage, carrots, potatoes, zucchini, onions, garlic, cucumber, bell peppers, seasonal greens",
            "Proteins: eggs, chicken (whole or breast/drumsticks), sardines/mackerel, cottage cheese, yogurt/kefir, dry beans, green peas",
            "Grains: rolled oats, cornmeal (polenta), corn and whole-wheat flour, rice, whole-grain bread",
            "Fruits & extras: apples, lemons, sunflower and flax seeds, cinnamon, parsley, herbal teas",
        ]
    elif ima_glukoza:
        dani = [
            ["Day 1", "Unsweetened oatmeal with chia seeds, cinnamon, and a few blueberries", "Baked chicken or turkey, steamed broccoli and cauliflower, olive oil", "Zucchini and cottage cheese cream soup + green salad"],
            ["Day 2", "2-egg scramble with spinach and tomatoes + 1 slice whole-grain bread", "Baked mackerel or hake, lemon cabbage salad, small portion of buckwheat", "Stewed turkey with green beans and zucchini"],
            ["Day 3", "Greek yogurt or cottage cheese with ground flaxseed and walnuts", "Lean beef or veal stewed with carrots, zucchini, and peppers (no roux)", "Tuna salad (in water/olive oil) with cucumber and arugula"],
            ["Day 4", "Buckwheat porridge with almonds, cinnamon, and half a green apple", "Grilled chicken breast, braised kale/cabbage, and cucumber salad", "Mushroom and scallion omelet + green salad"],
            ["Day 5", "Whole-grain toast with mashed avocado and 1 hard-boiled egg", "Oven-baked fish (trout or salmon), Brussels sprouts/broccoli, cabbage salad", "Turkey meatballs in herbed tomato sauce + side salad"],
            ["Day 6", "Kefir or plain yogurt with oat bran and sunflower seeds", "Stewed chicken with zucchini and moderate carrots/pumpkin", "Cauliflower and broccoli cream soup + slice of cottage cheese"],
            ["Day 7", "Unsweetened buckwheat & egg crepes topped with raspberries", "Fish or lean meat of choice with large mixed salad and olive oil", "Vegetable soup with shredded chicken and fresh herbs"],
        ]
        naslov = "7-Day Meal Plan (Steady Blood Sugar, High Fiber & Balanced Meals)"
        kupovina = [
            "Vegetables: zucchini, broccoli, cauliflower, spinach, cabbage, carrots, cucumber, bell peppers, lettuce, arugula, mushrooms",
            "Proteins: chicken/turkey, fish (mackerel/hake/trout/salmon), eggs, cottage cheese, Greek yogurt/kefir",
            "Low-GI grains & seeds: rolled oats/oat bran, buckwheat, whole-grain bread, chia, ground flaxseed, walnuts, almonds",
            "Fruits & spices: green apples, blueberries/raspberries, lemons, avocado, olive oil, Ceylon cinnamon",
        ]
    elif ima_urin_bubrezi:
        dani = [
            ["Day 1", "Water-cooked oatmeal with diced apple and pumpkin seeds", "Boiled chicken, zucchini, carrots, and cucumber salad (low salt)", "Potato and zucchini soup (no roux) + small portion of cottage cheese"],
            ["Day 2", "1 boiled egg, whole-grain roll, and mild herbal tea/water", "Baked fish (hake/trout) with steamed rice and green salad", "Lightly sautéed green beans with olive oil and fresh herbs"],
            ["Day 3", "Rice or cornmeal polenta with a drizzle of olive oil and yogurt", "Stewed turkey breast with cauliflower and carrots", "Cucumber, zucchini, and mild cheese salad + whole-grain bread"],
            ["Day 4", "Whole-grain bread with unsalted butter and fresh cucumber/pepper", "Boiled veal or chicken with steamed vegetables and salad", "Vegetable soup with a moderate portion of millet or buckwheat"],
            ["Day 5", "Rolled oats with pear or apple and a pinch of cinnamon", "Baked hake with steamed zucchini and cabbage salad", "Light vegetable omelet + green salad"],
            ["Day 6", "Cornbread with low-salt cottage cheese and herbal tea/water", "Stewed white meat with zucchini and carrots", "Pumpkin/zucchini cream soup and cucumber salad"],
            ["Day 7", "Kefir/yogurt with rolled oats and fresh fruit", "Fish or lean meat of choice with boiled vegetables and salad", "Light dinner: steamed vegetables and mild cottage cheese"],
        ]
        naslov = "7-Day Meal Plan (Hydration Support, Urinary Comfort & Renal Lightness)"
        kupovina = [
            "Vegetables: zucchini, cucumber, carrots, cauliflower, green beans, pumpkin, potatoes, lettuce, cabbage",
            "Proteins & dairy: chicken/turkey, hake/trout, eggs, unsalted cottage cheese, kefir/yogurt",
            "Grains: rolled oats, rice, millet, cornmeal, whole-grain bread",
            "Fruits & extras: apples, pears, pumpkin seeds, olive oil, herbal teas (birch leaf, corn silk)",
        ]
    elif ima_krv_gvozdje:
        dani = [
            ["Day 1", "Oatmeal with pumpkin seeds, berries, and a squeeze of lemon", "Lean beef or veal with spinach/Swiss chard and fresh bell pepper salad (vitamin C)", "Lentil and vegetable cream soup + side salad"],
            ["Day 2", "2 eggs with bell peppers and fresh parsley + whole-grain bread", "Pan-seared liver or chicken (moderate) with lemon cabbage salad", "Stewed beans or chickpeas with vegetables and salad"],
            ["Day 3", "Kefir/yogurt with rolled oats and a few prunes/dried apricots", "Fish (mackerel/salmon/hake) with steamed vegetables and beet salad", "Vegetable soup with turkey and dark leafy greens"],
            ["Day 4", "Whole-grain toast with chickpea hummus and sliced bell pepper", "Stewed beef or turkey with broccoli and arugula salad", "Zucchini and cottage cheese cream soup"],
            ["Day 5", "Buckwheat porridge with sunflower seeds and citrus fruit/kiwi", "Chicken with vegetables and fresh shredded cabbage salad", "Egg, bean, cucumber, and parsley salad"],
            ["Day 6", "Spinach and mushroom omelet + whole-grain roll", "Fish or lean meat with vegetables and lemon-dressed salad", "Vegetable and brown rice cream soup"],
            ["Day 7", "Oatmeal with cinnamon, pumpkin seeds, and fresh fruit", "Stewed meat of choice with mixed garden salad", "Light vegetable soup and a slice of cheese"],
        ]
        naslov = "7-Day Meal Plan (Iron, Vitamin C & Blood Count Recovery Focus)"
        kupovina = [
            "Iron sources: lean beef/veal, chicken/turkey, liver (occasional), lentils, beans, chickpeas, spinach, Swiss chard, pumpkin seeds",
            "Vitamin C sources: fresh bell peppers, lemons, cabbage, broccoli, kiwi/citrus, fresh parsley, beets",
            "Grains & dairy: rolled oats, buckwheat, whole-grain bread, eggs, cottage cheese, kefir/yogurt",
            "Herbs & oils: olive oil, stinging nettle and rosehip tea",
        ]
    elif ima_jetra:
        dani = [
            ["Day 1", "Oatmeal with stewed apple and cinnamon (no added sugar)", "Poached or grilled chicken breast, steamed broccoli and carrots, drizzle of olive oil", "Light zucchini and green vegetable cream soup"],
            ["Day 2", "Boiled egg or egg whites with low-fat cottage cheese and whole-grain bread", "Baked hake or trout with boiled potatoes/rice and green salad", "Stewed green beans with a touch of olive oil"],
            ["Day 3", "Buckwheat porridge with fresh herbs and steamed vegetables", "Stewed turkey breast with zucchini and cauliflower", "Cucumber, arugula, and low-fat cottage cheese salad"],
            ["Day 4", "Low-fat yogurt or kefir with rolled oats", "Boiled lean beef/veal with carrots, beets, and cabbage salad", "Vegetable soup without roux"],
            ["Day 5", "Whole-grain toast with cottage cheese and tomato/cucumber", "Steamed or baked fish with vegetables and green salad", "Lightly sautéed zucchini and mushrooms (moderate) + salad"],
            ["Day 6", "Millet or oat porridge with a small portion of fruit", "Chicken breast with broccoli and zucchini and a touch of olive oil", "Light vegetable soup and mild cheese"],
            ["Day 7", "Oatmeal with cinnamon and grated apple", "Fish or lean meat with boiled vegetables and salad", "Light dinner: clear vegetable soup"],
        ]
        naslov = "7-Day Meal Plan (Liver & Digestive Relief — Light, Non-Fried Meals)"
        kupovina = [
            "Vegetables: zucchini, broccoli, cauliflower, carrots, green beans, beets, cabbage, cucumber, arugula",
            "Light proteins: chicken/turkey breast, hake/trout, low-fat cottage cheese, kefir/yogurt, eggs",
            "Grains & fruits: rolled oats, buckwheat, millet, rice, apples, lemons",
            "Oils & herbs: cold-pressed olive oil, milk thistle, dandelion, peppermint",
        ]
    else:
        dani = [
            ["Day 1", "Oatmeal with mixed seeds and fresh fruit", "Vegetable soup, grilled chicken or fish, green salad", "Zucchini and cottage cheese cream soup"],
            ["Day 2", "Eggs (poached or boiled) with vegetables and whole-grain bread", "Stewed turkey or fish, steamed vegetables, cabbage salad", "Kefir or plain yogurt with rolled oats"],
            ["Day 3", "Buckwheat or oat porridge with nuts and berries", "Lean meat or fish with vegetables and mixed salad", "Vegetable soup and a portion of cottage cheese"],
            ["Day 4", "Whole-grain sandwich with cottage cheese, vegetables, and greens", "Stewed chicken with vegetables and side salad", "Vegetable cream soup with a drizzle of olive oil"],
            ["Day 5", "Yogurt or kefir with seeds (flax, chia, sunflower) and fruit", "Oven-baked fish with roasted vegetables and salad", "Light dinner: vegetables and cheese/eggs"],
            ["Day 6", "Oatmeal with cinnamon and apple/berries", "Stewed lean meat or legumes with vegetables and salad", "Mixed vegetable cream soup"],
            ["Day 7", "Eggs and whole-grain bread with fresh vegetables", "Fish or meat of choice with a large garden salad", "Light vegetable soup and herbal tea"],
        ]
        naslov = "7-Day Meal Plan (Balanced Mediterranean-Home Style Nutrition)"
        kupovina = [
            "Vegetables: zucchini, broccoli, cauliflower, spinach/chard, cabbage, carrots, cucumber, bell peppers, lettuce, beets",
            "Fruits: lemons, apples, berries, pears or citrus",
            "Proteins & dairy: chicken/turkey, fish, eggs, cottage cheese, kefir/yogurt, beans/lentils",
            "Grains & seeds: rolled oats, buckwheat, whole-grain bread/rice, pumpkin seeds, flaxseed, chia, walnuts/almonds",
            "Pantry & herbs: olive oil, cinnamon, parsley, herbal teas (nettle, rosehip, peppermint, chamomile, birch leaf)",
        ]

    return {
        "naslov": naslov,
        "dani": dani,
        "lista_kupovina": kupovina,
    }


# =========================================================================
# INFORMATIONAL GUIDELINES: DIETARY SUPPLEMENTS & MEDICATION CLASSES
# (STRICTLY INFORMATIONAL — DOES NOT REPLACE MEDICAL OR PHARMACY ADVICE)
# =========================================================================

INFORMATIVNO_UPOZORENJE_SUPLEMENTI_LEKOVI = (
    "INFORMATIONAL DISCLAIMER: The dietary supplements and medication classes listed below are "
    "strictly for informational and educational purposes. They do not constitute a prescription, "
    "medical diagnosis, or substitute for professional medical or pharmacist advice. Any supplement "
    "or medication (especially in chronic conditions, pregnancy, breastfeeding, or concurrent drug therapy) "
    "requires prior review of interactions and dosing with a qualified healthcare professional."
)

BAZA_SUPLEMENTI_I_LEKOVI: Dict[str, Dict[str, Any]] = {
    "krv_gvozdje": {
        "oblast": "Complete Blood Count, Hemoglobin & Iron (fatigue, pallor, weakness)",
        "suplementi": [
            "Iron supplementation (e.g., iron bisglycinate or ferrous sulfate with vitamin C) — only when iron/ferritin deficiency is confirmed by lab tests, spaced away from coffee, tea, calcium, and antacids.",
            "Vitamin C (ascorbic acid) — supports absorption of non-heme iron from food or supplements.",
            "B-Complex vitamins (especially vitamin B12 and folic acid / folate) — guided by red cell indices (MCV/MCH) and CBC findings."
        ],
        "grupe_lekova": [
            "Prescription iron preparations and anti-anemic medications — prescribed by a physician based on underlying cause; never take blindly when iron is elevated or during active inflammation.",
            "Parenteral (IV/IM) iron or vitamin B12 therapy — administered solely in a healthcare setting under medical supervision when oral therapy is unsuitable or insufficient."
        ],
        "napomena": "Excess iron can be harmful; checking serum iron, TIBC/UIBC, and ferritin with a physician is recommended before starting iron."
    },
    "glukoza_metabolizam": {
        "oblast": "Blood Glucose & Metabolic Balance (thirst, post-meal drowsiness)",
        "suplementi": [
            "Soluble dietary fiber (e.g., psyllium husk / beta-glucans) — supports a slower post-meal glucose rise alongside adequate water intake.",
            "Magnesium and Vitamin D (with level testing) — frequently considered as part of general metabolic and neuromuscular support.",
            "Alpha-lipoic acid or chromium/cinnamon extracts — informational only as dietary adjuncts; use caution due to potential blood-sugar-lowering effects."
        ],
        "grupe_lekova": [
            "Oral antihyperglycemic agents (e.g., biguanides / metformin, sulfonylureas, SGLT2 inhibitors, DPP-4 inhibitors) — strictly by physician prescription.",
            "Insulin therapy — individually titrated under close medical supervision."
        ],
        "napomena": "For individuals already taking diabetes medications or insulin, supplements and dietary changes can affect hypoglycemia risk."
    },
    "jetra_varenje": {
        "oblast": "Liver & Digestion (AST, ALT, LDH, bilirubin, stomach heaviness, bloating)",
        "suplementi": [
            "Milk thistle seed extract (standardized to silymarin) — traditionally used as herbal support for liver function.",
            "Digestive enzymes or probiotics / beneficial bacterial strains — informational support for bloating and digestive comfort as tolerated.",
            "Artichoke leaf or peppermint/ginger — mild herbal digestive support (use caution with gallstones or acid reflux)."
        ],
        "grupe_lekova": [
            "Hepatoprotective agents and targeted liver therapies — strictly under physician or gastroenterologist evaluation.",
            "Antacids, proton pump inhibitors (PPIs), or antispasmodics — used symptomatically per physician or pharmacist guidance."
        ],
        "napomena": "When liver enzymes are elevated, avoid self-medicating with potentially hepatotoxic substances or high-dose supplements."
    },
    "bubreg_urin_elektroliti": {
        "oblast": "Kidneys, Electrolytes & Urinary Tract (urea, creatinine, sodium, potassium, urinalysis)",
        "suplementi": [
            "Electrolytes (sodium, potassium, magnesium) — targeted use only when a confirmed deficit or fluid loss exists (sweating, vomiting, diarrhea); supplemental potassium can be hazardous in hyperkalemia or kidney impairment.",
            "Cranberry extract, D-mannose, or urinary herbal blends — informational urinary comfort support alongside hydration; does not replace infection treatment."
        ],
        "grupe_lekova": [
            "Urinary antiseptics and antibiotics for urinary tract infections — strictly by physician prescription (ideally guided by urinalysis / urine culture).",
            "Diuretics and antihypertensive / renoprotective medications — strictly under medical supervision with electrolyte and creatinine monitoring."
        ],
        "napomena": "Elevated creatinine, urea, potassium, or urine protein requires medical evaluation before introducing any supplements."
    },
    "mokracna_kiselina_zglobovi": {
        "oblast": "Uric Acid, Joints & Musculoskeletal Comfort (joint pain/stiffness)",
        "suplementi": [
            "Omega-3 fatty acids (EPA/DHA) — informational anti-inflammatory and joint comfort support.",
            "Vitamin D, magnesium, or collagen / glucosamine — dietary and mobility adjuncts; verify drug interactions.",
            "Tart cherry extract — frequently referenced in the context of uric acid metabolism."
        ],
        "grupe_lekova": [
            "Analgesics and nonsteroidal anti-inflammatory drugs (NSAIDs) — short-term use with caution (gastric, renal, blood pressure risks) per physician/pharmacist advice.",
            "Urate-lowering therapies (e.g., xanthine oxidase inhibitors or uricosurics) — strictly by physician prescription and protocol."
        ],
        "napomena": "Sudden, severe joint pain and swelling requires prompt medical examination for accurate diagnosis and safe treatment."
    },
    "upala_imunitet_stres": {
        "oblast": "Inflammatory Markers (CRP, WBC), Immunity, Stress & Sleep",
        "suplementi": [
            "Vitamin D3 and zinc — common nutritional immune support; avoid prolonged high-dose zinc without supervision (can deplete copper).",
            "Omega-3 fatty acids — informational support for general inflammatory balance.",
            "Magnesium, L-theanine, lemon balm, valerian, or melatonin — informational evening relaxation and sleep hygiene support."
        ],
        "grupe_lekova": [
            "Antipyretics and analgesics (e.g., acetaminophen/paracetamol) — symptomatic use only within maximum daily limits per pharmacist/physician advice.",
            "Antibiotics and immunomodulators — strictly when prescribed by a physician."
        ],
        "napomena": "Elevated CRP or white blood cells warrants medical evaluation to identify the source of inflammation or infection before starting therapy."
    }
}


def _izracunaj_suplemente_i_lekove(
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
) -> Dict[str, Any]:
    param_set = {o.get("parametar") for o in odstupanja}
    aktivne_oblasti: List[str] = []

    def _dodaj_obl(klj: str) -> None:
        if klj in BAZA_SUPLEMENTI_I_LEKOVI and klj not in aktivne_oblasti:
            aktivne_oblasti.append(klj)

    if bool(param_set & {"Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "MCV", "MCH", "MCHC", "Iron"}) or any(
        w in simptomi_low for w in ["fatigue", "weak", "pale", "iron", "anem", "dizz", "shortness", "concentrat", "brain fog"]
    ):
        _dodaj_obl("krv_gvozdje")

    if ("Glucose" in param_set) or any(
        w in simptomi_low for w in ["sugar", "glucose", "thirst", "drows"]
    ):
        _dodaj_obl("glukoza_metabolizam")

    if bool(param_set & {"AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin"}) or any(
        w in simptomi_low for w in ["liver", "bile", "stomach", "digest", "bloat", "nausea", "right"]
    ):
        _dodaj_obl("jetra_varenje")

    if bool(
        param_set
        & {
            "Urea",
            "Creatinine",
            "Sodium",
            "Potassium",
            "Chloride",
            "Urine pH",
            "Urine Specific Gravity",
            "Urine Protein",
            "Sediment Leukocytes",
            "Sediment Erythrocytes",
            "Calcium Oxalate Crystals",
        }
    ) or any(w in simptomi_low for w in ["kidney", "urin", "swell", "crystal", "cramp"]):
        _dodaj_obl("bubreg_urin_elektroliti")

    if ("Uric Acid" in param_set) or any(
        w in simptomi_low for w in ["joint", "back", "stiff", "gout", "uric"]
    ):
        _dodaj_obl("mokracna_kiselina_zglobovi")

    if bool(
        param_set
        & {
            "CRP",
            "White Blood Cells (WBC)",
            "Neutrophils %",
            "Lymphocytes %",
            "Monocytes %",
            "Eosinophils %",
            "Basophils %",
            "Neutrophils #",
            "Lymphocytes #",
            "Monocytes #",
            "Eosinophils #",
            "Basophils #",
            "Platelets",
            "MPV",
        }
    ) or any(w in simptomi_low for w in ["cold", "immun", "allerg", "stress", "sleep", "nerv", "palpitat", "headache"]):
        _dodaj_obl("upala_imunitet_stres")

    if not aktivne_oblasti:
        _dodaj_obl("upala_imunitet_stres")

    stavke = [BAZA_SUPLEMENTI_I_LEKOVI[k] for k in aktivne_oblasti]
    return {
        "upozorenje": INFORMATIVNO_UPOZORENJE_SUPLEMENTI_LEKOVI,
        "oblasti": stavke,
    }


def analiziraj_nalaz(
    parametri: Optional[Dict[str, float]] = None,
    pol: str = "Male",
    godine: int = 35,
    simptomi: str = "",
    lekovi: str = "",
    kvalitativni_urin: Optional[Dict[str, str]] = None,
    uneseni_parametri: Optional[Dict[str, float]] = None,
    visina_cm: Optional[float] = None,
    tezina_kg: Optional[float] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    izvor_parametara = uneseni_parametri if uneseni_parametri is not None else (parametri or {})
    if lekovi is None and kwargs.get("lekovi"):
        lekovi = str(kwargs.get("lekovi"))

    svi_rezultati: List[Dict[str, Any]] = []
    odstupanja: List[Dict[str, Any]] = []
    detaljna_tumacenja: List[Dict[str, Any]] = []

    for p_raw, v_raw in izvor_parametara.items():
        kanon = normalizuj_naziv_parametra(p_raw)
        if kanon not in LIS_PARAMETRI_REF:
            continue
        try:
            val = float(v_raw)
        except Exception:
            continue
        if val <= 0.0:
            continue

        status = oceni_lis_vrednost(kanon, val)
        ref_txt = formatiraj_ref_tekst(kanon).replace("Ref: ", "")
        opseg = dohvati_lis_opseg(kanon)
        jedinica = opseg[2] if opseg else ""

        stavka = {
            "parametar": kanon,
            "vrednost": round(val, 3 if kanon in ("Basophils #", "Urine Specific Gravity") else 2),
            "jedinica": jedinica,
            "referentni_opseg": ref_txt,
            "status": status,
        }
        svi_rezultati.append(stavka)

        if status != "Within reference range":
            odstupanja.append(stavka)
            smer = "nisko" if ("Below" in status or "(L)" in status) else "visoko"
            tum_baza = TUMACENJA_PARAMETARA.get(kanon, {})
            detaljna_tumacenja.append({
                "parametar": kanon,
                "vrednost": stavka["vrednost"],
                "jedinica": jedinica,
                "referentni_opseg": ref_txt,
                "status": status,
                "smer": "Low (L)" if smer == "nisko" else "High (H)",
                "sta_je": tum_baza.get("sta_je", f"Laboratory parameter {kanon}."),
                "znacenje_smera": tum_baza.get(smer, f"Value of {kanon} is {status.lower()}."),
                "uzroci": tum_baza.get("uzroci", "Evaluate alongside clinical presentation and medical advice."),
                "resavanje": tum_baza.get("resavanje", "Repeat or consult a physician while monitoring symptoms."),
            })

    ukupno = len(svi_rezultati)
    urednih = ukupno - len(odstupanja)
    skor_opsti = round((urednih / ukupno) * 100, 1) if ukupno > 0 else 100.0

    def _podskor(kljucevi: List[str]) -> float:
        pod = [r for r in svi_rezultati if r["parametar"] in kljucevi]
        if not pod:
            return 100.0
        ok = sum(1 for r in pod if r["status"] == "Within reference range")
        return round((ok / len(pod)) * 100, 1)

    s_kks = _podskor(["White Blood Cells (WBC)", "Red Blood Cells (RBC)", "Hemoglobin", "Hematocrit", "MCV", "MCH", "MCHC", "Platelets", "MPV"])
    s_met = _podskor(["Glucose", "AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin", "Uric Acid", "CRP"])
    s_bub = _podskor(["Urea", "Creatinine", "Sodium", "Potassium", "Chloride", "Urine pH", "Urine Specific Gravity", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes", "Calcium Oxalate Crystals"])

    indeksi_lista: List[Dict[str, Any]] = [
        {"Index": "Overall Compliance Score", "Value": skor_opsti, "Status": "Good" if skor_opsti >= 80 else "Monitor"},
        {"Index": "Complete Blood Count (CBC)", "Value": s_kks, "Status": "Normal" if s_kks >= 80 else "Deviations"},
        {"Index": "Metabolism & Liver", "Value": s_met, "Status": "Normal" if s_met >= 80 else "Deviations"},
        {"Index": "Kidneys, Electrolytes & Urine", "Value": s_bub, "Status": "Normal" if s_bub >= 80 else "Deviations"},
    ]
    if visina_cm and tezina_kg and float(visina_cm) > 0:
        bmi_val = round(float(tezina_kg) / ((float(visina_cm) / 100.0) ** 2), 1)
        bmi_st = "Normal (18.5-24.9)" if 18.5 <= bmi_val < 25.0 else ("Elevated" if bmi_val >= 25.0 else "Underweight")
        indeksi_lista.append({"Index": "BMI (Body Mass Index)", "Value": bmi_val, "Status": bmi_st})
    indeksi = indeksi_lista

    if ukupno == 0:
        tumacenje = "No numeric parameters were entered for analysis. Please enter values in Step 2 or upload a lab report in Step 1."
    elif not odstupanja:
        tumacenje = (
            f"**Summary per LIS Reference Ranges:** All analyzed parameters ({ukupno}) "
            f"are within the reference range for sex ({pol}) and age ({godine} yrs)."
        )
    else:
        lista_odst = ", ".join(f"{o['parametar']} ({o['vrednost']} {o['jedinica']} — {o['status']})" for o in odstupanja)
        tumacenje = (
            f"**Summary per LIS Reference Ranges:** Out of {ukupno} analyzed parameters, "
            f"**{len(odstupanja)}** show out-of-range values: {lista_odst}. "
            f"Results should be interpreted alongside symptoms and in consultation with a physician."
        )

    simp_low = (simptomi or "").lower()
    lek_low = (lekovi or "").lower()

    upozorenja_lekovi: List[str] = []
    if any(k in lek_low for k in ["aspirin", "clopidogrel", "plavix", "warfarin", "eliquis", "xarelto", "pradaxa", "anticoag", "blood thinner"]):
        upozorenja_lekovi.append("Because you take medication affecting blood clotting, use caution with herbal preparations and supplements that may influence bleeding or drug metabolism, and consult your doctor.")
    if any(k in lek_low for k in ["metformin", "glucophage", "insulin", "glimepiride", "gliclazide", "diabetes"]):
        upozorenja_lekovi.append("Alongside blood-sugar-lowering medication, avoid skipping meals and monitor blood glucose closely when modifying your diet or introducing herbal teas.")
    if any(k in lek_low for k in ["enalapril", "lisinopril", "ramipril", "losartan", "valsartan", "furosemide", "lasix", "spironolactone", "diuretic", "blood pressure"]):
        upozorenja_lekovi.append("Alongside blood pressure medications or diuretics, monitor electrolytes (sodium, potassium) and hydration, and use caution with herbal teas that increase fluid excretion.")

    ishrana: List[str] = []
    recepti_bilje: List[str] = []
    alternativa: List[str] = []
    preporuceni_smbk: List[Dict[str, str]] = [SMBK_KATALOG[0], SMBK_KATALOG[1]]
    dodati_recept_kljucevi = set()

    def _dodaj_recept(r_key: str) -> None:
        if r_key in dodati_recept_kljucevi or r_key not in BAZA_RECEPATA_I_BILJA:
            return
        dodati_recept_kljucevi.add(r_key)
        rb = BAZA_RECEPATA_I_BILJA[r_key]
        recepti_bilje.append(
            f"**{rb['naziv']}** — *Ingredients:* {rb['sastojci']}. *Preparation:* {rb['priprema']} *Note:* {rb['napomena']}"
        )

    for o in odstupanja:
        p = o["parametar"]
        st_txt = o["status"]
        smer = "nisko" if ("Below" in st_txt or "(L)" in st_txt) else "visoko"

        p_pravila = PRAVILA_ISHRANE_PO_PARAMETRU.get(p, {})
        for sav in p_pravila.get(smer, []):
            if sav not in ishrana:
                ishrana.append(sav)

        if p in ("Hemoglobin", "Red Blood Cells (RBC)", "Hematocrit", "MCV", "MCH", "MCHC", "Iron"):
            _dodaj_recept("krv_gvozdje")
            alt_msg = "Stinging nettle (Urtica dioica) and rosehip (Rosa canina) are traditionally used as nutritional support for mild fatigue and red blood cell recovery."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p == "Glucose":
            _dodaj_recept("glukoza_metabolizam")
            alt_msg = "Bilberry leaf (Vaccinium myrtillus) and Ceylon cinnamon are used in phytotherapy to support metabolic balance alongside a modified diet."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p in ("AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin"):
            _dodaj_recept("jetra_varenje")
            alt_msg = "Milk thistle seed (Silybum marianum) and dandelion root (Taraxacum officinale) are traditionally used to support liver function and healthy digestion."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
            if SMBK_KATALOG[2] not in preporuceni_smbk:
                preporuceni_smbk.append(SMBK_KATALOG[2])
        elif p in ("Urea", "Creatinine", "Sodium", "Potassium", "Chloride", "Urine pH", "Urine Specific Gravity", "Urine Protein", "Sediment Leukocytes", "Sediment Erythrocytes", "Calcium Oxalate Crystals"):
            _dodaj_recept("urinarni_bubrezi")
            alt_msg = "Birch leaf, pure birch sap, corn silk, and goldenrod are traditionally used to support urinary comfort and healthy hydration."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p == "Uric Acid":
            _dodaj_recept("mokracna_kiselina_zglobovi")
            alt_msg = "Nettle leaf, goldenrod, and tart cherry extract are commonly referenced in traditional support for uric acid clearance."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p in ("CRP", "White Blood Cells (WBC)", "Neutrophils %", "Lymphocytes %", "Monocytes %", "Eosinophils %", "Basophils %", "Neutrophils #", "Lymphocytes #", "Monocytes #", "Eosinophils #", "Basophils #", "Platelets", "MPV"):
            _dodaj_recept("upala_imunitet_stres")

    if any(w in simp_low for w in ["stress", "insomnia", "sleep", "nerv", "anxiet", "headache"]):
        _dodaj_recept("upala_imunitet_stres")
        s_sav = "For stress, tension, and poor sleep, avoid caffeine and heavy meals late in the evening, maintain a regular sleep schedule, and take gentle daily walks."
        if s_sav not in ishrana:
            ishrana.append(s_sav)
    if any(w in simp_low for w in ["fatigue", "weak", "exhaust", "dizz"]):
        _dodaj_recept("krv_gvozdje")
    if any(w in simp_low for w in ["stomach", "digest", "bloat", "liver", "bile"]):
        _dodaj_recept("jetra_varenje")
    if any(w in simp_low for w in ["urin", "kidney", "swell"]):
        _dodaj_recept("urinarni_bubrezi")

    if not ishrana:
        ishrana = [
            "Maintain a varied diet with daily intake of fresh and cooked vegetables, fiber, quality proteins, and adequate plain water.",
            "Limit ultra-processed foods, excess sodium, refined sugar, and alcohol for long-term metabolic and cardiovascular wellness.",
        ]
    if not recepti_bilje:
        _dodaj_recept("upala_imunitet_stres")
        _dodaj_recept("urinarni_bubrezi")
    if not alternativa:
        alternativa = [
            "Moderate use of herbal teas (nettle, rosehip, chamomile, peppermint, birch leaf) can complement healthy daily habits according to individual tolerance.",
        ]

    rezim_ishrane = str(kwargs.get("rezim_ishrane", "Standard (Mediterranean-Home Style)"))
    jelovnik_7_dana = _napravi_jelovnik_i_kupovinu(odstupanja, simp_low, rezim_ishrane=rezim_ishrane)
    korelacije = _izracunaj_korelacione_uvide(svi_rezultati, odstupanja, simp_low)
    suplementi_i_lekovi = _izracunaj_suplemente_i_lekove(odstupanja, simp_low)
    datum_kontrole = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

    return {
        "korelacije": korelacije,
        "suplementi_i_lekovi": suplementi_i_lekovi,
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "detaljna_tumacenja": detaljna_tumacenja,
        "indeksi": indeksi,
        "upozorenja_lekovi": upozorenja_lekovi,
        "ai_tumacenje": tumacenje,
        "ishrana": ishrana,
        "jelovnik": jelovnik_7_dana,
        "jelovnik_7_dana": jelovnik_7_dana,
        "recepti_bilje": recepti_bilje,
        "alternativa": alternativa,
        "preporuceni_smbk": preporuceni_smbk,
        "paket_kura": {
            "naziv": "Complete Natural Wellness Bundle",
            "sastav": "Birch Sap (5L) + Phallus Impudicus Mushroom Tincture + Milk Thistle Tincture",
            "opis": "Synergistic bundle of natural products from Garden of Nature / SMBK paired with personalized nutrition.",
            "promo_kod": "ZDRAVLJE2026",
            "link": "https://www.smbk.rs/shop/",
        },
        "proizvodi": [],
        "sqlite_dodaci": [],
        "datum_kontrole": datum_kontrole,
    }


def uporedi_dva_nalaza(
    p_stari: Dict[str, float],
    p_novi: Dict[str, float],
    pol: str = "Male",
) -> List[Dict[str, Any]]:
    zajednicki = [k for k in p_novi.keys() if k in p_stari]
    redovi: List[Dict[str, Any]] = []
    for k in zajednicki:
        v1 = float(p_stari[k])
        v2 = float(p_novi[k])
        razlika = round(v2 - v1, 2)
        promena_pct = f"{round(((v2 - v1) / v1) * 100, 1)}%" if v1 != 0 else "-"
        lis_info = dohvati_lis_opseg(k)
        redovi.append({
            "Parameter": k,
            "Previous Result": v1,
            "New Result": v2,
            "Change": razlika,
            "Change (%)": promena_pct,
            "Reference Range": formatiraj_ref_tekst(k).replace("Ref: ", ""),
            "Unit": lis_info[2] if lis_info else "",
            "New Status": oceni_lis_vrednost(k, v2),
        })
    return redovi


def generisi_pdf_izvestaj(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: Dict[str, Any],
    simptomi: str = "",
    lekovi: str = "",
    visina_cm: Optional[float] = None,
    tezina_kg: Optional[float] = None,
    kvalitativni_urin: Optional[Dict[str, str]] = None,
) -> bytes:
    """
    Generates a clean, multi-page structured PDF report in English using fpdf2.
    """
    def _pronadji_font() -> Optional[str]:
        kandidati = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/DejaVuSans.ttf",
        ]
        for p in kandidati:
            if os.path.exists(p):
                return p
        return None

    def _ocisti(txt: Any) -> str:
        s = str(txt or "")
        s = s.replace("**", "").replace("__", "").replace("`", "").replace("\r", " ")
        return " ".join(s.split())

    def _ascii_safe(txt: str) -> str:
        zamene = {
            "č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj",
            "Č": "C", "Ć": "C", "Ž": "Z", "Š": "S", "Đ": "Dj",
            "–": "-", "—": "-", "→": "->", "•": "*", "✅": "[OK]", "🔴": "[!]", "⚠️": "[!]",
            "🛒": "", "🍵": "", "🌿": "", "🌟": "", "📦": "", "📚": "", "🎁": "", "📋": "", "💡": "",
        }
        for k, v in zamene.items():
            txt = txt.replace(k, v)
        return txt.encode("latin-1", "replace").decode("latin-1")

    def _prelomi(linija: str, max_len: int = 58) -> str:
        if not linija:
            return " "
        reci = linija.split(" ")
        out = []
        for r in reci:
            if len(r) > max_len:
                out.extend([r[i:i + max_len] for i in range(0, len(r), max_len)])
            else:
                out.append(r)
        res = " ".join(out).strip()
        return res if res else " "

    ttf_path = _pronadji_font()

    try:
        from fpdf import FPDF  # type: ignore

        class ReportPDF(FPDF):
            def __init__(self, use_ttf: bool):
                super().__init__()
                self.use_ttf = use_ttf
                self.font_fam = "UnicodePDF" if use_ttf else "Helvetica"
                self.set_auto_page_break(auto=True, margin=15)

            def header(self):
                if self.page_no() > 1:
                    self.set_font(self.font_fam, size=8)
                    self.set_text_color(110, 120, 130)
                    naslov_h = "COMPLETE HEALTH ANALYSIS REPORT"
                    if not self.use_ttf:
                        naslov_h = _ascii_safe(naslov_h)
                    self.cell(0, 6, naslov_h, align="R")
                    self.ln(8)
                    self.set_text_color(25, 25, 25)

            def footer(self):
                self.set_y(-11)
                self.set_font(self.font_fam, size=8)
                self.set_text_color(110, 120, 130)
                f_txt = f"Page {self.page_no()}/{{nb}} | Informational & educational report (not a substitute for medical advice)"
                if not self.use_ttf:
                    f_txt = _ascii_safe(f_txt)
                self.cell(0, 6, f_txt, align="C")
                self.set_text_color(25, 25, 25)

            def sekcija_naslov(self, naslov: str):
                self.ln(3)
                self.set_fill_color(232, 245, 233)
                self.set_draw_color(46, 125, 50)
                self.set_text_color(27, 94, 32)
                self.set_font(self.font_fam, size=10.5)
                t = naslov if self.use_ttf else _ascii_safe(naslov)
                self.set_x(self.l_margin)
                self.cell(0, 7.5, f"  {t}", border="L", fill=True, new_x="LMARGIN", new_y="NEXT")
                self.ln(1.5)
                self.set_text_color(25, 25, 25)

            def tekst_red(self, tekst: str, size: int = 9, indent: float = 0.0, bold_prefix: str = ""):
                self.set_font(self.font_fam, size=size)
                self.set_text_color(30, 30, 30)
                puno = f"{bold_prefix}{tekst}" if bold_prefix else tekst
                puno = _prelomi(_ocisti(puno), 62)
                if not self.use_ttf:
                    puno = _ascii_safe(puno)
                self.set_x(self.l_margin + indent)
                w = self.w - self.r_margin - (self.l_margin + indent)
                self.multi_cell(w, 4.8, puno)

        pdf = ReportPDF(use_ttf=bool(ttf_path))
        pdf.alias_nb_pages()
        if ttf_path:
            try:
                pdf.add_font("UnicodePDF", "", ttf_path)
                pdf.font_fam = "UnicodePDF"
            except Exception:
                pdf.use_ttf = False
                pdf.font_fam = "Helvetica"

        pdf.add_page()

        pdf.set_fill_color(27, 94, 32)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(pdf.font_fam, size=14)
        gl_naslov = "COMPLETE HEALTH ANALYSIS REPORT"
        gl_pod = "Laboratory Assessment (LIS), Nutrition Guidance, 7-Day Meal Plan, Herbs & User Instructions"
        if not pdf.use_ttf:
            gl_naslov = _ascii_safe(gl_naslov)
            gl_pod = _ascii_safe(gl_pod)
        pdf.cell(0, 10, f"  {gl_naslov}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(pdf.font_fam, size=9)
        pdf.cell(0, 6, f"  {gl_pod}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        pdf.set_text_color(25, 25, 25)

        # 1. User Profile & Basic Information
        pdf.sekcija_naslov("1. User Profile & Basic Information")
        ime_c = _ocisti(ime_pacijenta) or "Not specified"
        datum_k = _ocisti(rezultat_analize.get("datum_kontrole", "-"))
        datum_izv = datetime.now().strftime("%Y-%m-%d")
        antrop = []
        if visina_cm:
            antrop.append(f"Height: {visina_cm} cm")
        if tezina_kg:
            antrop.append(f"Weight: {tezina_kg} kg")
        antrop_txt = f" | {' | '.join(antrop)}" if antrop else ""
        pdf.tekst_red(f"Full Name: {ime_c} | Sex: {_ocisti(pol)} | Age: {godine} yrs{antrop_txt}")
        pdf.tekst_red(f"Report Date: {datum_izv} | Suggested Follow-Up Date: {datum_k}")
        if _ocisti(simptomi):
            pdf.tekst_red(f"Reported Symptoms / Notes: {_ocisti(simptomi)}")
        if _ocisti(lekovi):
            pdf.tekst_red(f"Current Medications: {_ocisti(lekovi)}")

        upoz = rezultat_analize.get("upozorenja_lekovi") or []
        if upoz:
            pdf.ln(1)
            for u in upoz:
                pdf.tekst_red(_ocisti(u), size=8.8, indent=3.0, bold_prefix="Medication Interaction Note: ")

        # 1b. Quick Traffic-Light Overview & Correlated Patterns
        svi_r_pdf = rezultat_analize.get("svi_rezultati") or []
        odst_r_pdf = rezultat_analize.get("odstupanja") or []
        ured_r_pdf = len(svi_r_pdf) - len(odst_r_pdf)
        pdf.sekcija_naslov("1b. Quick Traffic-Light Overview & Key Patterns")
        pdf.tekst_red(
            f"[GREEN / NORMAL]: {ured_r_pdf} parameters  |  [RED / OUT OF RANGE]: {len(odst_r_pdf)} parameters  |  [TOTAL]: {len(svi_r_pdf)}",
            size=9.0,
            indent=1.5,
            bold_prefix="Lab Status: ",
        )
        kor_pdf = rezultat_analize.get("korelacije") or []
        if kor_pdf:
            for k_item in kor_pdf:
                pdf.tekst_red(
                    f"{_ocisti(k_item.get('obrazac'))} ({_ocisti(k_item.get('parametri'))}) — {_ocisti(k_item.get('objasnjenje'))}",
                    size=8.6,
                    indent=2.5,
                    bold_prefix="• Connected Pattern: ",
                )

        # 2. Analysis Summary & Conclusion
        pdf.sekcija_naslov("2. Analysis Summary & Conclusion")
        ai_txt = str(rezultat_analize.get("ai_tumacenje", "") or "")
        if ai_txt.strip():
            for l_raw in ai_txt.splitlines():
                c = _ocisti(l_raw)
                if c:
                    pdf.tekst_red(c)
        else:
            pdf.tekst_red("Analysis completed based on the submitted laboratory data.")

        indeksi = rezultat_analize.get("indeksi") or []
        if isinstance(indeksi, list) and indeksi:
            pdf.ln(1.5)
            pdf.tekst_red("Health & Clinical Indices:", size=9.2, bold_prefix="• ")
            for ind in indeksi:
                if isinstance(ind, dict):
                    pdf.tekst_red(
                        f"{_ocisti(ind.get('Index'))}: {_ocisti(ind.get('Value'))} ({_ocisti(ind.get('Status'))})",
                        size=8.8,
                        indent=4.0,
                        bold_prefix="- ",
                    )

        # 3. Laboratory Parameters Overview
        svi_rez = rezultat_analize.get("svi_rezultati") or []
        if svi_rez:
            pdf.sekcija_naslov("3. Laboratory Parameters Overview (LIS)")
            for r in svi_rez:
                pdf.tekst_red(
                    f"{_ocisti(r.get('parametar'))}: {r.get('vrednost')} {_ocisti(r.get('jedinica'))} "
                    f"| Ref: {_ocisti(r.get('referentni_opseg'))} | Status: {_ocisti(r.get('status'))}",
                    size=8.6,
                    indent=2.0,
                    bold_prefix="• ",
                )

        if isinstance(kvalitativni_urin, dict) and kvalitativni_urin:
            pdf.ln(1)
            pdf.tekst_red("Qualitative Urinalysis Parameters:", size=9.0, indent=2.0, bold_prefix="• ")
            for k_u, v_u in kvalitativni_urin.items():
                pdf.tekst_red(f"{_ocisti(k_u)}: {_ocisti(v_u)}", size=8.6, indent=5.0, bold_prefix="- ")

        # 4. Detailed Interpretation of Out-of-Range Parameters
        det_tum = rezultat_analize.get("detaljna_tumacenja") or []
        if det_tum:
            pdf.sekcija_naslov("4. Detailed Interpretation of Out-of-Range Parameters")
            for dt in det_tum:
                pdf.tekst_red(
                    f"{_ocisti(dt.get('parametar'))} — Result: {dt.get('vrednost')} {_ocisti(dt.get('jedinica'))} "
                    f"(Ref: {_ocisti(dt.get('referentni_opseg'))}) | {_ocisti(dt.get('smer'))}",
                    size=9.0,
                    indent=1.5,
                    bold_prefix="▪ ",
                )
                if dt.get("znacenje_smera"):
                    pdf.tekst_red(_ocisti(dt.get("znacenje_smera")), size=8.6, indent=4.5, bold_prefix="Meaning: ")
                if dt.get("uzroci"):
                    pdf.tekst_red(_ocisti(dt.get("uzroci")), size=8.6, indent=4.5, bold_prefix="Possible Causes: ")
                if dt.get("resavanje"):
                    pdf.tekst_red(_ocisti(dt.get("resavanje")), size=8.6, indent=4.5, bold_prefix="Action & Monitoring: ")
                pdf.ln(1)

        # 5. Nutrition & Wellness Guidance
        ishrana = rezultat_analize.get("ishrana") or []
        if ishrana:
            pdf.sekcija_naslov("5. Nutrition & Wellness Guidance")
            for sav in ishrana:
                pdf.tekst_red(_ocisti(sav), size=8.8, indent=2.0, bold_prefix="• ")

        # 6. 7-Day Meal Plan & Shopping List
        jelovnik = rezultat_analize.get("jelovnik_7_dana") or rezultat_analize.get("jelovnik")
        if isinstance(jelovnik, dict):
            pdf.sekcija_naslov("6. 7-Day Meal Plan & Grocery Shopping List")
            if jelovnik.get("naslov"):
                pdf.tekst_red(_ocisti(jelovnik.get("naslov")), size=9.0, indent=1.5, bold_prefix="Plan: ")
            for dan_row in (jelovnik.get("dani") or []):
                if isinstance(dan_row, (list, tuple)) and len(dan_row) >= 4:
                    pdf.tekst_red(
                        f"Breakfast: {_ocisti(dan_row[1])} | Lunch: {_ocisti(dan_row[2])} | Dinner: {_ocisti(dan_row[3])}",
                        size=8.6,
                        indent=2.5,
                        bold_prefix=f"{_ocisti(dan_row[0])}: ",
                    )
            kupovina = jelovnik.get("lista_kupovina") or []
            if kupovina:
                pdf.ln(1.5)
                pdf.tekst_red("Weekly Grocery Shopping List:", size=9.0, indent=1.5, bold_prefix="• ")
                for k_stavka in kupovina:
                    pdf.tekst_red(_ocisti(k_stavka), size=8.6, indent=4.5, bold_prefix="- ")

        # 7. Medicinal Herbs, Recipes & Natural Support
        recepti = rezultat_analize.get("recepti_bilje") or []
        alternativa = rezultat_analize.get("alternativa") or []
        preporuceni_smbk = rezultat_analize.get("preporuceni_smbk") or []
        paket_kura = rezultat_analize.get("paket_kura")

        if recepti or alternativa or preporuceni_smbk or paket_kura:
            pdf.sekcija_naslov("7. Medicinal Herbs, Recipes & Natural Support")
            for rec in recepti:
                pdf.tekst_red(_ocisti(rec), size=8.7, indent=2.0, bold_prefix="Recipe: ")
            for alt in alternativa:
                pdf.tekst_red(_ocisti(alt), size=8.7, indent=2.0, bold_prefix="Herb Note: ")
            for prod in preporuceni_smbk:
                if isinstance(prod, dict):
                    pdf.tekst_red(
                        f"{_ocisti(prod.get('naziv'))} ({_ocisti(prod.get('cena'))}) — {_ocisti(prod.get('indikacija'))}. "
                        f"Usage: {_ocisti(prod.get('upotreba'))}",
                        size=8.6,
                        indent=2.0,
                        bold_prefix="Product: ",
                    )
            if isinstance(paket_kura, dict):
                pdf.tekst_red(
                    f"{_ocisti(paket_kura.get('naziv'))} | Contents: {_ocisti(paket_kura.get('sastav'))} "
                    f"| Promo Code: {_ocisti(paket_kura.get('promo_kod'))}",
                    size=8.6,
                    indent=2.0,
                    bold_prefix="Combined Bundle: ",
                )

        # 7b. Dietary Supplements & Medication Classes (Informational Only)
        sup_lek = rezultat_analize.get("suplementi_i_lekovi")
        if isinstance(sup_lek, dict) and sup_lek.get("oblasti"):
            pdf.sekcija_naslov("7b. Dietary Supplements & Medication Classes (Informational)")
            pdf.tekst_red(_ocisti(sup_lek.get("upozorenje")), size=8.5, indent=1.5, bold_prefix="IMPORTANT: ")
            pdf.ln(1)
            for obl in sup_lek.get("oblasti", []):
                pdf.tekst_red(_ocisti(obl.get("oblast")), size=8.9, indent=1.5, bold_prefix="▪ Focus Area: ")
                for s_item in (obl.get("suplementi") or []):
                    pdf.tekst_red(_ocisti(s_item), size=8.5, indent=4.5, bold_prefix="- Supplement (informational): ")
                for l_item in (obl.get("grupe_lekova") or []):
                    pdf.tekst_red(_ocisti(l_item), size=8.5, indent=4.5, bold_prefix="- Medication Class (informational): ")
                if obl.get("napomena"):
                    pdf.tekst_red(_ocisti(obl.get("napomena")), size=8.4, indent=4.5, bold_prefix="Note: ")
                pdf.ln(0.8)

        # 8. User Instructions & Safety Notes
        pdf.sekcija_naslov("8. User Instructions & Important Safety Notes")
        uputstva_korisniku = [
            "This report is strictly informational and educational, designed to help you understand your lab results and healthy lifestyle habits; it does not replace a physician's examination, diagnosis, or prescription.",
            "Always share your laboratory report and this summary with your primary care doctor, especially if you have pronounced symptoms, chronic conditions, or multiple out-of-range parameters.",
            "Never modify or discontinue prescribed medications on your own; consult your doctor or pharmacist regarding potential interactions before starting herbal teas, tinctures, or dietary supplements.",
            f"Follow the recommended nutrition and hydration habits over the coming weeks and schedule a follow-up lab check around {datum_k}, or sooner if symptoms worsen.",
        ]
        for idx_u, u_txt in enumerate(uputstva_korisniku, start=1):
            pdf.tekst_red(u_txt, size=8.7, indent=2.0, bold_prefix=f"{idx_u}. ")

        raw = pdf.output()
        pdf_bytes = bytes(raw) if isinstance(raw, (bytes, bytearray)) else str(raw).encode("latin-1", "replace")
        if pdf_bytes.startswith(b"%PDF-"):
            return pdf_bytes
    except Exception:
        pass

    fallback_lines = [
        "COMPLETE HEALTH ANALYSIS REPORT",
        f"Full Name: {_ascii_safe(_ocisti(ime_pacijenta) or 'Not specified')}",
        f"Sex: {_ascii_safe(_ocisti(pol))} | Age: {godine}",
        f"Follow-Up Date: {_ascii_safe(_ocisti(rezultat_analize.get('datum_kontrole', '-')))}",
        _ascii_safe(_ocisti(rezultat_analize.get("ai_tumacenje", ""))),
        "Notice: This report is informational and does not replace medical advice.",
    ]
    safe_l = [_prelomi(x, 52).replace("(", "[").replace(")", "]") for x in fallback_lines if x]
    ops = ["BT", "/F1 9 Tf", "40 780 Td", "13 TL"]
    for i_l, s_l in enumerate(safe_l):
        ops.append(f"({s_l}) Tj" if i_l == 0 else f"T* ({s_l}) Tj")
    ops.append("ET")
    st_bytes = "\n".join(ops).encode("latin-1", "replace")
    o1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    o2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    o3 = b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
    o4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    o5 = f"5 0 obj\n<< /Length {len(st_bytes)} >>\nstream\n".encode("latin-1") + st_bytes + b"\nendstream\nendobj\n"
    hdr = b"%PDF-1.4\n"
    offs = []
    cur = len(hdr)
    for o in [o1, o2, o3, o4, o5]:
        offs.append(cur)
        cur += len(o)
    xref_p = cur
    xref = [b"xref\n0 6\n0000000000 65535 f \n"] + [f"{off:010d} 00000 n \n".encode("latin-1") for off in offs]
    trl = f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_p}\n%%EOF\n".encode("latin-1")
    return hdr + b"".join([o1, o2, o3, o4, o5]) + b"".join(xref) + trl
