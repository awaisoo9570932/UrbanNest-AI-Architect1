# UrbanNest AI Architect

A Streamlit PropTech prototype for Lahore plot analysis, indicative property valuation, construction cost planning, conceptual floor plans and exterior visualization.

## Features
- Plot photo upload / camera input and NumPy/Pillow edge overlay.
- Marla conversion with selectable 225 or 272.25 sq.ft. standards.
- Ensemble Scikit-Learn valuation model.
- Transparent synthetic demo mode; verified transaction CSV import.
- Construction estimate, indicative material quantities and budget advisor.
- Conceptual 2D floor plan and local 3D elevation fallback.
- Optional Pollinations image generation with timeout fallback.
- SQLite project and rate storage, PDF report export.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push this folder to a GitHub repository.
2. In Streamlit Community Cloud, select the repository and `app.py`.
3. Deploy using `requirements.txt`.
4. Optional secrets can be configured in Streamlit Cloud settings.

## Verified market data
Upload a CSV in **Admin / Data**. Required columns:
- `society`
- `marla`
- `price_pkr`
- `source`

Optional columns: `block_name`, `corner`, `main_boulevard`, `park_facing`, `road_width_ft`, `transaction_date`.

The initial model uses generated synthetic records only to demonstrate the workflow. It is explicitly labelled `SYNTHETIC DEMO DATA`; its R² is not real Lahore market accuracy. Do not use demo estimates for a purchase, sale, mortgage or investment decision.

## Construction rates
Initial rates in `config.py` are editable demonstration assumptions. Update them in Admin / Data using current supplier quotations and local contractor rates.

## Important limitations
- Photo edge detection is not cadastral surveying or legal boundary verification.
- Construction quantities are high-level planning estimates, not an engineer-approved BOQ.
- Floor plans and 3D fallback elevations are conceptual.
- External AI images are illustrative and are not dimensionally guaranteed construction drawings.
- A qualified Lahore architect, structural engineer, quantity surveyor and property valuer must verify real projects.
- SQLite is suitable for a small prototype; use managed persistent storage / PostgreSQL for a multi-user production SaaS deployment.
- Add proper authentication, role permissions, rate limiting and privacy controls before public commercial use.

## Project structure
```text
.
├── .streamlit/config.toml
├── .streamlit/secrets.toml.example
├── app.py
├── ai_architect_engine.py
├── property_ml_engine.py
├── construction_engine.py
├── architectural_engine.py
├── image_generation_engine.py
├── database.py
├── config.py
├── report_engine.py
├── requirements.txt
└── tests/test_engines.py
```
