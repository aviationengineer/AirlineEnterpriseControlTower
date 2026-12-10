# AeroStrat Analytics

**Global Airline Strategic Positioning & Competitive Intelligence Platform** —
an executive-grade Streamlit application driven by a parametric Excel backend
and a Python data-engineering / scoring pipeline.

> **Data disclaimer:** all figures are **illustrative sample data** for a
> portfolio demonstration. They are directionally realistic but are not
> audited airline results and must not be used for investment or operational
> decisions.

## Architecture

```
airline_strategy_master.xlsx   Parametric backend (weights, bounds, KPIs)
        │  pandas ingestion + schema validation + imputation
        ▼
data_engine.py                 Normalization → pillar scores → Composite
                               Strategic Index (0-100) → quadrant matrix
        │  override dicts from the UI (what-if without touching Excel)
        ▼
app.py                         4-page Streamlit + Plotly executive app
generate_excel_backend.py      Regenerates the workbook from scratch
```

### Excel backend (`airline_strategy_master.xlsx`)

| Tab | Contents |
|---|---|
| `Parameters_Weights` | Pillar weights (sum 100%): Financial Strength, Network & Hub Connectivity, Operational Reliability, Customer Experience & Brand, Cost Efficiency, Fleet & Sustainability; sub-metric weights with normalization bounds (winsorization min/max, lower-is-better flags); quadrant thresholds |
| `Airline_Master` | 18 airlines — IATA/ICAO, region, alliance, business model (FSNC/LCC/ULCC/Hybrid), hubs. Includes Qatar Airways, Emirates, Singapore Airlines, Turkish Airlines |
| `Historical_KPIs` | 2020–2026 panel: ASK, RPK, load factor, yield, RASK, CASK, operating margin, OTP, fleet age, SAF adoption, NPS, destinations, hub connectivity (pandemic dip + recovery profile) |
| `Global_Ranking_Standards` | Skytrax (Star Rating + Awards), APEX World Class & Official Ratings, AirlineRatings.com (Excellence + Safety), Cirium OTP, OAG Megahubs, IATA IOSA, JACDEC — focus, methodology, frequency, key metrics, limitations |

### Scoring method

- Each KPI is winsorized to its Excel bounds and min-max scaled to 0–100;
  metrics where lower is better (`CASK`, `Fleet_Avg_Age_Yrs`) are inverted.
  Degenerate bounds (min = max) score a neutral 50 — no division by zero.
- Pillar score = sub-metric-weighted average of normalized KPIs.
- **Composite Strategic Index** = pillar-weighted average (weights
  auto-normalized to 100%).
- Default matrix axes: X = Cost & Operational Efficiency (60% Cost
  Efficiency + 40% Operational Reliability), Y = Revenue Yield & Brand
  Premium (50% Financial Strength + 50% Customer Experience & Brand).
  Quadrants: *Global Titans*, *Niche Premium Leaders*, *Volume
  Discounters*, *Stranded / Vulnerable*.
- UI weight changes are passed as override dictionaries; the Excel file is
  untouched unless **Commit to Excel** is clicked.

### App pages

1. **Strategic Positioning Matrix** — Parameter Sandbox (weight sliders,
   auto-normalize, reset/commit), axis & bubble-size selectors,
   region/alliance/model/year filters, Plotly 2×2 quadrant bubble chart,
   leaderboard with sparklines, composite score bars and rank delta vs
   Excel weights, 2–4 airline pillar radar.
2. **Historical Trajectory** — animated motion scatter (2020–2026),
   trajectory vectors, rank bump chart, YoY delta table with top driver
   pillar per airline.
3. **Ranking Standards Directory** — filter by focus/methodology,
   interactive cards (biases + KPI mapping), comparison matrix.
4. **Data Governance & Excel Manager** — raw tab previews, completeness
   audit scorecard, `AeroStrat_Executive_Export.xlsx` download, workbook
   hot-reload uploader with schema validation.

## Run locally

```bash
cd AeroStrat_Analytics
pip install -r requirements.txt
python generate_excel_backend.py   # optional; app self-generates if missing
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Repo: `aviationengineer/AirlineEnterpriseControlTower`, branch `main`.
2. Main file path: `AeroStrat_Analytics/app.py`.
3. The binary `airline_strategy_master.xlsx` is **not** committed (the
   snapshot push tool is text-only); the app detects its absence and
   generates it on the fly via `generate_excel_backend.py`. All paths are
   resolved relative to `app.py`, so running from the repo root is fine.
4. **Commit to Excel** writes to the local workbook file. On Streamlit
   Cloud the filesystem is ephemeral, so committed parameters last only
   for the container/session — download the export or edit the generator
   defaults for permanent changes.

## Files

| File | Purpose |
|---|---|
| `generate_excel_backend.py` | Standalone workbook generator (openpyxl/pandas) |
| `data_engine.py` | Ingestion, validation, imputation, scoring, export |
| `app.py` | 4-page Streamlit application |
| `requirements.txt` | Python dependencies |
| `airline_strategy_master.xlsx` | Generated parametric backend (illustrative) |

## Master copy & read-write data flow

- **Committed master copy (backend source of truth):** `data/Parameters_Weights.csv`, `data/Airline_Master.csv`, `data/Historical_KPIs.csv`, `data/Global_Ranking_Standards.csv` in this repo folder. The app loads these first; the binary `airline_strategy_master.xlsx` is generated from them / by `generate_excel_backend.py`.
- **Google Sheet mirror:** https://docs.google.com/spreadsheets/d/1MIPvz0LriBjiKZDTmOpZOOgmP5hD-EsV2oLIMMJvur0/edit
- **Front-end read-write:** sidebar and Page 4 offer **Download master Excel (current weights)** — save, edit offline, then re-upload on Page 4 to hot-reload the app with your data.
