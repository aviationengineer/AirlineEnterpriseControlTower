"""
app.py — AeroStrat Analytics
============================
Global Airline Strategic Positioning & Competitive Intelligence Platform.

Four pages:
  1. Global Strategic Positioning Matrix (interactive simulator)
  2. Historical Trajectory & Strategic Shift (2020-2026)
  3. Global Aviation Ranking & Rating Standards Directory
  4. Data Governance & Excel Backend Manager

Backend: airline_strategy_master.xlsx (parametric Excel) processed by
data_engine.py. If the workbook is absent (e.g. Streamlit Cloud, where the
binary xlsx is not committed to git) it is generated on the fly.

All data is ILLUSTRATIVE sample data for portfolio demonstration.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import data_engine as de  # noqa: E402

st.set_page_config(page_title="AeroStrat Analytics", page_icon="✈️",
                   layout="wide", initial_sidebar_state="expanded")

# --------------------------------------------------------------------------- #
# Styling                                                                     #
# --------------------------------------------------------------------------- #
st.markdown("""
<style>
  .stApp {background: #07182e;}
  h1, h2, h3, h4 {color: #eaf2fb !important;}
  p, li, label, .stMarkdown {color: #c7d6ea;}
  .kpi-row {display:flex; gap:12px; flex-wrap:wrap; margin: 8px 0 16px 0;}
  .kpi-card {flex:1 1 160px; background: linear-gradient(160deg,#0d2c50,#0a2140);
             border:1px solid #1d4a7a; border-radius:12px; padding:14px 16px;}
  .kpi-label {font-size:11px; letter-spacing:.12em; text-transform:uppercase;
              color:#7fb2e5;}
  .kpi-value {font-size:28px; font-weight:700; color:#ffffff; line-height:1.15;}
  .kpi-sub {font-size:12px; color:#9db9d9;}
  .std-card {background:#0c2748; border:1px solid #1d4a7a; border-radius:12px;
             padding:16px; height:100%;}
  .std-card h4 {margin:0 0 6px 0;}
  .tag {display:inline-block; background:#123c6b; color:#bcd8f7; border-radius:999px;
        padding:2px 10px; font-size:11px; margin:2px 4px 2px 0;}
  /* Left panel: high-contrast dark navy with bright text */
  section[data-testid="stSidebar"] {background: #0a2242 !important;
             border-right: 1px solid #2a5a94;}
  section[data-testid="stSidebar"] * {color: #f2f7fd !important;}
  section[data-testid="stSidebar"] h1,
  section[data-testid="stSidebar"] h2,
  section[data-testid="stSidebar"] h3 {color: #ffffff !important;}
  section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *,
  section[data-testid="stSidebar"] small {color: #cfe2f7 !important;}
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] .stMarkdown,
  section[data-testid="stSidebar"] p {color: #eaf2fb !important;
             font-weight: 600;}
  section[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stTickBar"] *,
  section[data-testid="stSidebar"] [data-testid="stSlider"] div[data-testid="stThumbValue"] {
             color: #ffffff !important; font-weight: 700;}
  section[data-testid="stSidebar"] button {background: #14509c !important;
             color: #ffffff !important; border: 1px solid #4d8fd1 !important;
             font-weight: 700;}
  section[data-testid="stSidebar"] button:hover {background: #1a63bd !important;}
  section[data-testid="stSidebar"] [data-testid="stAlert"] * {color: #0a2242 !important;}
  section[data-testid="stSidebar"] hr {border-color: #2a5a94 !important;}
</style>
""", unsafe_allow_html=True)

QUADRANT_COLORS = {"Global Titans": "#2ecc71", "Niche Premium Leaders": "#f1c40f",
                   "Volume Discounters": "#3498db", "Stranded / Vulnerable": "#e74c3c"}


def kpi_cards(cards: list[tuple[str, str, str]]) -> None:
    html = "<div class='kpi-row'>" + "".join(
        f"<div class='kpi-card'><div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value'>{value}</div>"
        f"<div class='kpi-sub'>{sub}</div></div>"
        for label, value, sub in cards) + "</div>"
    st.markdown(html, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Data loading (session-cached; hot-reload via uploader on Page 4)            #
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner="Loading airline strategy workbook…")
def load_default() -> de.AeroStratData:
    return de.load_workbook()


def get_data() -> de.AeroStratData:
    if "uploaded_workbook" in st.session_state:
        return st.session_state["uploaded_workbook"]
    return load_default()


try:
    data = get_data()
except de.SchemaError as exc:
    st.error(f"Workbook schema error: {exc}")
    st.stop()

YEARS = sorted(data.kpis["Year"].unique().tolist())
DEFAULT_WEIGHTS = dict(data.parameters.pillar_weights)

# --------------------------------------------------------------------------- #
# Sidebar: navigation + Parameter Sandbox                                     #
# --------------------------------------------------------------------------- #
st.sidebar.title("✈️ AeroStrat Analytics")
st.sidebar.caption("Global Airline Strategic Positioning & "
                   "Competitive Intelligence — illustrative data")
page = st.sidebar.radio("Page", [
    "1 · Strategic Positioning Matrix",
    "2 · Historical Trajectory",
    "3 · Ranking Standards Directory",
    "4 · Data Governance & Excel Manager",
])

st.sidebar.divider()
st.sidebar.subheader("🎛️ Parameter Sandbox")
auto_norm = st.sidebar.toggle("Auto-Normalize Weights", value=True,
                              help="Rescale pillar weights to sum to 100%.")
weights: dict[str, float] = {}
for pillar in de.PILLARS:
    weights[pillar] = st.sidebar.slider(
        pillar, 0.0, 60.0, float(DEFAULT_WEIGHTS.get(pillar, 0.0)), 1.0,
        key=f"w_{pillar}")
total = sum(weights.values())
if abs(total - 100.0) < 0.5:
    st.sidebar.success(f"Total weight: {total:.0f}% ✓")
elif auto_norm:
    st.sidebar.info(f"Total weight: {total:.0f}% — auto-normalized to 100% in scoring.")
else:
    st.sidebar.warning(f"Total weight: {total:.0f}% (target 100%). "
                       "Scoring still normalizes proportionally.")

col_a, col_b = st.sidebar.columns(2)
if col_a.button("Reset to Excel Defaults", use_container_width=True):
    for pillar in de.PILLARS:
        st.session_state[f"w_{pillar}"] = float(DEFAULT_WEIGHTS.get(pillar, 0.0))
    st.rerun()
if col_b.button("Commit to Excel", use_container_width=True):
    try:
        params = de.apply_overrides(data.parameters, {"pillar_weights": weights})
        de.save_parameters_to_excel(params)
        st.sidebar.success("Parameters written to airline_strategy_master.xlsx. "
                           "Note: on Streamlit Cloud this is ephemeral "
                           "(session/container only).")
        load_default.clear()
    except Exception as exc:  # noqa: BLE001 - surface to user
        st.sidebar.error(f"Could not write Excel: {exc}")

overrides = {"pillar_weights": weights}

st.sidebar.divider()
st.sidebar.subheader("💾 Data Excel — Save / Download")
st.sidebar.caption(f"Source: {data.source}")
st.sidebar.download_button(
    "⬇️ Download master Excel (current weights)",
    data=de.master_workbook_bytes(data, overrides),
    file_name="airline_strategy_master.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    help="Save the full master workbook with your current pillar weights. "
         "Edit it offline and re-upload on Page 4 to reload the app.")
st.sidebar.caption("Read-write: download → edit → re-upload on Page 4 "
                   "(Data Governance).")
st.sidebar.divider()
st.sidebar.subheader("📄 PDF Snapshot — All Outputs")
try:
    from pdf_snapshot import build_pdf_snapshot
    st.sidebar.download_button(
        "⬇️ One-click PDF snapshot (all outputs)",
        data=build_pdf_snapshot(data, max(YEARS), overrides),
        file_name="AeroStrat_PDF_Snapshot.pdf",
        mime="application/pdf", use_container_width=True,
        help="KPIs, positioning matrix, leaderboard, pillar scores, "
             "rank trajectory, standards directory and data notes — "
             "one PDF, current weights.")
except Exception as exc:  # noqa: BLE001
    st.sidebar.error(f"PDF snapshot unavailable: {exc}")


# --------------------------------------------------------------------------- #
# Page 1 — Positioning Matrix                                                 #
# --------------------------------------------------------------------------- #
def page_positioning() -> None:
    st.title("Global Strategic Positioning Matrix")
    st.caption("Simulate pillar weights, axes and filters — every chart, "
               "score and rank recalculates live. Illustrative data.")

    c1, c2, c3, c4 = st.columns(4)
    year = c1.selectbox("Target Year", YEARS, index=len(YEARS) - 1)
    axis_options = list(de.AXIS_DEFINITIONS.keys())
    x_axis = c2.selectbox("X-Axis", axis_options, index=0)
    y_axis = c3.selectbox("Y-Axis", axis_options, index=1)
    bubble = c4.selectbox("Bubble Size",
                          ["ASK", "Operating_Margin_%", "Composite_Score",
                           "Destinations_Count", "RPK"])

    f1, f2, f3 = st.columns(3)
    regions = f1.multiselect("Region", sorted(data.master["Region"].unique()))
    alliances = f2.multiselect("Alliance", sorted(data.master["Alliance"].unique()))
    models = f3.multiselect("Business Model",
                            sorted(data.master["Business_Model"].unique()))

    scored = de.score_airlines(data, year, overrides, regions or None,
                               alliances or None, models or None)
    baseline = de.score_airlines(data, year, None, regions or None,
                                 alliances or None, models or None)
    if scored.empty:
        st.warning("No airlines match the current filters. Widen the selection.")
        return

    scored["X_Plot"] = de.axis_values(scored, x_axis)
    scored["Y_Plot"] = de.axis_values(scored, y_axis)
    xt = data.parameters.quadrant_thresholds.get("X_Threshold", 50.0)
    yt = data.parameters.quadrant_thresholds.get("Y_Threshold", 50.0)
    scored["Archetype"] = [de.QUADRANT_LABELS[(x >= xt, y >= yt)]
                           for x, y in zip(scored["X_Plot"], scored["Y_Plot"])]

    leader = scored.iloc[0]
    kpi_cards([
        ("Airlines in scope", f"{len(scored)}", f"Year {year}"),
        ("Composite leader", leader["IATA_Code"],
         f"{leader['Airline_Name']} · {leader['Composite_Score']:.1f}"),
        ("Median composite", f"{scored['Composite_Score'].median():.1f}",
         "0-100 strategic index"),
        ("Global Titans", f"{(scored['Archetype'] == 'Global Titans').sum()}",
         "top-right quadrant"),
    ])

    # Quadrant bubble chart -------------------------------------------------- #
    size = scored[bubble].astype(float).clip(lower=0.1)
    fig = px.scatter(
        scored, x="X_Plot", y="Y_Plot", size=size, color="Archetype",
        color_discrete_map=QUADRANT_COLORS, text="IATA_Code",
        hover_name="Airline_Name",
        hover_data={"Composite_Score": ":.1f", "Region": True,
                    "Business_Model": True, "X_Plot": ":.1f", "Y_Plot": ":.1f"},
        size_max=42, template="plotly_dark",
        labels={"X_Plot": x_axis, "Y_Plot": y_axis})
    fig.add_vline(x=xt, line_dash="dash", line_color="#7fb2e5")
    fig.add_hline(y=yt, line_dash="dash", line_color="#7fb2e5")
    for (xpos, ypos, label) in [(97, 97, "GLOBAL TITANS"),
                                (3, 97, "NICHE PREMIUM LEADERS"),
                                (97, 3, "VOLUME DISCOUNTERS"),
                                (3, 3, "STRANDED / VULNERABLE")]:
        fig.add_annotation(x=xpos, y=ypos, text=label, showarrow=False,
                           font=dict(size=11, color="#7fb2e5"),
                           xanchor="right" if xpos > 50 else "left")
    fig.update_traces(textposition="top center")
    fig.update_layout(height=560, xaxis_range=[0, 100], yaxis_range=[0, 100],
                      legend_title="Strategic archetype")
    st.plotly_chart(fig, use_container_width=True)

    # Leaderboard ------------------------------------------------------------ #
    st.subheader("Dynamic Leaderboard")
    history = de.score_all_years(data, overrides)
    spark = (history.groupby("IATA_Code")["Composite_Score"]
             .apply(list).rename("Trend_2020_2026"))
    base_rank = baseline.set_index("IATA_Code")["Rank"]
    board = scored.copy()
    board["Rank_Delta_vs_Excel"] = board.apply(
        lambda r: int(base_rank.get(r["IATA_Code"], r["Rank"]) - r["Rank"]), axis=1)
    board = board.join(spark, on="IATA_Code")
    st.dataframe(
        board[["Rank", "IATA_Code", "Airline_Name", "Region", "Alliance",
               "Business_Model", "Composite_Score", "Rank_Delta_vs_Excel",
               "Archetype", "Trend_2020_2026"]],
        use_container_width=True, hide_index=True,
        column_config={
            "Composite_Score": st.column_config.ProgressColumn(
                "Composite (0-100)", min_value=0, max_value=100, format="%.1f"),
            "Rank_Delta_vs_Excel": st.column_config.NumberColumn(
                "Rank Δ vs Excel weights", format="%+d"),
            "Trend_2020_2026": st.column_config.LineChartColumn(
                "Composite trend 2020-2026", y_min=0, y_max=100),
        })

    # Radar head-to-head ----------------------------------------------------- #
    st.subheader("Airline Head-to-Head — Pillar Radar")
    picks = st.multiselect("Select 2-4 airlines",
                           scored["Airline_Name"].tolist(),
                           default=scored["Airline_Name"].head(3).tolist(),
                           max_selections=4)
    if len(picks) < 2:
        st.info("Select at least two airlines to compare.")
        return
    radar = go.Figure()
    for name in picks:
        row = scored[scored["Airline_Name"] == name].iloc[0]
        vals = [row[p] for p in de.PILLARS]
        radar.add_trace(go.Scatterpolar(
            r=vals + vals[:1], theta=de.PILLARS + de.PILLARS[:1],
            fill="toself", name=f"{name} ({row['IATA_Code']})"))
    radar.update_layout(template="plotly_dark", height=520,
                        polar=dict(radialaxis=dict(range=[0, 100])))
    st.plotly_chart(radar, use_container_width=True)


# --------------------------------------------------------------------------- #
# Page 2 — Historical Trajectory                                              #
# --------------------------------------------------------------------------- #
def page_trajectory() -> None:
    st.title("Historical Trajectory & Strategic Shift")
    st.caption("2020-2026: pandemic shock, recovery, consolidation and fleet "
               "modernization. Illustrative data.")
    history = de.score_all_years(data, overrides)
    if history.empty:
        st.warning("No scored history available.")
        return

    st.subheader("Animated Motion — Strategic Quadrants by Year")
    fig = px.scatter(
        history, x="X_Coord", y="Y_Coord", animation_frame="Year",
        size=history["ASK"].clip(lower=1), color="Quadrant",
        color_discrete_map=QUADRANT_COLORS, text="IATA_Code",
        hover_name="Airline_Name", size_max=40, template="plotly_dark",
        labels={"X_Coord": "Cost & Operational Efficiency",
                "Y_Coord": "Revenue Yield & Brand Premium"})
    fig.add_vline(x=50, line_dash="dash", line_color="#7fb2e5")
    fig.add_hline(y=50, line_dash="dash", line_color="#7fb2e5")
    fig.update_layout(height=560, xaxis_range=[0, 100], yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    names = sorted(history["Airline_Name"].unique())
    picks = c1.multiselect("Trajectory airlines", names,
                           default=[n for n in ("Qatar Airways", "Ryanair",
                                                "Delta Air Lines") if n in names])
    y1, y2 = c2.select_slider("Year window", options=YEARS,
                              value=(YEARS[0], YEARS[-1]))

    st.subheader("Strategic Trajectory Vectors")
    vec = go.Figure()
    for name in picks:
        sub = history[(history["Airline_Name"] == name)
                      & history["Year"].between(y1, y2)].sort_values("Year")
        if len(sub) < 2:
            continue
        vec.add_trace(go.Scatter(
            x=sub["X_Coord"], y=sub["Y_Coord"], mode="lines+markers",
            name=name, text=sub["Year"]))
        vec.add_annotation(
            x=sub.iloc[-1]["X_Coord"], y=sub.iloc[-1]["Y_Coord"],
            ax=sub.iloc[-2]["X_Coord"], ay=sub.iloc[-2]["Y_Coord"],
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=2, arrowsize=1.4)
    vec.add_vline(x=50, line_dash="dash", line_color="#7fb2e5")
    vec.add_hline(y=50, line_dash="dash", line_color="#7fb2e5")
    vec.update_layout(template="plotly_dark", height=500,
                      xaxis_range=[0, 100], yaxis_range=[0, 100],
                      xaxis_title="Cost & Operational Efficiency",
                      yaxis_title="Revenue Yield & Brand Premium")
    st.plotly_chart(vec, use_container_width=True)

    st.subheader("Bump Chart — Composite Rank Over Time")
    bump_src = history[history["Airline_Name"].isin(picks)] if picks else history
    bump = px.line(bump_src, x="Year", y="Rank", color="Airline_Name",
                   markers=True, template="plotly_dark")
    bump.update_yaxes(autorange="reversed", dtick=1, title="Rank (1 = best)")
    bump.update_layout(height=460)
    st.plotly_chart(bump, use_container_width=True)

    st.subheader(f"YoY Variance — Biggest Movers {y1} → {y2}")
    a = history[history["Year"] == y1].set_index("IATA_Code")
    b = history[history["Year"] == y2].set_index("IATA_Code")
    common = a.index.intersection(b.index)
    if len(common) == 0:
        st.info("No overlapping airlines for the selected years.")
        return
    delta = pd.DataFrame({
        "Airline": b.loc[common, "Airline_Name"],
        "Composite Δ": b.loc[common, "Composite_Score"] - a.loc[common, "Composite_Score"],
        "Rank Δ": a.loc[common, "Rank"] - b.loc[common, "Rank"],
    })
    for pillar in de.PILLARS:
        delta[f"{pillar} Δ"] = b.loc[common, pillar] - a.loc[common, pillar]
    delta["Top driver pillar"] = delta[[f"{p} Δ" for p in de.PILLARS]].idxmax(axis=1) \
        .str.replace(" Δ", "", regex=False)
    delta = delta.sort_values("Composite Δ", ascending=False)
    st.dataframe(delta.style.format({c: "{:+.1f}" for c in delta.columns
                                     if c.endswith("Δ")}),
                 use_container_width=True)


# --------------------------------------------------------------------------- #
# Page 3 — Ranking Standards Directory                                        #
# --------------------------------------------------------------------------- #
FOCUS_MAP = {  # Excel Primary_Focus -> filter label used in the spec
    "Service & Product": "Service & Product",
    "Operational Punctuality": "Operational Punctuality",
    "Safety & Compliance": "Safety & Compliance",
    "Network Connectivity": "Network Connectivity",
}
METHOD_MAP = {"Audit": "Audited", "Passenger Vote": "Crowd-Sourced",
              "Operational Telemetry": "Objective Telemetry"}
KPI_MAP = {
    "Skytrax": "Customer Experience & Brand pillar (NPS_Score)",
    "APEX": "Customer Experience & Brand pillar (NPS_Score, Yield)",
    "Cirium": "Operational Reliability pillar (OTP_%)",
    "OAG": "Network & Hub Connectivity pillar (Hub_Connectivity_Index)",
    "AirlineRatings": "Fleet & Sustainability (Fleet_Avg_Age_Yrs) + brand",
    "IATA": "Governance baseline — not scored; safety gate for peer inclusion",
    "JACDEC": "Safety context — not scored in the composite",
}


def page_standards() -> None:
    st.title("Global Aviation Ranking & Rating Standards Directory")
    st.caption("How the industry benchmarks airlines — and how each framework "
               "maps back to the KPIs in this model.")
    std = data.standards.copy()
    std["Focus_Label"] = std["Primary_Focus"].map(FOCUS_MAP).fillna(std["Primary_Focus"])
    std["Method_Label"] = std["Methodology_Type"].map(METHOD_MAP).fillna(
        std["Methodology_Type"])

    c1, c2 = st.columns(2)
    focus = c1.multiselect("Evaluation Focus", sorted(std["Focus_Label"].unique()))
    method = c2.multiselect("Methodology", sorted(std["Method_Label"].unique()))
    view = std
    if focus:
        view = view[view["Focus_Label"].isin(focus)]
    if method:
        view = view[view["Method_Label"].isin(method)]
    if view.empty:
        st.warning("No standards match the current filters.")
        return

    kpi_cards([("Frameworks shown", f"{len(view)}", "of "
                f"{len(std)} in directory"),
               ("Audited", f"{(view['Method_Label'] == 'Audited').sum()}", "expert/audit based"),
               ("Crowd-sourced", f"{(view['Method_Label'] == 'Crowd-Sourced').sum()}",
                "passenger vote"),
               ("Objective telemetry",
                f"{(view['Method_Label'] == 'Objective Telemetry').sum()}",
                "operational data")])

    cols = st.columns(2)
    for i, (_, r) in enumerate(view.iterrows()):
        mapped = next((v for k, v in KPI_MAP.items()
                       if k.lower() in r["Standard_Name"].lower()
                       or k.lower() in r["Issuing_Body"].lower()), "—")
        with cols[i % 2]:
            st.markdown(f"""
            <div class='std-card'>
              <h4>{r['Standard_Name']}</h4>
              <span class='tag'>{r['Issuing_Body']}</span>
              <span class='tag'>{r['Focus_Label']}</span>
              <span class='tag'>{r['Method_Label']}</span>
              <span class='tag'>{r['Update_Frequency']}</span>
              <p><b>Key metrics:</b> {r['Key_Metrics']}</p>
              <p><b>Biases / limitations:</b> {r['Strategic_Limitations']}</p>
              <p><b>Maps to this model:</b> {mapped}</p>
            </div><br>""", unsafe_allow_html=True)

    st.subheader("Comparison Matrix")
    st.dataframe(view[["Standard_Name", "Issuing_Body", "Primary_Focus",
                       "Methodology_Type", "Update_Frequency", "Key_Metrics",
                       "Strategic_Limitations"]],
                 use_container_width=True, hide_index=True)


# --------------------------------------------------------------------------- #
# Page 4 — Data Governance & Excel Manager                                    #
# --------------------------------------------------------------------------- #
def page_governance() -> None:
    st.title("Data Governance & Excel Backend Manager")
    st.caption(f"Source: {data.source} · Illustrative data — not audited "
               "airline results.")

    kpi_cards([("Airlines", f"{len(data.master)}", "Airline_Master rows"),
               ("KPI panel rows", f"{len(data.kpis)}",
                f"{data.kpis['Year'].min()}-{data.kpis['Year'].max()}"),
               ("Ranking standards", f"{len(data.standards)}", "directory entries"),
               ("Pillar weight total",
                f"{sum(data.parameters.pillar_weights.values()):.0f}%",
                "Excel defaults")])

    st.subheader("Raw Excel Tabs")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Parameters_Weights", "Airline_Master", "Historical_KPIs",
         "Global_Ranking_Standards"])
    with tab1:
        st.dataframe(pd.DataFrame(
            [{"Pillar": k, "Weight_%": v}
             for k, v in data.parameters.pillar_weights.items()]),
            use_container_width=True, hide_index=True)
        sub_rows = [{"Pillar": p, "KPI_Metric": m, "Sub_Weight_%": c["weight"],
                     "Norm_Min": c["min"], "Norm_Max": c["max"],
                     "Lower_Is_Better": c["lower_is_better"]}
                    for p, ms in data.parameters.sub_metrics.items()
                    for m, c in ms.items()]
        st.dataframe(pd.DataFrame(sub_rows), use_container_width=True,
                     hide_index=True)
        st.write("Quadrant thresholds:", data.parameters.quadrant_thresholds)
    with tab2:
        st.dataframe(data.master, use_container_width=True, hide_index=True)
    with tab3:
        st.dataframe(data.kpis, use_container_width=True, hide_index=True)
    with tab4:
        st.dataframe(data.standards, use_container_width=True, hide_index=True)

    st.subheader("Data Quality & Completeness Audit")
    dq = de.data_quality_report(data)
    st.dataframe(dq, use_container_width=True, hide_index=True,
                 column_config={"Completeness_%": st.column_config.ProgressColumn(
                     "Completeness", min_value=0, max_value=100, format="%.1f%%")})

    st.subheader("Master Data Excel — Save / Download")
    st.caption(f"Backend source: {data.source}. The committed master copy "
               "lives in the repo under AeroStrat_Analytics/data/*.csv; "
               "download it here as Excel, edit, and re-upload below.")
    st.download_button(
        "⬇️ Download airline_strategy_master.xlsx (current weights)",
        data=de.master_workbook_bytes(data, overrides),
        file_name="airline_strategy_master.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.subheader("Executive Export")
    year = st.selectbox("Export year", YEARS, index=len(YEARS) - 1)
    st.download_button(
        "⬇️ Download AeroStrat_Executive_Export.xlsx",
        data=de.export_report(data, year, overrides),
        file_name="AeroStrat_Executive_Export.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.subheader("Hot-Reload an Updated Workbook")
    uploaded = st.file_uploader("Upload airline_strategy_master.xlsx",
                                type=["xlsx"])
    if uploaded is not None:
        try:
            st.session_state["uploaded_workbook"] = de.load_workbook(
                uploaded.getvalue())
            st.success("Workbook loaded — the whole app now uses your file. "
                       "Reload the page to refresh all views.")
        except de.SchemaError as exc:
            st.error(f"Schema validation failed: {exc}")
    if "uploaded_workbook" in st.session_state and st.button(
            "Revert to bundled workbook"):
        del st.session_state["uploaded_workbook"]
        st.rerun()


PAGES = {"1 · Strategic Positioning Matrix": page_positioning,
         "2 · Historical Trajectory": page_trajectory,
         "3 · Ranking Standards Directory": page_standards,
         "4 · Data Governance & Excel Manager": page_governance}
PAGES[page]()
