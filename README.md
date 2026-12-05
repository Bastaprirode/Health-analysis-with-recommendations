# Complete Health Analysis & Natural Support (English Edition)

A Streamlit application for structured laboratory report interpretation (LIS reference ranges), OCR data extraction from lab report photos/PDFs, symptom-guided lab test recommendations, 7-day meal plans, herbal recipes, informational supplement/medication overviews, safe musculoskeletal exercises, and multi-page PDF report generation.

## Included Files
- `app.py` — Main Streamlit interface (5 tabs: Lab Input & OCR, Detailed Results & PDF, Symptom Assessment, Musculoskeletal Exercises, Trend Comparison)
- `analiza_engine.py` — OCR extraction pipeline, parameter parser, correlation analysis, 7-day meal plans, herbal recipes, informational supplement/medication guide, and PDF report generator
- `lis_referentne_baze.py` — LIS reference intervals, units, categories, and bilingual/English aliases
- `tumacenja_parametara.py` — Detailed parameter-by-parameter clinical and wellness explanations
- `vezbe_lokomotorni.py` — Guided spine, disc, sciatica, cervical, and joint exercise programs
- `requirements.txt` — Python dependencies
- `packages.txt` — System OCR & font packages (for Streamlit Community Cloud / Linux)
- `.streamlit/config.toml` — Custom UI theme

## Running Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
