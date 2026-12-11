"""Companies Profile dashboard — Summary + Details.

Data: Google Sheet "Companies Profile — Data Model" (live CSV export when
shared anyone-with-link view-only), else committed CSVs in data/.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import KpiEngine, SheetLoader, workbook_bytes
from models import DATA_TABS, SHEET_URL, CompanyProfileData

st.set_page_config(page_title="Companies Profile", page_icon="🏢",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  .stApp {background:#07182e;}
  h1,h2,h3,h4 {color:#eaf2fb !important;}
  p,li,label,.stMarkdown {color:#d7e5f5;}
  section[data-testid="stSidebar"] {background:#0a2242 !important;
      border-right:1px solid #2a5a94;}
  section[data-testid="stSidebar"] * {color:#f2f7fd !important;}
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] p {font-weight:600;}
  section[data-testid="stSidebar"] button,
  section[data-testid="stSidebar"] a[data-testid="stLinkButton"] {
      background:#14509c !important; color:#ffffff !important;
      border:1px solid #4d8fd1 !important; font-weight:700;}
  .kpi-row {display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 16px 0;}
  .kpi-card {flex:1 1 150px;background:linear-gradient(160deg,#0d2c50,#0a2140);
      border:1px solid #1d4a7a;border-radius:12px;padding:14px 16px;}
  .kpi-label {font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#9fc6f2;}
  .kpi-value {font-size:26px;font-weight:700;color:#ffffff;line-height:1.2;}
  .kpi-sub {font-size:12px;color:#b9d2ee;}
  .highlight {background:linear-gradient(160deg,#123c6b,#0a2140);
      border:1px solid #c9a227;border-radius:12px;padding:16px 18px;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading Companies Profile data…", ttl=300)
def load_data() -> CompanyProfileData:
    return SheetLoader().load(prefer_live=True)


def money(v: float) -> str:
    return f"${v:,.0f} CAD"


def kpi_cards(cards: list[tuple[str, str, str]]) -> None:
    html = '<div class="kpi-row">' + "".join(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div></div>'
        for label, value, sub in cards) + "</div>"
    st.markdown(html, unsafe_allow_html=True)


data = load_data()
engine = KpiEngine(data)
kpis = engine.compute()

# ---------------------------------------------------------------- sidebar
st.sidebar.title("🏢 Companies Profile")
st.sidebar.caption("Companies · Contacts · Projects · Sales · POs · Invoices")
page = st.sidebar.radio("Page", ["1 · Summary", "2 · Details"])
st.sidebar.divider()
st.sidebar.caption(f"Data source: **{data.source}**")
st.sidebar.link_button("📊 Open Google Sheet", SHEET_URL, use_container_width=True)
if st.sidebar.button("🔄 Refresh data", use_container_width=True):
    load_data.clear()
    st.rerun()
if not data.live:
    st.sidebar.caption("Live read needs the sheet shared "
                       "anyone-with-link, view-only. Showing committed CSVs.")


# ---------------------------------------------------------------- summary
def page_summary() -> None:
    st.title("Companies Profile — Summary")
    st.caption(f"Source: {data.source} · "
               f"[Google Sheet]({SHEET_URL})")
    kpi_cards([
        ("Companies", str(kpis.companies), "in registry"),
        ("Contacts", str(kpis.contacts), "linked people"),
        ("Projects", str(kpis.projects), "all types"),
        ("Pipeline (estimated)", money(kpis.pipeline_estimated_cad), "sales opportunities"),
        ("Pipeline (weighted)", money(kpis.pipeline_weighted_cad), "probability-weighted"),
    ])
    kpi_cards([
        ("Purchase orders", money(kpis.po_total_cad), "PO total"),
        ("Invoiced", money(kpis.invoiced_cad), "invoice total"),
        ("Paid", money(kpis.paid_cad), "received"),
        ("Outstanding balance", money(kpis.outstanding_cad), "invoiced − paid"),
    ])

    # Aura Developers highlight (first company if Aura absent)
    companies = data.companies
    if not companies.empty:
        aura = companies[companies.get("Company_Name", pd.Series(dtype=str))
                         .str.contains("Aura", case=False, na=False)]
        row = (aura.iloc[0] if len(aura) else companies.iloc[0])
        st.markdown(
            f'<div class="highlight"><h3>⭐ {row.get("Company_Name","")} '
            f'({row.get("Brand_Name","")})</h3>'
            f'<p>{row.get("Industry","")} · {row.get("City","")}, '
            f'{row.get("Province","")} · Status: <b>{row.get("Status","")}</b></p>'
            f'<p>Services: {row.get("Services_Offered","")}<br>'
            f'Potential work: <b>{row.get("Potential_Work","")}</b><br>'
            f'{row.get("Email","")} · {row.get("Phone","")} · '
            f'{row.get("Website","")}</p></div>', unsafe_allow_html=True)
        st.write("")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Sales by Service Type")
        df = engine.sales_by_service()
        if len(df):
            fig = px.bar(df, x="Service_Type", y="Opportunities",
                         color="Service_Type", text="Opportunities")
            fig.update_layout(showlegend=False, xaxis_title="", height=340)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No sales rows yet.")
    with c2:
        st.subheader("Projects by Status")
        df = KpiEngine.counts(data.projects, "Status")
        if len(df):
            fig = px.pie(df, names="Status", values="Count", hole=.45)
            fig.update_layout(height=340)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No projects yet.")
    with c3:
        st.subheader("Potential Work")
        df = engine.potential_work()
        if len(df):
            fig = px.bar(df, x="Count", y="Potential_Work", orientation="h",
                         color="Potential_Work", text="Count")
            fig.update_layout(showlegend=False, yaxis_title="", height=340)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No potential work recorded.")

    st.subheader("Companies")
    st.dataframe(companies, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------- details
STATUS_COLS = {"Companies": "Status", "Contacts": "Status",
               "Projects": "Status", "Sales": "Stage",
               "Purchase_Orders": "Status", "Invoices": "Payment_Status"}


def filtered(df: pd.DataFrame, tab: str) -> pd.DataFrame:
    c1, c2 = st.columns([2, 1])
    query = c1.text_input("Search", key=f"q_{tab}",
                          placeholder="Type to filter any column…")
    out = df
    col = STATUS_COLS.get(tab)
    if col and col in df.columns:
        options = ["All"] + sorted(v for v in df[col].unique() if v)
        pick = c2.selectbox(col, options, key=f"s_{tab}")
        if pick != "All":
            out = out[out[col] == pick]
    if query:
        mask = out.apply(lambda r: query.lower() in
                         " ".join(str(v) for v in r).lower(), axis=1)
        out = out[mask]
    return out


def page_details() -> None:
    st.title("Companies Profile — Details")
    st.caption(f"Source: {data.source}")

    st.download_button(
        "⬇️ Download Excel — Companies Profile Data Model",
        data=workbook_bytes(data),
        file_name="Companies_Profile_Data_Model.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    tab = st.selectbox("Table", DATA_TABS)
    df = data.table(tab)
    view = filtered(df, tab)
    st.caption(f"{len(view)} of {len(df)} rows")
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button(f"⬇️ Download {tab}.csv",
                       data=view.to_csv(index=False).encode(),
                       file_name=f"{tab}.csv", mime="text/csv")

    st.divider()
    st.subheader("Company Detail")
    companies = data.companies
    if companies.empty or "Company_ID" not in companies.columns:
        st.info("No companies loaded.")
        return
    labels = {f'{r.Company_ID} — {getattr(r, "Company_Name", "")}': r.Company_ID
              for r in companies.itertuples()}
    pick = st.selectbox("Company", list(labels))
    cid = labels[pick]
    st.dataframe(companies[companies["Company_ID"] == cid],
                 use_container_width=True, hide_index=True)
    for name in ["Contacts", "Projects", "Sales", "Purchase_Orders", "Invoices"]:
        sub = data.table(name)
        st.markdown(f"**{name}**")
        if "Company_ID" in sub.columns:
            sub = sub[sub["Company_ID"] == cid]
        st.dataframe(sub, use_container_width=True, hide_index=True)
        st.caption(f"{len(sub)} row(s) for {cid}")


if page.startswith("1"):
    page_summary()
else:
    page_details()
