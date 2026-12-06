import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
import base64
from typing import Dict, Any, Optional, Tuple
import streamlit as st


def get_payment_config() -> Dict[str, Any]:
    """Loads payment settings from st.secrets or environment variables with safe defaults."""
    secrets = {}
    try:
        secrets = dict(st.secrets)
    except Exception:
        secrets = {}

    pay_sec = secrets.get("payment", {}) if isinstance(secrets.get("payment"), dict) else {}

    def _get(key: str, default: str = "") -> str:
        if key in pay_sec and pay_sec[key] is not None:
            return str(pay_sec[key]).strip()
        if key in secrets and secrets[key] is not None:
            return str(secrets[key]).strip()
        return str(os.environ.get(key, default)).strip()

    raw_codes = pay_sec.get("ACCESS_CODES") or secrets.get("ACCESS_CODES") or os.environ.get("ACCESS_CODES", "")
    if isinstance(raw_codes, (list, tuple, set)):
        valid_codes = {str(c).strip().upper() for c in raw_codes if str(c).strip()}
    else:
        valid_codes = {c.strip().upper() for c in str(raw_codes).split(",") if c.strip()}

    # Add a default demo/master code if none configured so testing works out-of-the-box
    master_secret = _get("ACCESS_SIGNING_SECRET", "SMBK-HEALTH-PRO-2026-SECRET")

    return {
        "PRICE_AMOUNT": _get("PRICE_AMOUNT", "19.00"),
        "PRICE_CURRENCY": _get("PRICE_CURRENCY", "EUR").upper(),
        "PRODUCT_NAME": _get("PRODUCT_NAME", "Complete Laboratory Report Interpretation & Wellness Plan"),
        # Stripe Checkout
        "STRIPE_SECRET_KEY": _get("STRIPE_SECRET_KEY", ""),
        "STRIPE_CHECKOUT_URL": _get("STRIPE_CHECKOUT_URL", ""),
        "APP_BASE_URL": _get("APP_BASE_URL", ""),
        # PayPal
        "PAYPAL_CLIENT_ID": _get("PAYPAL_CLIENT_ID", ""),
        "PAYPAL_CLIENT_SECRET": _get("PAYPAL_CLIENT_SECRET", ""),
        "PAYPAL_MODE": _get("PAYPAL_MODE", "live").lower(),  # 'live' or 'sandbox'
        "PAYPAL_PAYMENT_URL": _get("PAYPAL_PAYMENT_URL", ""),
        # IBAN / SWIFT
        "BANK_BENEFICIARY": _get("BANK_BENEFICIARY", "Garden of Nature / SMBK"),
        "BANK_NAME": _get("BANK_NAME", "Your Bank Name"),
        "BANK_ADDRESS": _get("BANK_ADDRESS", "Serbia"),
        "BANK_IBAN": _get("BANK_IBAN", "RS35000000000000000000"),
        "BANK_SWIFT": _get("BANK_SWIFT", "XXXXXXXX"),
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

    return False, "Invalid access code. Please check your code or complete payment first."


# ---------------------------------------------------------------------------
# STRIPE CHECKOUT API INTEGRATION (Optional automated redirect & verification)
# ---------------------------------------------------------------------------
def create_stripe_checkout_session(reference_id: str, customer_email: str = "") -> Tuple[Optional[str], Optional[str]]:
    """
    Creates a Stripe Checkout Session via REST API (no extra SDK required) if STRIPE_SECRET_KEY is set.
    Returns (checkout_url, error_message).
    """
    cfg = get_payment_config()
    secret_key = cfg["STRIPE_SECRET_KEY"]
    if not secret_key:
        if cfg["STRIPE_CHECKOUT_URL"]:
            return cfg["STRIPE_CHECKOUT_URL"], None
        return None, "Stripe is not configured yet. Add STRIPE_SECRET_KEY or STRIPE_CHECKOUT_URL in .streamlit/secrets.toml."

    base_url = cfg["APP_BASE_URL"].rstrip("/")
    if not base_url:
        return None, "APP_BASE_URL is required in secrets.toml to return users after Stripe Checkout."

    try:
        amount_cents = int(round(float(cfg["PRICE_AMOUNT"]) * 100))
    except ValueError:
        amount_cents = 1900

    success_url = f"{base_url}/?payment_provider=stripe&session_id={{CHECKOUT_SESSION_ID}}&ref={urllib.parse.quote(reference_id)}"
    cancel_url = f"{base_url}/?payment_cancelled=1&ref={urllib.parse.quote(reference_id)}"

    payload = {
        "mode": "payment",
        "success_url": success_url,
        "cancel_url": cancel_url,
        "client_reference_id": reference_id,
        "line_items[0][price_data][currency]": cfg["PRICE_CURRENCY"].lower(),
        "line_items[0][price_data][product_data][name]": cfg["PRODUCT_NAME"],
        "line_items[0][price_data][unit_amount]": str(amount_cents),
        "line_items[0][quantity]": "1",
    }
    if customer_email and "@" in customer_email:
        payload["customer_email"] = customer_email.strip()

    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.stripe.com/v1/checkout/sessions",
        data=data,
        headers={
            "Authorization": f"Bearer {secret_key}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body.get("url"), None
    except Exception as e:
        return None, f"Stripe session creation failed: {e}"


def verify_stripe_checkout_session(session_id: str) -> Tuple[bool, str]:
    """Verifies a completed Stripe Checkout session ID directly with Stripe API."""
    cfg = get_payment_config()
    secret_key = cfg["STRIPE_SECRET_KEY"]
    if not secret_key or not session_id:
        return False, "Missing Stripe configuration or session ID."

    url = f"https://api.stripe.com/v1/checkout/sessions/{urllib.parse.quote(session_id)}"
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {secret_key}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if body.get("payment_status") == "paid":
                return True, f"Stripe payment verified (Session: {session_id[:16]}...)."
            return False, f"Stripe payment status: {body.get('payment_status', 'unpaid')}."
    except Exception as e:
        return False, f"Unable to verify Stripe payment: {e}"


# ---------------------------------------------------------------------------
# PAYPAL ORDERS API INTEGRATION (Optional automated redirect & capture)
# ---------------------------------------------------------------------------
def _paypal_base_url(mode: str) -> str:
    return "https://api-m.sandbox.paypal.com" if mode == "sandbox" else "https://api-m.paypal.com"


def _get_paypal_access_token(cfg: Dict[str, Any]) -> Optional[str]:
    cid = cfg["PAYPAL_CLIENT_ID"]
    csec = cfg["PAYPAL_CLIENT_SECRET"]
    if not cid or not csec:
        return None
    auth = base64.b64encode(f"{cid}:{csec}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        f"{_paypal_base_url(cfg['PAYPAL_MODE'])}/v1/oauth2/token",
        data=b"grant_type=client_credentials",
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body.get("access_token")
    except Exception:
        return None


def create_paypal_order(reference_id: str) -> Tuple[Optional[str], Optional[str]]:
    """Creates a PayPal Order and returns (approval_url, error_message)."""
    cfg = get_payment_config()
    token = _get_paypal_access_token(cfg)
    if not token:
        if cfg["PAYPAL_PAYMENT_URL"]:
            return cfg["PAYPAL_PAYMENT_URL"], None
        return None, "PayPal API is not configured yet. Add PAYPAL_CLIENT_ID/SECRET or PAYPAL_PAYMENT_URL in secrets.toml."

    base_url = cfg["APP_BASE_URL"].rstrip("/")
    if not base_url:
        return None, "APP_BASE_URL is required in secrets.toml to return users after PayPal checkout."

    payload = {
        "intent": "CAPTURE",
        "purchase_units": [
            {
                "reference_id": reference_id,
                "description": cfg["PRODUCT_NAME"][:120],
                "amount": {
                    "currency_code": cfg["PRICE_CURRENCY"],
                    "value": f"{float(cfg['PRICE_AMOUNT']):.2f}",
                },
            }
        ],
        "application_context": {
            "return_url": f"{base_url}/?payment_provider=paypal&ref={urllib.parse.quote(reference_id)}",
            "cancel_url": f"{base_url}/?payment_cancelled=1&ref={urllib.parse.quote(reference_id)}",
            "user_action": "PAY_NOW",
        },
    }
    req = urllib.request.Request(
        f"{_paypal_base_url(cfg['PAYPAL_MODE'])}/v2/checkout/orders",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            for link in body.get("links", []):
                if link.get("rel") == "approve":
                    return link.get("href"), None
            return None, "PayPal approval link not returned."
    except Exception as e:
        return None, f"PayPal order creation failed: {e}"


def capture_paypal_order(order_id: str) -> Tuple[bool, str]:
    """Captures and verifies an approved PayPal order token."""
    cfg = get_payment_config()
    token = _get_paypal_access_token(cfg)
    if not token or not order_id:
        return False, "Missing PayPal credentials or order ID."

    req = urllib.request.Request(
        f"{_paypal_base_url(cfg['PAYPAL_MODE'])}/v2/checkout/orders/{urllib.parse.quote(order_id)}/capture",
        data=b"{}",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if body.get("status") == "COMPLETED":
                return True, f"PayPal payment completed (Order: {order_id})."
            return False, f"PayPal order status: {body.get('status', 'PENDING')}."
    except Exception as e:
        return False, f"Unable to verify PayPal order: {e}"


# ---------------------------------------------------------------------------
# STREAMLIT UI RENDERER FOR PAYMENT GATE
# ---------------------------------------------------------------------------
def init_payment_state() -> None:
    if "payment_unlocked" not in st.session_state:
        st.session_state["payment_unlocked"] = False
    if "payment_method_used" not in st.session_state:
        st.session_state["payment_method_used"] = ""
    if "payment_reference_id" not in st.session_state:
        # Unique session order reference for IBAN/SWIFT, PayPal, and Checkout
        seed = f"{time.time()}-{os.getpid()}"
        short_hash = hashlib.sha256(seed.encode("utf-8")).hexdigest().upper()[:8]
        st.session_state["payment_reference_id"] = f"LAB-{short_hash}"
    if "payment_status_msg" not in st.session_state:
        st.session_state["payment_status_msg"] = ""
    if "stripe_checkout_link" not in st.session_state:
        st.session_state["stripe_checkout_link"] = ""
    if "paypal_checkout_link" not in st.session_state:
        st.session_state["paypal_checkout_link"] = ""


def process_payment_redirect_callbacks() -> None:
    """Checks URL query parameters when a user returns from Stripe Checkout or PayPal."""
    init_payment_state()
    if st.session_state.get("payment_unlocked"):
        return

    try:
        qp = st.query_params
    except Exception:
        return

    provider = str(qp.get("payment_provider", "")).lower()
    if not provider:
        return

    if provider == "stripe":
        session_id = str(qp.get("session_id", ""))
        if session_id:
            ok, msg = verify_stripe_checkout_session(session_id)
            if ok:
                st.session_state["payment_unlocked"] = True
                st.session_state["payment_method_used"] = "Card / Checkout (Stripe)"
                st.session_state["payment_status_msg"] = msg
                try:
                    st.query_params.clear()
                except Exception:
                    pass
            else:
                st.session_state["payment_status_msg"] = msg

    elif provider == "paypal":
        token_id = str(qp.get("token", ""))
        if token_id:
            ok, msg = capture_paypal_order(token_id)
            if ok:
                st.session_state["payment_unlocked"] = True
                st.session_state["payment_method_used"] = "PayPal"
                st.session_state["payment_status_msg"] = msg
                try:
                    st.query_params.clear()
                except Exception:
                    pass
            else:
                st.session_state["payment_status_msg"] = msg


def render_payment_gate_ui(has_lab_data: bool, key_prefix: str = "main") -> bool:
    """
    Renders the English payment & access control panel.
    Users can upload and view extracted lab values freely, but cannot run interpretations
    or full analysis until payment is verified or a valid access code is entered.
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
                herbal protocols, supplement/medication notes, and the downloadable PDF report</strong>,
                please complete a one-time payment of <strong>{cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']}</strong>
                or enter your Access Code below.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("payment_status_msg"):
        st.warning(st.session_state["payment_status_msg"])

    tab_checkout, tab_paypal, tab_iban, tab_code = st.tabs([
        "💳 Card / Checkout",
        "🅿️ PayPal",
        "🏦 IBAN / SWIFT Bank Transfer",
        "🔑 Enter Access Code",
    ])

    # --- TAB 1: CARD / CHECKOUT ---
    with tab_checkout:
        st.markdown(f"**Instant Card Payment ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})**")
        st.write(
            "Pay securely with Visa, Mastercard, Apple Pay, or Google Pay via Checkout. "
            "Access unlocks automatically immediately after payment confirmation."
        )
        payer_email = st.text_input(
            "Your Email Address (for payment receipt & access backup)",
            placeholder="you@example.com",
            key=f"{key_prefix}_checkout_payer_email",
        )
        if cfg["STRIPE_SECRET_KEY"]:
            if st.button("💳 Generate Checkout Link & Pay Now", type="primary", use_container_width=True, key=f"{key_prefix}_btn_stripe_gen"):
                url, err = create_stripe_checkout_session(ref_id, payer_email)
                if url:
                    st.session_state["stripe_checkout_link"] = url
                else:
                    st.error(err)
            if st.session_state.get("stripe_checkout_link"):
                st.link_button(
                    f"➡️ Proceed to Secure Checkout ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                    st.session_state["stripe_checkout_link"],
                    type="primary",
                    use_container_width=True,
                )
        elif cfg["STRIPE_CHECKOUT_URL"]:
            st.link_button(
                f"➡️ Proceed to Secure Checkout ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                cfg["STRIPE_CHECKOUT_URL"],
                type="primary",
                use_container_width=True,
            )
            st.caption(
                f"Include Payment Reference **{ref_id}** during checkout if prompted, "
                "or enter the Access Code sent to your email in the 'Enter Access Code' tab."
            )
        else:
            st.info(
                "Checkout link is ready to be connected. Configure `STRIPE_SECRET_KEY` or `STRIPE_CHECKOUT_URL` "
                "in `.streamlit/secrets.toml` to enable live card checkout."
            )

    # --- TAB 2: PAYPAL ---
    with tab_paypal:
        st.markdown(f"**Pay with PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})**")
        st.write(
            "Complete your payment using your PayPal account or debit/credit card via PayPal. "
            "Your session reference ID is automatically attached."
        )
        if cfg["PAYPAL_CLIENT_ID"] and cfg["PAYPAL_CLIENT_SECRET"]:
            if st.button("🅿️ Create PayPal Payment Link", type="primary", use_container_width=True, key=f"{key_prefix}_btn_paypal_gen"):
                url, err = create_paypal_order(ref_id)
                if url:
                    st.session_state["paypal_checkout_link"] = url
                else:
                    st.error(err)
            if st.session_state.get("paypal_checkout_link"):
                st.link_button(
                    f"➡️ Pay with PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                    st.session_state["paypal_checkout_link"],
                    type="primary",
                    use_container_width=True,
                )
        elif cfg["PAYPAL_PAYMENT_URL"]:
            st.link_button(
                f"➡️ Pay via PayPal ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})",
                cfg["PAYPAL_PAYMENT_URL"],
                type="primary",
                use_container_width=True,
            )
            st.caption(
                f"Please add Payment Reference **{ref_id}** in your PayPal payment note. "
                "Once confirmed, enter your Access Code in the 'Enter Access Code' tab."
            )
        else:
            st.info(
                "PayPal payment is ready to be connected. Configure `PAYPAL_CLIENT_ID` & `PAYPAL_CLIENT_SECRET` "
                "(for automatic instant unlock) or `PAYPAL_PAYMENT_URL` in `.streamlit/secrets.toml`."
            )

    # --- TAB 3: IBAN / SWIFT BANK TRANSFER ---
    with tab_iban:
        st.markdown(f"**International & Domestic Wire Transfer — IBAN / SWIFT ({cfg['PRICE_AMOUNT']} {cfg['PRICE_CURRENCY']})**")
        st.write(
            "Transfer the exact amount using the banking details below and include your unique "
            "**Payment Reference** so we can issue your Access Code immediately upon receipt."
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
            f"After completing the wire transfer, you may also send your transfer confirmation to "
            f"**{cfg['SUPPORT_EMAIL']}** with reference `{ref_id}` to receive your Access Code."
        )

    # --- TAB 4: ENTER ACCESS CODE ---
    with tab_code:
        st.markdown("**Already Completed Payment or Have a Voucher Code?**")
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

    # Optional Admin Code Generator expander (protected by admin password in secrets)
    admin_pwd = ""
    try:
        admin_pwd = str(st.secrets.get("payment", {}).get("ADMIN_PASSWORD", "") or st.secrets.get("ADMIN_PASSWORD", "")).strip()
    except Exception:
        admin_pwd = ""

    if admin_pwd:
        with st.expander("🛠️ Administrator: Generate Client Access Code"):
            pwd_in = st.text_input("Admin Password", type="password", key=f"{key_prefix}_admin_pwd_in")
            client_ref = st.text_input("Client Payment Reference (e.g. LAB-1234ABCD)", value=ref_id, key=f"{key_prefix}_admin_client_ref")
            if st.button("Generate Access Code", key=f"{key_prefix}_btn_admin_gen_code"):
                if hmac.compare_digest(pwd_in.strip(), admin_pwd):
                    gen_code = generate_signed_access_code(client_ref)
                    st.success(f"Generated Access Code for `{client_ref}`: **`{gen_code}`**")
                else:
                    st.error("Invalid administrator password.")

    return False
