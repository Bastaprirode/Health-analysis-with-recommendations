# Complete Health Analysis & Natural Support (Paywall & Payment Edition)

A Streamlit application for structured laboratory report interpretation (LIS reference ranges), OCR data extraction from lab report photos/PDFs, symptom-guided lab test recommendations, 7-day meal plans, herbal recipes, informational supplement/medication overviews, safe musculoskeletal exercises, and multi-page PDF report generation — protected by an integrated payment & access-code gate.

## How Access Control Works
1. **Free Upload & Parameter Verification:** Users can upload lab report images/PDFs, run OCR extraction, and review/edit extracted values in **Step 1 & Step 2**.
2. **Payment Gate Before Analysis:** Running full interpretations, out-of-range explanations, 7-day meal plans, herbal recipes, and PDF generation requires completing payment or entering a valid Access Code.
3. **Supported Payment Methods (all in English):**
   - **Card / Checkout (Stripe):** Supports automatic Checkout session creation and instant auto-unlock on redirect (`STRIPE_SECRET_KEY`), or a static Stripe Payment Link (`STRIPE_CHECKOUT_URL`).
   - **PayPal:** Supports automatic PayPal Orders API checkout and instant auto-unlock (`PAYPAL_CLIENT_ID` + `PAYPAL_CLIENT_SECRET`), or a static PayPal payment link (`PAYPAL_PAYMENT_URL`).
   - **IBAN / SWIFT Bank Transfer:** Displays your IBAN, BIC/SWIFT, beneficiary details, amount, and a unique session **Payment Reference** (`LAB-XXXXXXXX`). Once the wire transfer arrives, you generate a matching Access Code (`PRO-XXXX-XXXX`) using the built-in Administrator panel and send it to the client.

## Included Files
- `app.py` — Main Streamlit interface with integrated payment lock before analysis execution and results access
- `payment_gate.py` — Payment & access-code module (Stripe Checkout, PayPal Orders API, IBAN/SWIFT wire instructions, HMAC access-code verification & admin generator)
- `analiza_engine.py` — OCR extraction pipeline, parameter parser, correlation analysis, 7-day meal plans, herbal recipes, informational supplement/medication guide, and PDF report generator
- `lis_referentne_baze.py` — LIS reference intervals, units, categories, and bilingual/English aliases
- `tumacenja_parametara.py` — Detailed parameter-by-parameter clinical and wellness explanations
- `vezbe_lokomotorni.py` — Guided spine, disc, sciatica, cervical, and joint exercise programs
- `.streamlit/config.toml` — Custom UI theme
- `.streamlit/secrets.toml.example` — Template for Stripe, PayPal, IBAN/SWIFT, and Access Code configuration
- `requirements.txt` — Python dependencies
- `packages.txt` — System OCR & font packages (for Streamlit Community Cloud / Linux)

## Setup & Deployment
1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (or paste its contents into **Streamlit Cloud → App Settings → Secrets**).
2. Fill in your Stripe, PayPal, IBAN/SWIFT details, and a custom `ACCESS_SIGNING_SECRET` / `ADMIN_PASSWORD`.
3. Run locally:
```bash
pip install -r requirements.txt
streamlit run app.py
```
