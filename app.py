import os
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
import streamlit as st
import pandas as pd

from analiza_engine import (
    analiziraj_nalaz,
    ekstraktuj_tekst_iz_fajla,
    parsiraj_parametre_iz_teksta,
    uporedi_dva_nalaza,
    generisi_pdf_izvestaj,
    grupisi_sve_parametre,
    dohvati_opseg,
    SIMPTOMI_VODIC,
    SMBK_KATALOG,
)
from lis_referentne_baze import LIS_PARAMETRI_REF, LIS_KVALITATIVNI_URIN, normalizuj_naziv_parametra
from payment_gate import (
    init_payment_state,
    process_payment_redirect_callbacks,
    render_payment_gate_ui,
)
from tumacenja_parametara import dohvati_detaljno_tumacenje
from vezbe_lokomotorni import PROGRAMI_VEZBI, predlozi_program_po_simptomima, dohvati_program_vezbi

st.set_page_config(
    page_title="Complete Health Analysis | Garden of Nature",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for clean cards, high contrast, and mobile-first responsive layout
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1180px;
    }
    .hero-box {
        background: linear-gradient(135deg, #1b4332 0%, #2d6a4f 100%);
        color: #ffffff;
        padding: 1.6rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 16px rgba(27, 67, 50, 0.18);
    }
    .hero-box h1 {
        color: #ffffff !important;
        margin: 0 0 0.4rem 0;
        font-size: 1.85rem;
        font-weight: 700;
    }
    .hero-box p {
        color: #e8f5e9 !important;
        margin: 0;
        font-size: 1.02rem;
    }
    .step-badge {
        display: inline-block;
        background-color: #2d6a4f;
        color: #ffffff;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        margin-bottom: 0.4rem;
    }
    .info-card {
        background-color: #f8fbf9;
        border: 1px solid #d8e8de;
        border-left: 5px solid #2d6a4f;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.9rem;
    }
    .warn-card {
        background-color: #fff8f6;
        border: 1px solid #f5c6cb;
        border-left: 5px solid #c92a2a;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.9rem;
    }
    .product-card {
        background-color: #ffffff;
        border: 1px solid #cfe3d6;
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.7rem !important;
            padding-right: 0.7rem !important;
            padding-top: 0.9rem !important;
        }
        .hero-box {
            padding: 1.1rem 1.1rem;
        }
        .hero-box h1 {
            font-size: 1.35rem !important;
        }
        .hero-box p {
            font-size: 0.9rem !important;
        }
        div[data-testid="stTabs"] button[role="tab"] {
            padding: 0.45rem 0.65rem !important;
            font-size: 0.86rem !important;
        }
        div.stButton > button, div.stDownloadButton > button {
            min-height: 46px !important;
            font-size: 0.95rem !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state
if "uneseni_parametri" not in st.session_state:
    st.session_state["uneseni_parametri"] = {}
if "kvalitativni_urin" not in st.session_state:
    st.session_state["kvalitativni_urin"] = dict(LIS_KVALITATIVNI_URIN)
if "ocr_tekst" not in st.session_state:
    st.session_state["ocr_tekst"] = ""
if "zadnji_rezultat" not in st.session_state:
    st.session_state["zadnji_rezultat"] = None
if "zadnji_pdf" not in st.session_state:
    st.session_state["zadnji_pdf"] = None
if "istorija_nalaza" not in st.session_state:
    st.session_state["istorija_nalaza"] = []
if "upitnik_simptomi_lista" not in st.session_state:
    st.session_state["upitnik_simptomi_lista"] = []
if "upitnik_dodatni_opis" not in st.session_state:
    st.session_state["upitnik_dodatni_opis"] = ""
if "upitnik_predlozene_analize" not in st.session_state:
    st.session_state["upitnik_predlozene_analize"] = []
if "upitnik_preporuceni_proizvodi" not in st.session_state:
    st.session_state["upitnik_preporuceni_proizvodi"] = []
if "upitnik_saveti_tekst" not in st.session_state:
    st.session_state["upitnik_saveti_tekst"] = ""
if "upitnik_preporuke_zdravlje" not in st.session_state:
    st.session_state["upitnik_preporuke_zdravlje"] = ""
if "pacijent_ime" not in st.session_state:
    st.session_state["pacijent_ime"] = ""
if "pacijent_pol" not in st.session_state:
    st.session_state["pacijent_pol"] = "Male"
if "pacijent_godine" not in st.session_state:
    st.session_state["pacijent_godine"] = 35
if "pacijent_visina" not in st.session_state:
    st.session_state["pacijent_visina"] = 175
if "pacijent_tezina" not in st.session_state:
    st.session_state["pacijent_tezina"] = 78
if "pacijent_lekovi" not in st.session_state:
    st.session_state["pacijent_lekovi"] = ""
if "rezim_ishrane" not in st.session_state:
    st.session_state["rezim_ishrane"] = "Standard (Mediterranean-Home Style)"
if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0
if "ocitani_fajlovi_info" not in st.session_state:
    st.session_state["ocitani_fajlovi_info"] = []
if "param_version" not in st.session_state:
    st.session_state["param_version"] = 0

init_payment_state()
process_payment_redirect_callbacks()


def _resetuj_sve_podatke() -> None:
    """Clears all entered lab parameters, uploaded reports, and previous results so a new user can start fresh."""
    st.session_state["uneseni_parametri"] = {}
    st.session_state["kvalitativni_urin"] = dict(LIS_KVALITATIVNI_URIN)
    st.session_state["ocr_tekst"] = ""
    st.session_state["zadnji_rezultat"] = None
    st.session_state["zadnji_pdf"] = None
    st.session_state["upitnik_simptomi_lista"] = []
    st.session_state["upitnik_dodatni_opis"] = ""
    st.session_state["upitnik_predlozene_analize"] = []
    st.session_state["upitnik_preporuceni_proizvodi"] = []
    st.session_state["upitnik_saveti_tekst"] = ""
    st.session_state["upitnik_preporuke_zdravlje"] = ""
    st.session_state["pacijent_ime"] = ""
    st.session_state["pacijent_lekovi"] = ""
    st.session_state["ocitani_fajlovi_info"] = []
    st.session_state["payment_unlocked"] = False
    st.session_state["payment_method_used"] = ""
    st.session_state["payment_status_msg"] = ""
    st.session_state["stripe_checkout_link"] = ""
    st.session_state["paypal_checkout_link"] = ""
    st.session_state["param_version"] = st.session_state.get("param_version", 0) + 1
    st.session_state["uploader_key"] = st.session_state.get("uploader_key", 0) + 1
    for k in list(st.session_state.keys()):
        if k.startswith("inp_") or k.startswith("kval_urin_"):
            del st.session_state[k]


def _spoji_simptome_tekst() -> str:
    delovi = list(st.session_state.get("upitnik_simptomi_lista", []))
    dodatno = st.session_state.get("upitnik_dodatni_opis", "").strip()
    if dodatno:
        delovi.append(dodatno)
    return "; ".join(delovi)


def _formatiraj_lis_opseg(param: str, pol: str) -> str:
    opseg = dohvati_opseg(param, pol)
    if not opseg:
        return "Ref: -"
    min_v, max_v, jed = opseg
    jed_str = f" {jed}".strip()
    if min_v is not None and max_v is not None:
        return f"Ref: {min_v} – {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is None and max_v is not None:
        return f"Ref: < {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is not None and max_v is None:
        return f"Ref: > {min_v}{(' ' + jed_str) if jed_str else ''}"
    return "Ref: -"


def _izracunaj_preporuke_upitnika(odabrani_simptomi: List[str], dodatni_opis: str) -> None:
    predlozene_analize: List[str] = []
    saveti: List[str] = []
    preporuke_zdravlje: List[str] = []
    proizvod_ids: List[str] = []

    for s in odabrani_simptomi:
        podaci = SIMPTOMI_VODIC.get(s)
        if podaci:
            saveti.append(f"**{s}:** {podaci['savet']}")
            if podaci.get("preporuke_zdravlje"):
                preporuke_zdravlje.append(f"**{s}:** {podaci['preporuke_zdravlje']}")
            for a in podaci.get("analize", []):
                if a not in predlozene_analize:
                    predlozene_analize.append(a)
            pid = podaci.get("proizvod_id")
            if pid and pid not in proizvod_ids:
                proizvod_ids.append(pid)

    opis_low = dodatni_opis.lower()
    if any(w in opis_low for w in ["sugar", "glucose", "thirst", "sweet", "diabetes"]):
        for a in ["Glucose", "Urine pH", "Urine Specific Gravity"]:
            if a not in predlozene_analize:
                predlozene_analize.append(a)
        preporuke_zdravlje.append("**Blood Sugar Regulation:** Cut out sugary drinks and white pastries, pair carbohydrates with fiber and protein, and take a 10–15 minute walk after meals.")
    if any(w in opis_low for w in ["liver", "bile", "fatty", "stomach", "bloat", "digest"]):
        for a in ["AST", "ALT", "LDH", "Total Bilirubin", "Total Protein", "Albumin"]:
            if a not in predlozene_analize:
                predlozene_analize.append(a)
        if "tinktura_sikavica" not in proizvod_ids:
            proizvod_ids.append("tinktura_sikavica")
        preporuke_zdravlje.append("**Liver & Digestive Relief:** Choose boiled and baked meals without frying, avoid alcohol and heavy sauces, and eat smaller portions throughout the day.")
    if any(w in opis_low for w in ["kidney", "urin", "sand", "crystal", "swell", "gout"]):
        for a in ["Urea", "Creatinine", "Uric Acid", "Sodium", "Potassium", "Urine pH", "Urine Specific Gravity", "Sediment Erythrocytes", "Sediment Leukocytes", "Calcium Oxalate Crystals"]:
            if a not in predlozene_analize:
                predlozene_analize.append(a)
        if "brezin_sok" not in proizvod_ids:
            proizvod_ids.append("brezin_sok")
        preporuke_zdravlje.append("**Kidneys & Urinary Comfort:** Drink water steadily all day, reduce excess salt and purine-rich foods, and never delay urination.")
    if any(w in opis_low for w in ["fatigue", "weak", "iron", "anem", "pale", "dizz"]):
        for a in ["Red Blood Cells (RBC)", "Hemoglobin", "Hematocrit", "MCV", "MCH", "MCHC", "Iron"]:
            if a not in predlozene_analize:
                predlozene_analize.append(a)
        if "tinktura_veselka" not in proizvod_ids:
            proizvod_ids.append("tinktura_veselka")
        preporuke_zdravlje.append("**Blood Count & Energy Recovery:** Combine iron-rich foods with vitamin C sources while spacing coffee and black tea 1–2 hours away from meals.")
    if any(w in opis_low for w in ["stress", "sleep", "insomnia", "nerv", "headache"]):
        for a in ["White Blood Cells (WBC)", "Glucose", "Sodium", "Potassium", "CRP"]:
            if a not in predlozene_analize:
                predlozene_analize.append(a)
        preporuke_zdravlje.append("**Sleep & Nervous System:** Maintain consistent sleep hours, turn off bright screens 1 hour before bed, and spend time walking outdoors daily.")

    if not proizvod_ids:
        proizvod_ids = ["brezin_sok", "tinktura_veselka"]

    preporuceni_proizvodi = [p for p in SMBK_KATALOG if p["id"] in proizvod_ids]

    st.session_state["upitnik_predlozene_analize"] = predlozene_analize
    st.session_state["upitnik_preporuceni_proizvodi"] = preporuceni_proizvodi
    st.session_state["upitnik_saveti_tekst"] = "\n\n".join(saveti)
    st.session_state["upitnik_preporuke_zdravlje"] = "\n\n".join(preporuke_zdravlje)


# ---------------------------------------------------------------------------
# HERO HEADER + NEW USER RESET BUTTON
# ---------------------------------------------------------------------------
col_hero, col_reset = st.columns([4.2, 1.0])
with col_hero:
    st.markdown(
        """
        <div class="hero-box">
            <h1>🌿 Complete Health Analysis &amp; Natural Support</h1>
            <p>
                Structured interpretation of laboratory results (LIS), symptom assessment,
                personalized nutrition guidance, herbal support, and safe musculoskeletal exercises.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_reset:
    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
    if st.button("🔄 New User / Clear All", use_container_width=True, help="Clears all previous results and files so you can enter a new lab report"):
        _resetuj_sve_podatke()
        st.rerun()

# ---------------------------------------------------------------------------
# MAIN NAVIGATION TABS
# ---------------------------------------------------------------------------
tab_nalaz, tab_rezultati, tab_upitnik, tab_vezbe, tab_trend = st.tabs([
    "1️⃣ Lab Report Input & Analysis",
    "2️⃣ Detailed Results, Nutrition & PDF",
    "3️⃣ Symptoms & Lab Recommendations",
    "4️⃣ Musculoskeletal Exercises (Spine & Joints)",
    "5️⃣ Trend & History Comparison",
])

# ===========================================================================
# TAB 1: LAB REPORT INPUT & ANALYSIS
# ===========================================================================
with tab_nalaz:
    st.markdown('<span class="step-badge">STEP 1 OF 3</span>', unsafe_allow_html=True)
    st.subheader("Upload Lab Report Photo or PDF (Optional)")
    st.caption(
        "Upload one or more pages/photos of a laboratory report (JPG, PNG, or PDF). "
        "Multiple pages are merged automatically into one report. When starting a new report, click 'New User / Clear All' above."
    )

    uploaded_files = st.file_uploader(
        "Select lab report file(s) (JPG, PNG, PDF) — you can attach multiple pages",
        type=["png", "jpg", "jpeg", "pdf"],
        accept_multiple_files=True,
        key=f"lab_file_uploader_{st.session_state.get('uploader_key', 0)}",
    )

    if uploaded_files:
        col_ocr_btn, col_clr_btn = st.columns([2, 1])
        with col_ocr_btn:
            pokreni_ocr = st.button("🔍 Extract Data from All Attached Files", type="secondary", use_container_width=True)
        with col_clr_btn:
            if st.button("🗑️ Clear Extracted Values", use_container_width=True):
                st.session_state["uneseni_parametri"] = {}
                st.session_state["ocr_tekst"] = ""
                st.session_state["ocitani_fajlovi_info"] = []
                st.session_state["param_version"] = st.session_state.get("param_version", 0) + 1
                for k in list(st.session_state.keys()):
                    if k.startswith("inp_"):
                        del st.session_state[k]
                st.rerun()

        if pokreni_ocr:
            with st.spinner("Reading all pages of the laboratory report..."):
                spojeni_parametri: Dict[str, float] = {}
                svi_tekstovi: List[str] = []
                info_lista: List[str] = []

                for uf in uploaded_files:
                    f_bytes = uf.read()
                    tekst_fajla = ekstraktuj_tekst_iz_fajla(f_bytes, uf.name)
                    svi_tekstovi.append(f"--- {uf.name} ---\n{tekst_fajla}")
                    parsirani_f = parsiraj_parametre_iz_teksta(tekst_fajla)
                    spojeni_parametri.update(parsirani_f)
                    info_lista.append(f"{uf.name}: {len(parsirani_f)} parameters")

                st.session_state["ocr_tekst"] = "\n\n".join(svi_tekstovi)
                st.session_state["ocitani_fajlovi_info"] = info_lista
                st.session_state["uneseni_parametri"] = dict(spojeni_parametri)
                st.session_state["param_version"] = st.session_state.get("param_version", 0) + 1

                for k in list(st.session_state.keys()):
                    if k.startswith("inp_"):
                        del st.session_state[k]

                if spojeni_parametri:
                    st.success(
                        f"Successfully extracted **{len(spojeni_parametri)} parameters** from {len(uploaded_files)} file(s): "
                        + ", ".join(info_lista)
                    )
                else:
                    st.warning(
                        "Automatic text reading did not recognize standard parameters (for example, if the image is blurry or angled). "
                        "You can enter values manually in Step 2 below."
                    )

    if st.session_state.get("ocitani_fajlovi_info"):
        st.info("📄 Loaded files: " + " | ".join(st.session_state["ocitani_fajlovi_info"]))

    if st.session_state.get("ocr_tekst"):
        with st.expander("View Raw Extracted Text (for verification)"):
            st.text_area("Extracted Text", value=st.session_state["ocr_tekst"], height=150)

    st.divider()

    st.markdown('<span class="step-badge">STEP 2 OF 3</span>', unsafe_allow_html=True)
    st.subheader("Enter or Verify Laboratory Parameters (LIS Reference Ranges)")
    st.caption(
        "Parameters are organized into 4 groups matching standard LIS lab reports: "
        "**Hematology**, **Biochemistry**, **Urinalysis (Chemical)**, and **Urine Sediment**. "
        "Leave unmeasured parameters at `0.00` — they are ignored during analysis."
    )

    pol_trenutni = st.session_state.get("pacijent_pol", "Male")
    grupe_parametara = grupisi_sve_parametre()
    p_ver = st.session_state.get("param_version", 0)

    for naziv_grupe, lista_parametara in grupe_parametara.items():
        broj_unetih_u_grupi = sum(
            1 for p in lista_parametara if float(st.session_state["uneseni_parametri"].get(p, 0.0)) > 0.0
        )
        oznaka_grupe = f"📂 {naziv_grupe}" + (f"  —  ✅ {broj_unetih_u_grupi} entered" if broj_unetih_u_grupi > 0 else "")
        with st.expander(oznaka_grupe, expanded=(broj_unetih_u_grupi > 0 or naziv_grupe == "Hematology")):
            cols = st.columns(3)
            for idx, param in enumerate(lista_parametara):
                with cols[idx % 3]:
                    trenutna_val = float(st.session_state["uneseni_parametri"].get(param, 0.0))
                    opseg_info = dohvati_opseg(param, pol_trenutni)
                    jedinica = opseg_info[2] if opseg_info else ""
                    ref_opis = _formatiraj_lis_opseg(param, pol_trenutni)
                    labela = f"{param} ({jedinica})" if jedinica else param

                    korak = 0.001 if param in ("Basophils #", "Urine Specific Gravity") else 0.1
                    fmt = "%.3f" if param in ("Basophils #", "Urine Specific Gravity") else "%.2f"

                    nova_val = st.number_input(
                        label=labela,
                        min_value=0.0,
                        value=trenutna_val,
                        step=korak,
                        format=fmt,
                        help=ref_opis,
                        key=f"inp_v{p_ver}_{naziv_grupe}_{param}",
                    )
                    st.caption(ref_opis)
                    if nova_val > 0.0:
                        st.session_state["uneseni_parametri"][param] = round(float(nova_val), 3 if korak == 0.001 else 2)
                    elif param in st.session_state["uneseni_parametri"]:
                        del st.session_state["uneseni_parametri"][param]

            if naziv_grupe == "Urinalysis (Chemical)":
                st.markdown("**Qualitative Urinalysis Findings (from report):**")
                q_cols = st.columns(3)
                opcije_kval = [
                    "Negative",
                    "Negative (-)",
                    "Negative / +- (sample dependent)",
                    "Trace (+-)",
                    "Positive (+)",
                    "Positive (++)",
                ]
                for q_idx, (q_param, q_default) in enumerate(LIS_KVALITATIVNI_URIN.items()):
                    with q_cols[q_idx % 3]:
                        trenutni_q = st.session_state["kvalitativni_urin"].get(q_param, q_default)
                        if trenutni_q not in opcije_kval:
                            opcije_kval.insert(0, trenutni_q)
                        izbor_q = st.selectbox(
                            q_param,
                            options=opcije_kval,
                            index=opcije_kval.index(trenutni_q),
                            key=f"kval_urin_v{p_ver}_{q_param}",
                        )
                        st.session_state["kvalitativni_urin"][q_param] = izbor_q

    aktivni_parametri = {k: v for k, v in st.session_state["uneseni_parametri"].items() if v > 0}
    if aktivni_parametri:
        st.info(f"✅ Currently entered **{len(aktivni_parametri)}** active laboratory parameter(s) ready for analysis.")
    else:
        st.info("ℹ️ No numeric laboratory parameters have been entered yet.")

    st.divider()

    st.markdown('<span class="step-badge">STEP 3 OF 3</span>', unsafe_allow_html=True)
    st.subheader("Basic Information & Generate Complete Analysis")

    c1, c2, c3, c4, c5 = st.columns([2.0, 1.0, 1.0, 1.0, 1.0])
    with c1:
        st.session_state["pacijent_ime"] = st.text_input(
            "Full Name (for PDF report)",
            value=st.session_state["pacijent_ime"],
            placeholder="e.g., John Doe",
        )
    with c2:
        st.session_state["pacijent_pol"] = st.selectbox(
            "Sex",
            options=["Male", "Female"],
            index=0 if st.session_state["pacijent_pol"] == "Male" else 1,
        )
    with c3:
        st.session_state["pacijent_godine"] = st.number_input(
            "Age",
            min_value=1,
            max_value=120,
            value=int(st.session_state["pacijent_godine"]),
            step=1,
        )
    with c4:
        st.session_state["pacijent_visina"] = st.number_input(
            "Height (cm)",
            min_value=50,
            max_value=240,
            value=int(st.session_state["pacijent_visina"]),
            step=1,
        )
    with c5:
        st.session_state["pacijent_tezina"] = st.number_input(
            "Weight (kg)",
            min_value=10,
            max_value=300,
            value=int(st.session_state["pacijent_tezina"]),
            step=1,
        )

    c_lek1, c_lek2 = st.columns([2.2, 1.3])
    with c_lek1:
        st.session_state["pacijent_lekovi"] = st.text_input(
            "Current Medications / Therapies (optional — used for safety interaction checks)",
            value=st.session_state["pacijent_lekovi"],
            placeholder="e.g., Aspirin, Metformin, Enalapril, or leave blank",
        )
    with c_lek2:
        opcije_rezim = [
            "Standard (Mediterranean-Home Style)",
            "Plant-Forward / Fasting Focus",
            "Simple & Budget-Friendly Meals",
        ]
        trenutni_rezim = st.session_state.get("rezim_ishrane", opcije_rezim[0])
        idx_rezim = opcije_rezim.index(trenutni_rezim) if trenutni_rezim in opcije_rezim else 0
        st.session_state["rezim_ishrane"] = st.selectbox(
            "Meal Plan Preference (7 days)",
            options=opcije_rezim,
            index=idx_rezim,
            help="Tailors the 7-day meal plan and weekly shopping list to your preferences.",
        )

    st.divider()
    st.markdown('<span class="step-badge">PAYMENT & ACCESS</span>', unsafe_allow_html=True)
    st.subheader("Unlock Full Laboratory Interpretation & Complete Report")
    has_active_labs = bool({k: v for k, v in st.session_state["uneseni_parametri"].items() if v > 0})
    is_unlocked = render_payment_gate_ui(has_lab_data=has_active_labs, key_prefix="tab1")

    if st.button(
        "🚀 Analyze Lab Report & Generate Complete Report" if is_unlocked else "🔒 Complete Payment Above to Unlock Analysis",
        type="primary",
        use_container_width=True,
        disabled=not is_unlocked,
    ):
        if not st.session_state.get("payment_unlocked"):
            st.error("Access denied: Please complete payment or enter a valid Access Code before running interpretations.")
            st.stop()
        parametri_za_analizu = {k: v for k, v in st.session_state["uneseni_parametri"].items() if v > 0}
        if not parametri_za_analizu:
            st.error("Please enter at least one numeric parameter in Step 2 or upload a lab report in Step 1 before starting the analysis.")
        else:
            with st.spinner("Analyzing parameters, computing health indices, and preparing recommendations..."):
                simptomi_tekst = _spoji_simptome_tekst()
                rez = analiziraj_nalaz(
                    parametri=parametri_za_analizu,
                    pol=st.session_state["pacijent_pol"],
                    godine=int(st.session_state["pacijent_godine"]),
                    simptomi=simptomi_tekst,
                    lekovi=st.session_state["pacijent_lekovi"],
                    kvalitativni_urin=st.session_state["kvalitativni_urin"],
                    visina_cm=float(st.session_state["pacijent_visina"]),
                    tezina_kg=float(st.session_state["pacijent_tezina"]),
                    rezim_ishrane=st.session_state.get("rezim_ishrane", "Standard (Mediterranean-Home Style)"),
                )
                st.session_state["zadnji_rezultat"] = rez

                pdf_bytes = generisi_pdf_izvestaj(
                    ime_pacijenta=st.session_state["pacijent_ime"],
                    pol=st.session_state["pacijent_pol"],
                    godine=int(st.session_state["pacijent_godine"]),
                    rezultat_analize=rez,
                    simptomi=simptomi_tekst,
                    lekovi=st.session_state["pacijent_lekovi"],
                    visina_cm=float(st.session_state["pacijent_visina"]),
                    tezina_kg=float(st.session_state["pacijent_tezina"]),
                    kvalitativni_urin=st.session_state["kvalitativni_urin"],
                )
                st.session_state["zadnji_pdf"] = pdf_bytes

                st.session_state["istorija_nalaza"].append({
                    "datum": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "ime": st.session_state["pacijent_ime"] or "Report",
                    "parametri": dict(parametri_za_analizu),
                })

            st.success("✅ Complete analysis generated! Open **Tab 2️⃣ (Detailed Results, Nutrition & PDF)** or download the PDF report immediately below.")
            st.download_button(
                label="📄 Download Complete PDF Report Immediately",
                data=pdf_bytes,
                file_name=f"Health_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )


# ===========================================================================
# TAB 2: DETAILED RESULTS, NUTRITION & PDF
# ===========================================================================
with tab_rezultati:
    if not st.session_state.get("payment_unlocked"):
        st.warning("🔒 Detailed interpretations, out-of-range parameter analysis, 7-day meal plans, herbal protocols, and PDF downloads are locked until payment is completed in **Tab 1️⃣**.")
        render_payment_gate_ui(has_lab_data=bool(st.session_state.get("uneseni_parametri")), key_prefix="tab2")
        st.stop()
    rezultat = st.session_state.get("zadnji_rezultat")
    if not rezultat:
        st.info("ℹ️ No analysis has been run yet. Enter your lab parameters in **Tab 1️⃣** and click **Analyze Lab Report**.")
    else:
        st.subheader("📋 Complete Health Analysis & Lab Report Interpretation")

        upozorenja_lekovi = rezultat.get("upozorenja_lekovi", [])
        if upozorenja_lekovi:
            for u in upozorenja_lekovi:
                st.markdown(f'<div class="warn-card">⚠️ <strong>Medication Interaction Note:</strong> {u}</div>', unsafe_allow_html=True)

        svi_r = rezultat.get("svi_rezultati", [])
        odst_r = rezultat.get("odstupanja", [])
        ured_r = len(svi_r) - len(odst_r)
        korelacije = rezultat.get("korelacije", [])

        st.markdown("#### 🚦 Quick Traffic-Light Overview")
        sem1, sem2, sem3 = st.columns(3)
        with sem1:
            st.markdown(
                f'<div class="info-card" style="border-left-color:#2e7d32; text-align:center;">'
                f'<div style="font-size:0.85rem; color:#2e7d32; font-weight:700;">🟢 WITHIN RANGE</div>'
                f'<div style="font-size:1.65rem; font-weight:800; color:#1b4332;">{ured_r}</div>'
                f'<div style="font-size:0.8rem; color:#555;">parameters normal</div></div>',
                unsafe_allow_html=True,
            )
        with sem2:
            boja_odst = "#c92a2a" if len(odst_r) > 0 else "#2e7d32"
            ikon_odst = "🔴 OUT OF RANGE" if len(odst_r) > 0 else "🟢 NO DEVIATIONS"
            st.markdown(
                f'<div class="info-card" style="border-left-color:{boja_odst}; text-align:center;">'
                f'<div style="font-size:0.85rem; color:{boja_odst}; font-weight:700;">{ikon_odst}</div>'
                f'<div style="font-size:1.65rem; font-weight:800; color:{boja_odst};">{len(odst_r)}</div>'
                f'<div style="font-size:0.8rem; color:#555;">requires attention</div></div>',
                unsafe_allow_html=True,
            )
        with sem3:
            st.markdown(
                f'<div class="info-card" style="border-left-color:#1565c0; text-align:center;">'
                f'<div style="font-size:0.85rem; color:#1565c0; font-weight:700;">📊 TOTAL ANALYZED</div>'
                f'<div style="font-size:1.65rem; font-weight:800; color:#0d47a1;">{len(svi_r)}</div>'
                f'<div style="font-size:0.8rem; color:#555;">LIS parameters</div></div>',
                unsafe_allow_html=True,
            )

        if korelacije:
            st.markdown("#### 🔗 Connected Patterns & Combined Interpretation")
            for kor in korelacije:
                st.markdown(
                    f'<div class="info-card" style="border-left-color:#e67700; background-color:#fffdf7;">'
                    f'<strong>🧩 {kor["obrazac"]}</strong> <span style="color:#666;">({kor["parametri"]})</span><br>'
                    f'{kor["objasnjenje"]}</div>',
                    unsafe_allow_html=True,
                )

        if st.session_state.get("zadnji_pdf"):
            st.download_button(
                label="📄 Download Complete PDF Report (Summary, Out-of-Range Interpretations, Nutrition, 7-Day Meal Plan & Herbs)",
                data=st.session_state["zadnji_pdf"],
                file_name=f"Health_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )

        st.markdown(f'<div class="info-card">{rezultat.get("ai_tumacenje", "")}</div>', unsafe_allow_html=True)

        indeksi_raw = rezultat.get("indeksi", [])
        if isinstance(indeksi_raw, list) and indeksi_raw:
            st.markdown("#### 📊 Health & Clinical Indices")
            cols_ind = st.columns(min(len(indeksi_raw), 4))
            for idx_i, ind_item in enumerate(indeksi_raw):
                with cols_ind[idx_i % len(cols_ind)]:
                    st.metric(
                        label=str(ind_item.get("Index", "Index")),
                        value=str(ind_item.get("Value", "-")),
                        delta=str(ind_item.get("Status", "")),
                    )
        elif isinstance(indeksi_raw, dict) and indeksi_raw:
            st.markdown("#### 📊 Health & Clinical Indices")
            cols_ind = st.columns(min(len(indeksi_raw), 4))
            for idx_i, (k_ind, v_ind) in enumerate(indeksi_raw.items()):
                with cols_ind[idx_i % len(cols_ind)]:
                    st.metric(label=str(k_ind), value=str(v_ind))

        st.markdown("#### 🧪 Laboratory Parameters Overview (LIS)")
        svi_rez = rezultat.get("svi_rezultati", [])
        if svi_rez:
            df_rez = pd.DataFrame(svi_rez)
            df_rez = df_rez.rename(
                columns={
                    "parametar": "Parameter",
                    "vrednost": "Value",
                    "jedinica": "Unit",
                    "referentni_opseg": "LIS Reference Range",
                    "status": "Status",
                }
            )
            st.dataframe(df_rez, use_container_width=True, hide_index=True)

        odstupanja = rezultat.get("odstupanja", [])
        if odstupanja:
            st.markdown("#### 🔍 Detailed Interpretation of Out-of-Range Parameters (Meaning, Causes & Next Steps)")
            st.caption("For every parameter outside the LIS reference range, view what the deviation means, possible causes, and practical next steps.")
            for od in odstupanja:
                p_naziv = od.get("parametar", "")
                p_val = od.get("vrednost", "")
                p_jed = od.get("jedinica", "")
                p_ref = od.get("referentni_opseg", "")
                p_stat = od.get("status", "")
                tum = dohvati_detaljno_tumacenje(p_naziv)
                je_nisko = "Below" in str(p_stat) or "(L)" in str(p_stat)
                ikona = "⬇️" if je_nisko else "⬆️"
                with st.expander(f"{ikona} {p_naziv}: {p_val} {p_jed}  |  {p_stat}  (Ref: {p_ref})", expanded=True):
                    st.markdown(f"**What is {p_naziv}?** {tum['sta_je']}")
                    if je_nisko:
                        st.warning(f"**What a Low Value Means:** {tum['nisko']}")
                    else:
                        st.error(f"**What a High Value Means:** {tum['visoko']}")
                    st.markdown(f"**Possible Causes:** {tum['uzroci']}")
                    st.success(f"**How to Address & Monitor:** {tum['resavanje']}")
        else:
            st.success("All entered laboratory parameters are within the LIS reference range.")

        st.divider()

        col_ish, col_alt = st.columns(2)
        with col_ish:
            st.markdown("#### 🥗 Personalized Nutrition & Lifestyle Guidance")
            for sav in rezultat.get("ishrana", []):
                st.markdown(f"- {sav}")

        with col_alt:
            st.markdown("#### 🌿 Natural & Herbal Support")
            for alt in rezultat.get("alternativa", []):
                st.markdown(f"- {alt}")

        st.divider()

        st.markdown("#### 📅 7-Day Meal Plan & Weekly Grocery Shopping List")
        jelovnik_data = rezultat.get("jelovnik_7_dana") or rezultat.get("jelovnik")
        if isinstance(jelovnik_data, dict):
            st.caption(jelovnik_data.get("naslov", "7-Day Meal Plan"))
            dani_lista = jelovnik_data.get("dani", [])
            if dani_lista:
                df_jel = pd.DataFrame(dani_lista, columns=["Day", "Breakfast", "Lunch", "Dinner"])
                st.dataframe(df_jel, use_container_width=True, hide_index=True)

            kupovina_lista = jelovnik_data.get("lista_kupovina", [])
            if kupovina_lista:
                with st.expander("🛒 Weekly Grocery Shopping List (by food group)", expanded=True):
                    for k_stavka in kupovina_lista:
                        st.markdown(f"- {k_stavka}")
        elif isinstance(jelovnik_data, list):
            for j in jelovnik_data:
                st.markdown(f"- {j}")

        recepti = rezultat.get("recepti_bilje", [])
        if recepti:
            st.markdown("#### 🍵 Herbal Tea & Natural Preparation Recipes")
            for r in recepti:
                st.markdown(f'<div class="info-card">{r}</div>', unsafe_allow_html=True)

        st.divider()

        sup_lek_ui = rezultat.get("suplementi_i_lekovi")
        if isinstance(sup_lek_ui, dict) and sup_lek_ui.get("oblasti"):
            st.markdown("#### 💊 Dietary Supplements & Medication Classes (Informational Overview)")
            st.markdown(
                f'<div class="warn-card">⚠️ {sup_lek_ui.get("upozorenje", "")}</div>',
                unsafe_allow_html=True,
            )
            for obl in sup_lek_ui.get("oblasti", []):
                with st.expander(f"📌 {obl.get('oblast', 'Focus Area')}", expanded=True):
                    col_sup, col_lek = st.columns(2)
                    with col_sup:
                        st.markdown("**Dietary Supplements (informational):**")
                        for s_it in obl.get("suplementi", []):
                            st.markdown(f"- {s_it}")
                    with col_lek:
                        st.markdown("**Medication Classes (doctor's domain):**")
                        for l_it in obl.get("grupe_lekova", []):
                            st.markdown(f"- {l_it}")
                    if obl.get("napomena"):
                        st.caption(f"ℹ️ {obl.get('napomena')}")

        st.divider()

        st.markdown("#### 🌟 Recommended Natural Products (Garden of Nature / SMBK)")
        preporuceni_smbk = rezultat.get("preporuceni_smbk", SMBK_KATALOG)
        cols_p = st.columns(len(preporuceni_smbk))
        for idx_p, prod in enumerate(preporuceni_smbk):
            with cols_p[idx_p]:
                st.markdown(
                    f"""
                    <div class="product-card">
                        <div style="font-size:0.8rem; color:#2d6a4f; font-weight:700;">{prod.get('oznaka', '')}</div>
                        <h4 style="margin:0.2rem 0 0.4rem 0;">{prod.get('naziv', '')}</h4>
                        <p style="font-size:0.9rem; margin-bottom:0.4rem;">{prod.get('indikacija', '')}</p>
                        <p style="font-size:0.85rem; color:#555; margin-bottom:0.5rem;"><strong>Usage:</strong> {prod.get('upotreba', '')}</p>
                        <div style="font-weight:700; color:#1b4332; margin-bottom:0.6rem;">Price: {prod.get('cena', '')}</div>
                        <a href="{prod.get('link', 'https://www.smbk.rs/shop/')}" target="_blank" style="text-decoration:none;">
                            <span style="display:inline-block; background:#2d6a4f; color:#fff; padding:0.4rem 0.9rem; border-radius:8px; font-weight:600; font-size:0.88rem;">
                                View &amp; Order →
                            </span>
                        </a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        paket = rezultat.get("paket_kura")
        if paket:
            st.markdown(
                f"""
                <div class="info-card">
                    <strong>📦 {paket.get('naziv', '')}:</strong> {paket.get('sastav', '')}<br>
                    <span>{paket.get('opis', '')}</span><br>
                    <strong>Promo Code:</strong> <code>{paket.get('promo_kod', 'ZDRAVLJE2026')}</code> &nbsp;|&nbsp;
                    <a href="{paket.get('link', 'https://www.smbk.rs/shop/')}" target="_blank">Order Bundle on smbk.rs →</a>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()

        st.markdown("#### 📋 User Instructions & Important Safety Notes")
        datum_kontrole_ui = rezultat.get("datum_kontrole", "in 30 days")
        st.markdown(
            f"""
            <div class="info-card">
                <ol style="margin:0; padding-left:1.2rem;">
                    <li style="margin-bottom:0.45rem;"><strong>Informational Purpose:</strong> This report is strictly informational and educational, designed to help you understand your lab results and healthy habits; it does not replace a physician's examination, diagnosis, or prescription.</li>
                    <li style="margin-bottom:0.45rem;"><strong>Share with Your Physician:</strong> Present your laboratory report and this summary to your primary care doctor, especially if you have pronounced symptoms, chronic conditions, or multiple out-of-range values.</li>
                    <li style="margin-bottom:0.45rem;"><strong>Medications &amp; Herbs:</strong> Never alter or discontinue prescribed medications on your own; consult a doctor or pharmacist before introducing herbal teas, tinctures, or dietary supplements.</li>
                    <li><strong>Follow-Up Timeline:</strong> Apply the recommended nutrition and hydration habits over the coming weeks and schedule a follow-up lab check around <strong>{datum_kontrole_ui}</strong>, or sooner if symptoms worsen.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ===========================================================================
# TAB 3: SYMPTOMS & LAB RECOMMENDATIONS
# ===========================================================================
with tab_upitnik:
    st.subheader("🩺 Symptom Assessment & Recommended Laboratory Panels")
    st.caption(
        "Select any symptoms or discomforts you are currently experiencing and optionally add your own notes. "
        "The system will recommend which blood and urine tests to run, practical daily wellness steps, "
        "and suitable natural support — automatically linking your symptoms to your lab report analysis in Tab 1️⃣."
    )

    odabrani_simptomi = st.multiselect(
        "Select one or more symptoms / discomforts:",
        options=list(SIMPTOMI_VODIC.keys()),
        default=st.session_state["upitnik_simptomi_lista"],
        placeholder="Choose from the list...",
    )
    st.session_state["upitnik_simptomi_lista"] = odabrani_simptomi

    dodatni_opis = st.text_area(
        "Additional description of symptoms, duration, or specific complaints (optional):",
        value=st.session_state["upitnik_dodatni_opis"],
        placeholder="e.g., Afternoon fatigue for the past 2 weeks, occasional mild bloating after heavy meals...",
        height=95,
    )
    st.session_state["upitnik_dodatni_opis"] = dodatni_opis

    if st.button("🔎 Evaluate Symptoms & Suggest Lab Panels", type="primary", use_container_width=True):
        if not odabrani_simptomi and not dodatni_opis.strip():
            st.warning("Please select at least one symptom or enter a brief description above.")
        else:
            _izracunaj_preporuke_upitnika(odabrani_simptomi, dodatni_opis)

    if st.session_state["upitnik_predlozene_analize"] or st.session_state["upitnik_saveti_tekst"]:
        st.divider()
        st.markdown("#### 🧪 Recommended Laboratory Tests Based on Your Symptoms")
        analize_lista = st.session_state["upitnik_predlozene_analize"]
        if analize_lista:
            st.success("Recommended panels/parameters to check: **" + ", ".join(analize_lista) + "**")
            if st.button("📥 Pre-load Recommended Parameters into Tab 1️⃣"):
                for a in analize_lista:
                    kanon = normalizuj_naziv_parametra(a)
                    if kanon in LIS_PARAMETRI_REF and kanon not in st.session_state["uneseni_parametri"]:
                        st.session_state["uneseni_parametri"][kanon] = 0.0
                st.info("Recommended parameters are highlighted in Tab 1️⃣ — enter their numeric values from your lab report.")

        if st.session_state["upitnik_saveti_tekst"]:
            st.markdown("#### 💡 Medical & Laboratory Orientation")
            st.markdown(f'<div class="info-card">{st.session_state["upitnik_saveti_tekst"]}</div>', unsafe_allow_html=True)

        if st.session_state.get("upitnik_preporuke_zdravlje"):
            st.markdown("#### 🌱 Practical Health & Daily Habit Recommendations")
            st.markdown(
                f'<div class="info-card" style="border-left-color:#1b4332;">{st.session_state["upitnik_preporuke_zdravlje"]}</div>',
                unsafe_allow_html=True,
            )

        preporuceni = st.session_state.get("upitnik_preporuceni_proizvodi", [])
        if preporuceni:
            st.markdown("#### 🌿 Suggested Natural Support (Garden of Nature / SMBK)")
            cols_u = st.columns(len(preporuceni))
            for idx_u, prod in enumerate(preporuceni):
                with cols_u[idx_u]:
                    st.markdown(
                        f"""
                        <div class="product-card">
                            <div style="font-size:0.8rem; color:#2d6a4f; font-weight:700;">{prod.get('oznaka', '')}</div>
                            <h4 style="margin:0.2rem 0 0.4rem 0;">{prod.get('naziv', '')}</h4>
                            <p style="font-size:0.9rem; margin-bottom:0.4rem;">{prod.get('indikacija', '')}</p>
                            <div style="font-weight:700; color:#1b4332; margin-bottom:0.6rem;">Price: {prod.get('cena', '')}</div>
                            <a href="{prod.get('link', 'https://www.smbk.rs/shop/')}" target="_blank" style="text-decoration:none;">
                                <span style="display:inline-block; background:#2d6a4f; color:#fff; padding:0.4rem 0.9rem; border-radius:8px; font-weight:600; font-size:0.88rem;">
                                    View Product →
                                </span>
                            </a>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )


# ===========================================================================
# TAB 4: MUSCULOSKELETAL EXERCISES (SPINE & JOINTS)
# ===========================================================================
with tab_vezbe:
    st.subheader("🦴 Safe Musculoskeletal Exercises (Spine, Discs, Sciatica & Joints)")
    st.caption(
        "Targeted gentle mobility and stabilization routines with clear form instructions, dosing, "
        "movements to avoid, and safety red-flag guidelines."
    )

    simptomi_korisnika = _spoji_simptome_tekst()
    predlozeni_naziv = predlozi_program_po_simptomima(simptomi_korisnika)
    svi_programi_nazivi = list(PROGRAMI_VEZBI.keys())
    default_idx = svi_programi_nazivi.index(predlozeni_naziv) if predlozeni_naziv in svi_programi_nazivi else 0

    odabrani_program_naziv = st.selectbox(
        "Select a targeted exercise program:",
        options=svi_programi_nazivi,
        index=default_idx,
    )

    program = dohvati_program_vezbi(odabrani_program_naziv)
    if program:
        st.markdown(f'<div class="info-card"><strong>Program Goal:</strong> {program["opis"]}</div>', unsafe_allow_html=True)
        st.info(f"ℹ️ **General Rule:** {program['opsta_napomena']}")

        col_izb, col_red = st.columns(2)
        with col_izb:
            st.markdown("#### 🚫 Movements & Habits to Avoid")
            for stavka in program.get("izbegavati", []):
                st.markdown(f"- {stavka}")
        with col_red:
            st.markdown("#### 🚨 Red Flags — When to See a Physician Immediately")
            st.markdown(f'<div class="warn-card">{program.get("crvene_zastavice", "")}</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown("#### 🧘 Step-by-Step Guided Exercises")

        for idx_v, vezba in enumerate(program.get("vezbe", []), start=1):
            with st.container():
                c_txt, c_img = st.columns([2.2, 1.0])
                with c_txt:
                    st.markdown(f"**{idx_v}. {vezba['naziv']}** *(Phase: {vezba['faza']})*")
                    st.markdown(f"**Dosing:** `{vezba['doziranje']}`")
                    st.markdown(f"**Execution Instructions:** {vezba['uputstvo']}")
                with c_img:
                    putanja_slike = vezba.get("ilustracija", "")
                    if putanja_slike and os.path.exists(putanja_slike):
                        st.image(putanja_slike, caption=vezba["naziv"], use_container_width=True)
                    else:
                        st.caption("📐 Perform slowly on a firm, comfortable exercise mat.")
                st.divider()


# ===========================================================================
# TAB 5: TREND & HISTORY COMPARISON
# ===========================================================================
with tab_trend:
    st.subheader("📈 Compare Two Lab Reports (Trend & Progress Tracking)")
    st.caption(
        "Compare two saved analyses from the current session or enter previous vs. new values manually "
        "to evaluate direction of change and percentage improvement."
    )

    istorija = st.session_state.get("istorija_nalaza", [])
    pol_trend = st.session_state.get("pacijent_pol", "Male")

    if len(istorija) >= 2:
        st.markdown("#### 🗂️ Compare Two Saved Reports from This Session")
        opcije_ist = [f"{i + 1}. {item['datum']} ({item['ime']})" for i, item in enumerate(istorija)]
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            idx_stari = st.selectbox("Previous report:", options=range(len(opcije_ist)), format_func=lambda x: opcije_ist[x], index=0)
        with col_s2:
            idx_novi = st.selectbox("Newer report:", options=range(len(opcije_ist)), format_func=lambda x: opcije_ist[x], index=len(opcije_ist) - 1)

        if st.button("📊 Compare Selected Reports", type="primary"):
            p_stari = istorija[idx_stari]["parametri"]
            p_novi = istorija[idx_novi]["parametri"]
            tabela_poredjenja = uporedi_dva_nalaza(p_stari, p_novi, pol=pol_trend)
            if tabela_poredjenja:
                st.dataframe(pd.DataFrame(tabela_poredjenja), use_container_width=True, hide_index=True)
            else:
                st.warning("The selected reports do not share common parameters for comparison.")
        st.divider()

    st.markdown("#### ✍️ Manual Comparison of Two Lab Results")
    svi_nazivi_param = list(LIS_PARAMETRI_REF.keys())
    izabrani_param_trend = st.selectbox(
        "Select parameter to compare:",
        options=svi_nazivi_param,
        index=svi_nazivi_param.index("Glucose") if "Glucose" in svi_nazivi_param else 0,
    )
    ref_opis_trend = _formatiraj_lis_opseg(izabrani_param_trend, pol_trend)
    st.caption(f"LIS Reference Range: **{ref_opis_trend}**")

    c_t1, c_t2 = st.columns(2)
    with c_t1:
        stara_vrednost = st.number_input("Previous result:", min_value=0.0, value=0.0, step=0.1, format="%.2f", key="trend_stari_val")
    with c_t2:
        nova_vrednost = st.number_input("New result:", min_value=0.0, value=0.0, step=0.1, format="%.2f", key="trend_novi_val")

    if st.button("Calculate Trend Change", use_container_width=True):
        if stara_vrednost > 0 and nova_vrednost > 0:
            rez_trend = uporedi_dva_nalaza(
                {izabrani_param_trend: stara_vrednost},
                {izabrani_param_trend: nova_vrednost},
                pol=pol_trend,
            )
            if rez_trend:
                st.dataframe(pd.DataFrame(rez_trend), use_container_width=True, hide_index=True)
        else:
            st.warning("Please enter both values greater than 0.")
