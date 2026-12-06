import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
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
    paypal_mode = _get("PAYPAL_MODE", "live").lower()
    if paypal_mode not in ("sandbox", "live"):
        paypal_mode = "live"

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
        # PayPal settings
        "PAYPAL_MODE": paypal_mode,
        "PAYPAL_CLIENT_ID": _get("PAYPAL_CLIENT_ID", ""),
        "PAYPAL_CLIENT_SECRET": _get("PAYPAL_CLIENT_SECRET", ""),
        "PAYPAL_CHECKOUT_URL": _get("PAYPAL_CHECKOUT_URL", ""),
        "APP_RETURN_URL": _get("APP_RETURN_URL", ""),
        # Access codes & HMAC token generator
        "VALID_CODES": valid_codes,
        "ACCESS_SIGNING_SECRET": master_secret,
    }


def generate_signed_access_code(reference_id: str, secret: Optional[str] = None) -> str:
    """
    Generates a deterministic, verifiable access code tied to an order/reference ID.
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

    if code in cfg["VALID_CODES"]:
        return True, "Access unlocked via verified access code."

    if reference_id:
        expected = generate_signed_access_code(reference_id, cfg["ACCESS_SIGNING_SECRET"])
        if hmac.compare_digest(code, expected):
            return True, "Access unlocked! Payment reference code verified."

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

    return False, "Invalid access code. Please check your code or complete payment first."


# ---------------------------------------------------------------------------
# PAYPAL ORDERS V2 API HELPERS (CREATE ORDER & CAPTURE/VERIFY PAYMENT)
# ---------------------------------------------------------------------------
def _paypal_base_url(mode: str) -> str:
    return "https://api-m.sandbox.paypal.com" if mode == "sandbox" else "https://api-m.paypal.com"


def _paypal_get_access_token(cfg: Dict[str, Any]) -> Tuple[Optional[str], str]:
    client_id = cfg.get("PAYPAL_CLIENT_ID", "")
    client_secret = cfg.get("PAYPAL_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        return None, "PayPal API credentials (PAYPAL_CLIENT_ID / PAYPAL_CLIENT_SECRET) are not configured."

    base_url = _paypal_base_url(cfg.get("PAYPAL_MODE", "live"))
    url = f"{base_url}/v1/oauth2/token"
    data = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode("utf-8")

    import base64
    auth_b64 = base64.b64encode(f"{client_id}:{client_secret}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Basic {auth_b64}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            token = payload.get("access_token")
            if token:
                return token, ""
            return None, "PayPal did not return an access token."
    except Exception as exc:
        return None, f"PayPal authentication error: {exc}"


def create_paypal_order(reference_id: str, return_url: str = "") -> Tuple[Optional[str], Optional[str], str]:
    """
    Creates a PayPal v2 Order for PRICE_AMOUNT / PRICE_CURRENCY (default 8.00 EUR).
    Returns (order_id, approve_url, error_message).
    """
    cfg = get_payment_config()
    token, err = _paypal_get_access_token(cfg)
    if not token:
        return None, None, err

    base_url = _paypal_base_url(cfg.get("PAYPAL_MODE", "live"))
    amount_str = f"{float(cfg['PRICE_AMOUNT']):.2f}"
    currency_str = cfg["PRICE_CURRENCY"]

    app_ctx: Dict[str, Any] = {
        "brand_name": "Garden of Nature / SMBK",
        "user_action": "PAY_NOW",
    }
    if return_url:
        sep = "&" if "?" in return_url else "?"
        app_ctx["return_url"] = f"{return_url}{sep}pp_ref={urllib.parse.quote(reference_id)}"
        app_ctx["cancel_url"] = f"{return_url}{sep}pp_cancel=1"

    body = {
        "intent": "CAPTURE",
        "purchase_units": [
            {
                "reference_id": reference_id,
                "custom_id": reference_id,
                "description": cfg["PRODUCT_NAME"][:120],
                "amount": {
                    "currency_code": currency_str,
                    "value": amount_str,
                },
            }
        ],
        "application_context": app_ctx,
    }

    req = urllib.request.Request(
        f"{base_url}/v2/checkout/orders",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "PayPal-Request-Id": f"{reference_id}-{int(time.time())}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            order_id = data.get("id")
            approve_url = None
            for link in data.get("links", []):
                if link.get("rel") in ("approve", "payer-action"):
                    approve_url = link.get("href")
                    break
            if order_id and approve_url:
                return order_id, approve_url, ""
            return None, None, "Could not retrieve PayPal approval link."
    except Exception as exc:
        return None, None, f"Failed to create PayPal order: {exc}"


def capture_and_verify_paypal_order(order_id: str) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Captures (or inspects if already captured) a PayPal order and verifies that
    the amount matches 8.00 EUR (or configured PRICE_AMOUNT/PRICE_CURRENCY) and status is COMPLETED.
    """
    cfg = get_payment_config()
    token, err = _paypal_get_access_token(cfg)
    if not token:
        return False, err, {}

    base_url = _paypal_base_url(cfg.get("PAYPAL_MODE", "live"))
    expected_amount = float(cfg["PRICE_AMOUNT"])
    expected_currency = cfg["PRICE_CURRENCY"]

    def _extract_completed_payment(order_json: Dict[str, Any]) -> Tuple[bool, str]:
        status = str(order_json.get("status", "")).upper()
        if status == "COMPLETED":
            for pu in order_json.get("purchase_units", []):
                captures = pu.get("payments", {}).get("captures", [])
                for cap in captures:
                    if str(cap.get("status", "")).upper() == "COMPLETED":
                        amt = cap.get("amount", {})
                        curr = str(amt.get("currency_code", "")).upper()
                        try:
                            val = float(amt.get("value", 0.0))
                        except Exception:
                            val = 0.0
                        if curr == expected_currency and val + 1e-6 >= expected_amount:
                            return True, f"PayPal payment verified ({val:.2f} {curr})."
                        return False, f"Payment amount/currency mismatch ({val:.2f} {curr})."
            return True, "PayPal order completed."
        return False, f"PayPal order status is {status or 'UNKNOWN'}."

    # 1. Try capturing order
    cap_req = urllib.request.Request(
        f"{base_url}/v2/checkout/orders/{urllib.parse.quote(order_id)}/capture",
        data=b"{}",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(cap_req, timeout=15) as resp:
            cap_data = json.loads(resp.read().decode("utf-8"))
            ok, msg = _extract_completed_payment(cap_data)
            if ok:
                return True, msg, cap_data
    except Exception:
        pass

    # 2. Fallback: GET order details (e.g., if already captured)
    get_req = urllib.request.Request(
        f"{base_url}/v2/checkout/orders/{urllib.parse.quote(order_id)}",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(get_req, timeout=15) as resp:
            get_data = json.loads(resp.read().decode("utf-8"))
            ok, msg = _extract_completed_payment(get_data)
            return ok, msg, get_data
    except Exception as exc:
        return False, f"Could not verify PayPal order {order_id}: {exc}", {}


# ---------------------------------------------------------------------------
# STREAMLIT UI RENDERER FOR PAYMENT GATE (PAYPAL + ACCESS CODE + IBAN/SWIFT)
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
    if "paypal_pending_order_id" not in st.session_state:
        st.session_state["paypal_pending_order_id"] = ""
    if "paypal_approve_url" not in st.session_state:
        st.session_state["paypal_approve_url"] = ""


def process_payment_redirect_callbacks() -> None:
    """
    Handles automatic return from PayPal checkout (query params: ?token=<ORDER_ID>&pp_ref=<REF>)
    and automatically unlocks access once payment is verified as COMPLETED.
    """
    init_payment_state()
    if st.session_state.get("payment_unlocked"):
        return

    try:
        qparams = dict(st.query_params)
    except Exception:
        qparams = {}

    def _first(val: Any) -> str:
        if isinstance(val, (list, tuple)):
            return str(val[0]).strip() if val else ""
        return str(val).strip() if val is not None else ""

    pp_token = _first(qparams.get("token")) or _first(qparams.get("pp_order_id")) or st.session_state.get("paypal_pending_order_id", "")
    pp_cancel = _first(qparams.get("pp_cancel"))

    if pp_cancel == "1":
        st.session_state["payment_status_msg"] = "PayPal payment was cancelled. You can try again or use another method."
        try:
            st.query_params.clear()
        except Exception:
            pass
        return

    if pp_token and (_first(qparams.get("token")) or _first(qparams.get("pp_order_id"))):
        cfg = get_payment_config()
        ok, msg, order_data = capture_and_verify_paypal_order(pp_token)
        if ok:
            st.session_state["payment_unlocked"] = True
            st.session_state["payment_method_used"] = f"PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})"
            st.session_state["payment_status_msg"] = msg
            st.session_state["paypal_pending_order_id"] = ""
            st.session_state["paypal_approve_url"] = ""
            try:
                st.query_params.clear()
            except Exception:
                pass
        else:
            st.session_state["payment_status_msg"] = f"PayPal verification pending/failed: {msg}"


def render_payment_gate_ui(has_lab_data: bool, key_prefix: str = "main") -> bool:
    """
    Renders access control panel with:
      1. PayPal (8.00 EUR automatic unlock)
      2. Enter Access Code (instant unlock)
      3. IBAN / SWIFT Bank Transfer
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
                pay via <strong>PayPal</strong>, enter your <strong>Access Code</strong>, or complete an <strong>IBAN / SWIFT Bank Transfer</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("payment_status_msg"):
        st.warning(st.session_state["payment_status_msg"])

    tab_paypal, tab_code, tab_iban = st.tabs([
        f"💳 PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
        "🔑 Enter Access Code",
        "🏦 IBAN / SWIFT Bank Transfer",
    ])

    # --- TAB 1: PAYPAL ---
    with tab_paypal:
        st.markdown(f"**Pay {cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']} via PayPal — Automatic Unlock**")
        st.write(
            "Complete the payment in PayPal. When you return to the app, access is verified and unlocked automatically."
        )

        has_api_creds = bool(cfg.get("PAYPAL_CLIENT_ID") and cfg.get("PAYPAL_CLIENT_SECRET"))
        if has_api_creds:
            if st.button(
                f"💳 Generate PayPal Checkout ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                type="primary",
                use_container_width=True,
                key=f"{key_prefix}_btn_create_paypal",
            ):
                ret_url = cfg.get("APP_RETURN_URL", "").strip()
                order_id, approve_url, err = create_paypal_order(ref_id, return_url=ret_url)
                if order_id and approve_url:
                    st.session_state["paypal_pending_order_id"] = order_id
                    st.session_state["paypal_approve_url"] = approve_url
                    st.rerun()
                else:
                    st.error(err or "Could not start PayPal checkout.")

            if st.session_state.get("paypal_approve_url"):
                st.link_button(
                    f"👉 Continue to PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                    st.session_state["paypal_approve_url"],
                    use_container_width=True,
                )
                pending_oid = st.session_state.get("paypal_pending_order_id", "")
                if pending_oid and st.button(
                    "✅ I Completed PayPal Payment — Verify & Unlock Now",
                    use_container_width=True,
                    key=f"{key_prefix}_btn_verify_paypal",
                ):
                    ok, msg, _ = capture_and_verify_paypal_order(pending_oid)
                    if ok:
                        st.session_state["payment_unlocked"] = True
                        st.session_state["payment_method_used"] = f"PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})"
                        st.session_state["payment_status_msg"] = msg
                        st.session_state["paypal_pending_order_id"] = ""
                        st.session_state["paypal_approve_url"] = ""
                        st.rerun()
                    else:
                        st.error(msg)
        else:
            st.info(
                "Add `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET` under `[payment]` in Streamlit Cloud **Settings → Secrets** "
                "for automatic order creation and verification after PayPal checkout."
            )
            if cfg.get("PAYPAL_CHECKOUT_URL"):
                st.link_button(
                    f"👉 Pay {cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']} via PayPal Link",
                    cfg["PAYPAL_CHECKOUT_URL"],
                    use_container_width=True,
                )
            st.caption(
                f"Reference ID: `{ref_id}` • Support: **{cfg['SUPPORT_EMAIL']}**"
            )

    # --- TAB 2: ENTER ACCESS CODE ---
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

    # --- TAB 3: IBAN / SWIFT BANK TRANSFER ---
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

    # Administrator Code Generator expander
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
                'Add `ADMIN_PASSWORD = "your_password"` under `[payment]` in Streamlit Cloud **Settings → Secrets** '
                "to protect code generation with your admin password."
            )
            if st.button("Generate Access Code (Unprotected Mode)", key=f"{key_prefix}_btn_admin_gen_code_open"):
                gen_code = generate_signed_access_code(client_ref)
                st.success(f"Generated Access Code for `{client_ref}`: **`{gen_code}`**")

    return False
