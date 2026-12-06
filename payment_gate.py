import hashlib
import hmac
import os
import time
from typing import Dict, Any, Optional, Tuple
import streamlit as st


def get_payment_config() -> Dict[str, Any]:
    """Loads payment & access code settings from st.secrets or environment variables with safe defaults."""
    secrets: Dict[str, Any] = {}
    try:
        secrets = {k: v for k, v in st.secrets.items()}
    except Exception:
        try:
            secrets = dict(st.secrets)
        except Exception:
            secrets = {}

    pay_sec_raw = secrets.get("payment")
    pay_sec: Dict[str, Any] = {}
    if pay_sec_raw is not None:
        try:
            pay_sec = {k: v for k, v in pay_sec_raw.items()}
        except Exception:
            if isinstance(pay_sec_raw, dict):
                pay_sec = dict(pay_sec_raw)

    def _get(key: str, default: str = "") -> str:
        if key in pay_sec and pay_sec[key] is not None and str(pay_sec[key]).strip() != "":
            return str(pay_sec[key]).strip()
        if key in secrets and secrets[key] is not None and not isinstance(secrets[key], dict) and str(secrets[key]).strip() != "":
            return str(secrets[key]).strip()
        env_val = os.environ.get(key)
        if env_val is not None and str(env_val).strip() != "":
            return str(env_val).strip()
        return default

    raw_codes = pay_sec.get("ACCESS_CODES") or secrets.get("ACCESS_CODES") or os.environ.get("ACCESS_CODES", "")
    if isinstance(raw_codes, (list, tuple, set)):
        valid_codes = {str(c).strip().upper() for c in raw_codes if str(c).strip()}
    else:
        valid_codes = {c.strip().upper() for c in str(raw_codes).split(",") if c.strip()}

    master_secret = _get("ACCESS_SIGNING_SECRET", "SMBK-HEALTH-PRO-2026-SECRET")

    return {
        "PRICE_AMOUNT": _get("PRICE_AMOUNT", "8.00"),
        "PRICE_CURRENCY": _get("PRICE_CURRENCY", "EUR").upper(),
        "PRODUCT_NAME": _get("PRODUCT_NAME", "Complete Laboratory Report Interpretation & Wellness Plan"),
        # IBAN / SWIFT
        "BANK_BENEFICIARY": _get("BANK_BENEFICIARY", "Dragan Ljubisavljevic"),
        "BANK_NAME": _get("BANK_NAME", "Reiffeisen bank"),
        "BANK_ADDRESS": _get("BANK_ADDRESS", "Jagodina, Serbia"),
        "BANK_IBAN": _get("BANK_IBAN", "RS352650500000055316122"),
        "BANK_SWIFT": _get("BANK_SWIFT", "RUBSRSBG"),
        "SUPPORT_EMAIL": _get("SUPPORT_EMAIL", "draganipriroda@gmail.com"),
        # Access codes & HMAC token generator
        "VALID_CODES": valid_codes,
        "ACCESS_SIGNING_SECRET": master_secret,
    }


def generate_signed_access_code(reference_id: str, secret: Optional[str] = None) -> str:
    """
    Generates a deterministic, verifiable 12-character access code tied to an order/reference ID.
    Format: PRO-XXXX-XXXX
    """
    cfg = get_payment_config()
    sec = (secret or cfg["ACCESS_SIGNING_SECRET"]).encode("utf-8")
    clean_ref = re_sub_ref(reference_id)
    digest = hmac.new(sec, clean_ref.encode("utf-8"), hashlib.sha256).hexdigest().upper()
    return f"PRO-{digest[:4]}-{digest[4:8]}"


def re_sub_ref(ref: str) -> str:
    return "".join(ch for ch in (ref or "").strip().upper() if ch.isalnum() or ch in ("-", "_"))


