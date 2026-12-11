# Companies Profile Dashboard

Two-page Streamlit dashboard (Summary + Details) over the Companies
Profile data model: Companies, Contacts, Projects, Sales,
Purchase_Orders, Invoices.

- **Google Sheet:** https://docs.google.com/spreadsheets/d/1RPohM7B5pgYkvnibx-dxNNHgg9UG_dUOGdQ_UTd2oz8/edit
  ("Companies Profile — Data Model")
- **Seed company:** Aura Developers (AURA Kitchen & Bath, Calgary) —
  Video Advertisement project; potential work: Website Management,
  Social Media Management.
- **Deploy:** Streamlit Community Cloud, repo
  `aviationengineer/AirlineEnterpriseControlTower`, branch `main`,
  main file `Companies_Profile/app.py`.

## Data source & sharing note

The app tries a **live read** of the Google Sheet first (per-tab CSV
export). Live read works only if the sheet is shared
**anyone-with-the-link, view-only**. If it is not shared (or offline),
the app automatically falls back to the committed CSV master copy in
`data/*.csv`, and the sidebar shows which source is in use.
Use the sidebar **Refresh data** button after editing the sheet.

## Pages

1. **Summary** — KPI cards (companies, contacts, projects, pipeline
   estimated/weighted CAD, PO total, invoiced, paid, outstanding),
   sales-by-service / projects-by-status / potential-work charts,
   Aura Developers highlight, Google Sheet link.
2. **Details** — table selector with search + status filter, company
   detail view (contacts/projects/sales/POs/invoices), Excel download
   (full workbook) and per-tab CSV download.

## Code

- `models.py` — `CompanyProfileData`, `Kpis`, sheet/tab constants
- `data_loader.py` — `SheetLoader` (live → CSV fallback), `KpiEngine`,
  Excel export
- `app.py` — Streamlit UI (high-contrast dark navy sidebar)
- `data/*.csv` — committed master copy generated from
  `Companies_Profile_Data_Model.xlsx`