def verify_access_code(code_input: str, reference_id: str = "") -> Tuple[bool, str]:
    """
    Validates an entered access code against:
      1. Configured static/batch ACCESS_CODES in secrets
      2. Deterministic HMAC code generated for the user's current Payment Reference ID
      3. Self-verifying signed format 'PRO-<REF>-<SIG>' if issued externally by admin
    """
    code = (code_input or "").strip().upper()
    if not code:
        return False, "Please enter an access code."

    cfg = get_payment_config()

    # 1. Static / configured codes in secrets.toml
    if code in cfg["VALID_CODES"]:
        return True, "Access unlocked via verified access code."

    # 2. Match against current session reference ID
    if reference_id:
        expected = generate_signed_access_code(reference_id, cfg["ACCESS_SIGNING_SECRET"])
        if hmac.compare_digest(code, expected):
            return True, "Access unlocked! Payment reference code verified."

    # 3. Signed format: PRO-<REF>-<8HEX>
    parts = code.split("-")
    if len(parts) == 3 and parts[0] == "PRO" and len(parts[2]) == 8:
        ref_part = parts[1]
        expected_sig = hmac.new(
            cfg["ACCESS_SIGNING_SECRET"].encode("utf-8"),
            ref_part.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest().upper()[:8]
        if hmac.compare_digest(parts[2], expected_sig):
            return True, "Access unlocked! Signed voucher verified."

    return False, "Invalid access code. Please check your code or complete bank transfer first."


# ---------------------------------------------------------------------------
# STREAMLIT UI RENDERER FOR PAYMENT GATE (ACCESS CODE + IBAN/SWIFT ONLY)
# ---------------------------------------------------------------------------
def init_payment_state() -> None:
    if "payment_unlocked" not in st.session_state:
        st.session_state["payment_unlocked"] = False
    if "payment_method_used" not in st.session_state:
        st.session_state["payment_method_used"] = ""
    if "payment_reference_id" not in st.session_state:
        seed = f"{time.time()}-{os.getpid()}"
        short_hash = hashlib.sha256(seed.encode("utf-8")).hexdigest().upper()[:8]
        st.session_state["payment_reference_id"] = f"LAB-{short_hash}"
    if "payment_status_msg" not in st.session_state:
        st.session_state["payment_status_msg"] = ""


def process_payment_redirect_callbacks() -> None:
    """Kept for backward compatibility with app.py imports."""
    init_payment_state()


def render_payment_gate_ui(has_lab_data: bool, key_prefix: str = "main") -> bool:
    """
    Renders a clean access control panel with only:
      1. Enter Access Code (instant unlock)
      2. IBAN / SWIFT Bank Transfer instructions
    Returns True if unlocked, False otherwise.
    """
    init_payment_state()
    cfg = get_payment_config()
    ref_id = st.session_state["payment_reference_id"]

    if st.session_state.get("payment_unlocked"):
        method = st.session_state.get("payment_method_used") or "Verified Access"
        st.success(
            f"🔓 **Full Analysis Unlocked** ({method}) — Order Reference: `{ref_id}`. "
            "You may now run complete interpretations, nutrition plans, and PDF generation."
        )
        return True

    st.markdown(
        f"""
        <div class="warn-card" style="border-left-color:#e67700; background-color:#fffdf5;">
            <h4 style="margin:0 0 0.35rem 0; color:#8f4700;">🔒 Full Lab Interpretation &amp; Recommendations Locked</h4>
            <p style="margin:0; font-size:0.95rem; color:#333;">
                You can upload your laboratory report and inspect extracted parameters free of charge.
                To unlock <strong>automated clinical interpretations, out-of-range explanations, 7-day meal plans,
                herbal protocols, supplement/medication notes, and the downloadable PDF report</strong>
                (<strong>{cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']}</strong>),
                enter your <strong>Access Code</strong> below or complete an <strong>IBAN / SWIFT Bank Transfer</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("payment_status_msg"):
        st.warning(st.session_state["payment_status_msg"])

    tab_code, tab_iban = st.tabs([
        "🔑 Enter Access Code",
        "🏦 IBAN / SWIFT Bank Transfer",
    ])

    # --- TAB 1: ENTER ACCESS CODE ---
    with tab_code:
        st.markdown("**Have an Access Code or Voucher?**")
        st.write("Enter your Access Code below to unlock the full interpretation and PDF report immediately.")
        c_code1, c_code2 = st.columns([2.5, 1.2])
        with c_code1:
            entered_code = st.text_input(
                "Access Code",
                placeholder="e.g., PRO-XXXX-XXXX",
                label_visibility="collapsed",
                key=f"{key_prefix}_input_access_code_field",
            )
        with c_code2:
            if st.button("🔓 Unlock Report", type="primary", use_container_width=True, key=f"{key_prefix}_btn_verify_access_code"):
                ok, msg = verify_access_code(entered_code, ref_id)
                if ok:
                    st.session_state["payment_unlocked"] = True
                    st.session_state["payment_method_used"] = "Access Code"
                    st.session_state["payment_status_msg"] = msg
                    st.rerun()
                else:
                    st.error(msg)

    # --- TAB 2: IBAN / SWIFT BANK TRANSFER ---
    with tab_iban:
        st.markdown(f"**International & Domestic Wire Transfer — IBAN / SWIFT ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})**")
        st.write(
            "Transfer the exact amount using the banking details below and include your unique "
            "**Payment Reference** so we can send you your Access Code immediately upon receipt."
        )
        st.markdown(
            f"""
            <div class="info-card" style="background-color:#ffffff;">
                <table style="width:100%; border-collapse:collapse; font-size:0.93rem;">
                    <tr><td style="padding:4px 8px; font-weight:700; width:36%;">Beneficiary:</td><td style="padding:4px 8px;">{cfg['BANK_BENEFICIARY']}</td></tr>
                    <tr><td style="padding:4px 8px; font-weight:700;">Bank Name:</td><td style="padding:4px 8px;">{cfg['BANK_NAME']} ({cfg['BANK_ADDRESS']})</td></tr>
                    <tr><td style="padding:4px 8px; font-weight:700;">IBAN:</td><td style="padding:4px 8px;"><code>{cfg['BANK_IBAN']}</code></td></tr>
                    <tr><td style="padding:4px 8px; font-weight:700;">BIC / SWIFT:</td><td style="padding:4px 8px;"><code>{cfg['BANK_SWIFT']}</code></td></tr>
                    <tr><td style="padding:4px 8px; font-weight:700;">Amount &amp; Currency:</td><td style="padding:4px 8px;"><strong>{cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']}</strong></td></tr>
                    <tr><td style="padding:4px 8px; font-weight:700;">Payment Reference:</td><td style="padding:4px 8px;"><code>{ref_id}</code> <em>(Mandatory)</em></td></tr>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            f"After completing the transfer, send confirmation to **{cfg['SUPPORT_EMAIL']}** "
            f"with reference `{ref_id}` to receive your Access Code."
        )

    # Administrator Code Generator expander (always visible so admin can generate client codes)
    admin_pwd = ""
    try:
        secrets_obj = {k: v for k, v in st.secrets.items()}
        pay_sec_adm = secrets_obj.get("payment")
        if pay_sec_adm is not None:
            pay_dict = {k: v for k, v in pay_sec_adm.items()} if hasattr(pay_sec_adm, "items") else (dict(pay_sec_adm) if isinstance(pay_sec_adm, dict) else {})
            if pay_dict.get("ADMIN_PASSWORD"):
                admin_pwd = str(pay_dict.get("ADMIN_PASSWORD")).strip()
        if not admin_pwd and secrets_obj.get("ADMIN_PASSWORD"):
            admin_pwd = str(secrets_obj.get("ADMIN_PASSWORD")).strip()
    except Exception:
        admin_pwd = ""

    if not admin_pwd:
        admin_pwd = str(os.environ.get("ADMIN_PASSWORD", "")).strip()

    with st.expander("🛠️ Administrator: Generate Client Access Code"):
        client_ref = st.text_input(
            "Client Payment Reference (e.g. LAB-1234ABCD)",
            value=ref_id,
            key=f"{key_prefix}_admin_client_ref",
        )
        if admin_pwd:
            pwd_in = st.text_input("Admin Password", type="password", key=f"{key_prefix}_admin_pwd_in")
            if st.button("Generate Access Code", key=f"{key_prefix}_btn_admin_gen_code"):
                if hmac.compare_digest(pwd_in.strip(), admin_pwd):
                    gen_code = generate_signed_access_code(client_ref)
                    st.success(f"Generated Access Code for `{client_ref}`: **`{gen_code}`**")
                else:
                    st.error("Invalid administrator password.")
        else:
            st.info(
                "Add `ADMIN_PASSWORD = \"your_password\"` under `[payment]` in Streamlit Cloud **Settings → Secrets** "
                "to protect code generation with your admin password."
            )
            if st.button("Generate Access Code (Unprotected Mode)", key=f"{key_prefix}_btn_admin_gen_code_open"):
                gen_code = generate_signed_access_code(client_ref)
                st.success(f"Generated Access Code for `{client_ref}`: **`{gen_code}`**")

    return False
