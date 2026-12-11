"""StratFlow EPMO — Intake, Governance & Delivery Platform (Streamlit).

Golden Diamond collaboration: Finance · EPMO · Data & Analytics ·
Enabling Units. 3 Pillars of CI&T: Unlock Potential · Increase
Profitability · Achieve Excellence. Roadmap: Day 90 framework →
Day 180 compliance & capability → Year 2 end state.
Demo logins: username == password (admin/manager/sponsor/lead/specialist).
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from auth import ALL_SCREENS, AuthService
from departments import DEPARTMENT_NAMES, DEPARTMENTS, taxonomy_rows
from export import excel_bytes, opportunity_summary, portfolio_totals
from finance import FinanceEngine
from models import (DMAIC_PHASES, WASTES, Belt, BenefitCase, Charter,
                    Methodology, Project, RaidItem, Sipoc, Stage, Task)
from scoring import LABELS, ScoringEngine
from store import PortfolioStore

st.set_page_config(page_title="StratFlow EPMO", page_icon="💎",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
  .stApp {background:#0b1b33;}
  h1,h2,h3,h4 {color:#ffffff !important;}
  p,li,label,.stMarkdown,.stCaption,[data-testid="stCaptionContainer"],
  [data-testid="stWidgetLabel"] p,[data-testid="stMarkdownContainer"] p,
  [data-testid="stMetricLabel"],[data-testid="stMetricValue"],
  [data-testid="stExpander"] summary,[data-testid="stExpander"] p,
  [data-testid="stTabs"] button,[data-testid="stRadio"] label,
  [data-testid="stCheckbox"] label {color:#eef5ff !important;}
  [data-testid="stCaptionContainer"] {opacity:.92;}
  /* inputs / selects / text areas: light field, dark text */
  input,textarea,[data-baseweb="select"] > div,[data-baseweb="input"],
  [data-testid="stNumberInput"] input,[data-testid="stTextInput"] input,
  [data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input {
    background:#f2f7fd !important;color:#081426 !important;
    border-color:#7fb0e0 !important;font-weight:600;}
  [data-baseweb="select"] * {color:#081426 !important;}
  [data-baseweb="popover"] * {color:#081426 !important;}
  /* main-area buttons */
  .stButton button,.stDownloadButton button,.stFormSubmitButton button {
    background:#14509c !important;color:#ffffff !important;
    border:1px solid #7fb0e0 !important;font-weight:700;}
  .stButton button:hover,.stDownloadButton button:hover {
    background:#1c66c4 !important;}
  /* tables */
  [data-testid="stDataFrame"],[data-testid="stTable"] {
    background:#102a4d !important;border:1px solid #2a5a94;border-radius:8px;}
  [data-testid="stTable"] th,[data-testid="stTable"] td {
    color:#eef5ff !important;border-color:#2a5a94 !important;}
  [data-testid="stTable"] th {background:#14509c !important;color:#fff !important;}
  /* alerts keep dark text on pale */
  [data-testid="stAlert"] * {color:#081426 !important;}
  hr {border-color:#2a5a94 !important;}
  code {background:#14509c !important;color:#ffffff !important;
    border:1px solid #7fb0e0;}
  [data-testid="stExpander"] {background:#102a4d !important;
    border:1px solid #2a5a94 !important;border-radius:8px;}
  [data-testid="stExpander"] summary,
  [data-testid="stExpander"] summary p,
  [data-testid="stExpander"] summary span {color:#ffffff !important;
    font-weight:700;}
  section[data-testid="stSidebar"] {background:#081426 !important;
    border-right:1px solid #c9a227;}
  section[data-testid="stSidebar"] * {color:#f2f7fd !important;}
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] p {font-weight:600;}
  section[data-testid="stSidebar"] button {background:#14509c !important;
    color:#fff !important;border:1px solid #4d8fd1 !important;font-weight:700;}
  section[data-testid="stSidebar"] [data-testid="stAlert"] * {color:#081426 !important;}
  .kpi-row{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 16px}
  .kpi{flex:1 1 170px;background:linear-gradient(160deg,#12325c,#0d2444);
    border:1px solid #c9a227;border-radius:12px;padding:14px 16px}
  .kpi-l{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#e8c96a}
  .kpi-v{font-size:26px;font-weight:800;color:#fff;line-height:1.15}
  .kpi-s{font-size:12px;color:#b9cee6}
  .chev{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
  .chev span{padding:8px 14px;border-radius:999px;background:#12325c;
    color:#b9cee6;font-weight:700;border:1px solid #2a5a94}
  .chev span.on{background:#c9a227;color:#081426;border-color:#c9a227}
</style>""", unsafe_allow_html=True)

FIN = FinanceEngine()
BUS = DEPARTMENT_NAMES  # Qatar Airways departments (see departments.py)
CATEGORIES = ["Lean Six Sigma", "AI Adoption", "LSS Training"]


def plotly_chart(fig, **kw):
    """Render Plotly with high-contrast white text on the dark background."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff", size=13),
        title_font=dict(color="#ffffff", size=15),
        legend=dict(font=dict(color="#ffffff", size=12),
                    title_font=dict(color="#ffffff", size=12)))
    fig.update_xaxes(tickfont=dict(color="#ffffff"), title_font=dict(color="#ffffff"),
                     gridcolor="#2a5a94", linecolor="#7fb0e0")
    fig.update_yaxes(tickfont=dict(color="#ffffff"), title_font=dict(color="#ffffff"),
                     gridcolor="#2a5a94", linecolor="#7fb0e0")
    st.plotly_chart(fig, **kw)


def store() -> PortfolioStore:
    if "store" not in st.session_state:
        st.session_state["store"] = PortfolioStore()
    return st.session_state["store"]


def money(v: float) -> str:
    if abs(v) >= 1_000_000:
        return f"${v/1_000_000:,.2f}M"
    if abs(v) >= 1_000:
        return f"${v/1_000:,.0f}k"
    return f"${v:,.0f}"


def kpi_cards(cards: list[tuple[str, str, str]]) -> None:
    html = '<div class="kpi-row">' + "".join(
        f'<div class="kpi"><div class="kpi-l">{l}</div>'
        f'<div class="kpi-v">{v}</div><div class="kpi-s">{s}</div></div>'
        for l, v, s in cards) + "</div>"
    st.markdown(html, unsafe_allow_html=True)


def project_picker(label: str, projects: list[Project],
                   key: str) -> Project | None:
    if not projects:
        st.info("No projects available.")
        return None
    ids = [p.project_id for p in projects]
    chosen = st.selectbox(label, ids, key=key,
                          format_func=lambda i: f"{i} — "
                          f"{next(p.title for p in projects if p.project_id==i)}")
    return next(p for p in projects if p.project_id == chosen)


# --------------------------------------------------------------------------- #
# Login
# --------------------------------------------------------------------------- #
def login_page() -> None:
    st.title("💎 StratFlow EPMO")
    st.caption("Enterprise Portfolio Management Office — Intake, Governance "
               "& Delivery · Golden Diamond: Finance · EPMO · Data & "
               "Analytics · Enabling Units")
    st.markdown("**3 Pillars of CI&T:** Unlock Potential · Increase "
                "Profitability · Achieve Excellence — through simpler, "
                "smarter, agile workflows.")
    col, demo = st.columns([1, 1])
    with col:
        st.subheader("Sign in")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Sign in", type="primary", use_container_width=True):
            user = AuthService.authenticate(username, password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error("Invalid username or password.")
    with demo:
        st.subheader("Demo accounts (username = password)")
        st.dataframe(pd.DataFrame(
            AuthService.demo_credentials(),
            columns=["Username", "Password", "Role"]),
            use_container_width=True, hide_index=True)
        st.caption("Roadmap: Day 90 establish framework → Day 180 compliance "
                   "& capability → Year 2 end state. Six Sigma workforce: "
                   "Yellow (basic) · Green (intermediate) · Black (advanced).")


# --------------------------------------------------------------------------- #
# 1 · Portfolio Registry & Executive Dashboard
# --------------------------------------------------------------------------- #
def page_dashboard(user) -> None:
    s = store()
    st.title("Portfolio Registry & Executive Dashboard")
    st.caption("Phase 1 Preparation & Vision Alignment → Phase 2 "
               "Operationalization & Change Management → Phase 3 Full "
               "Enterprise Integration.")
    k = s.kpis()
    kpi_cards([
        ("Active Portfolio Value (3-yr net)", money(k["active_value"]),
         f"{k['approved_count']} approved / active projects"),
        ("Approved Projects", str(k["approved_count"]),
         f"of {k['total_projects']} registered"),
        ("Pending Stage-Gate Approvals", str(k["pending_approvals"]),
         "Submitted + evaluation + sponsor sign-off"),
        ("Average Expected ROI", f"{k['avg_roi_pct']:.0f}%",
         "3-year, across portfolio"),
        ("Realized vs Projected", money(k["realized"]),
         f"realized to date vs {money(k['projected_active_3yr'])} "
         "projected active (3-yr net)"),
    ])

    projects = s.all()
    totals = portfolio_totals(projects)
    st.subheader("Opportunity Summary (illustrative estimates)")
    kpi_cards([
        ("Total Estimated Opportunity / yr", money(totals["annual_opportunity"]),
         f"{totals['total_projects']} projects · {totals['departments_covered']} departments"),
        ("3-Yr Net Benefit (est.)", money(totals["net_3yr"]), "after costs, NPV in Excel export"),
        ("AI Adoption Projects", str(totals["ai_projects"]), "across departments"),
        ("Lean Six Sigma Projects", str(totals["lss_projects"]), "DMAIC/DMADV/Kaizen/Lean"),
        ("LSS Belt Training", str(totals["training_projects"]),
         "Yellow · Green · Black · Master Black Belt"),
    ])
    summary = pd.DataFrame(opportunity_summary(projects))
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(summary.sort_values("Est. Annual Opportunity ($)"),
                     x="Est. Annual Opportunity ($)", y="Department",
                     orientation="h", title="Estimated annual opportunity by department ($)")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", font_color="#d7e5f5",
                          height=560)
        plotly_chart(fig, use_container_width=True)
    with c2:
        split = pd.DataFrame([
            {"Category": "AI Adoption", "Projects": totals["ai_projects"]},
            {"Category": "Lean Six Sigma", "Projects": totals["lss_projects"]},
            {"Category": "LSS Training", "Projects": totals["training_projects"]}])
        fig = px.pie(split, names="Category", values="Projects",
                     title="Portfolio split — AI vs LSS vs Belt Training")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", font_color="#d7e5f5")
        plotly_chart(fig, use_container_width=True)
        st.dataframe(summary, use_container_width=True, hide_index=True)
    with st.expander("🏢 Qatar Airways Departments & Sub-Departments "
                     f"({len(DEPARTMENTS)} departments)"):
        st.dataframe(pd.DataFrame(taxonomy_rows()),
                     use_container_width=True, hide_index=True)
    try:
        st.download_button(
            "⬇️ Download Excel — EPMO Project Registry "
            "(registry + departments + opportunities)",
            data=excel_bytes(projects),
            file_name="EPMO_Project_Registry.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as exc:  # noqa: BLE001
        st.error(f"Excel export unavailable: {exc}")

    f1, f2, f3, f4, f5 = st.columns(5)
    bu = f1.selectbox("Department / Business Unit", ["All"] + sorted(
        {p.charter.department or p.charter.business_unit for p in projects}))
    meth = f2.selectbox("Methodology", ["All"] +
                        [m.value for m in Methodology])
    stage = f3.selectbox("Stage Gate Status", ["All"] +
                         [x.value for x in Stage])
    tier = f4.selectbox("Priority Tier", ["All"] + sorted(
        {p.evaluation.tier for p in projects}))
    query = f5.text_input("Search title / ID")

    rows = []
    for p in projects:
        m = FIN.metrics(p.benefits)
        rows.append({
            "Project ID": p.project_id, "Project Title": p.title,
            "Category": p.charter.category,
            "Business Unit": p.charter.department or p.charter.business_unit,
            "Sub-Department": p.charter.sub_department,
            "Methodology": p.charter.methodology,
            "Belt Lead": p.charter.belt_lead,
            "Projected Net Benefit ($)": round(m.net_benefit_3yr),
            "Strategic Score": p.evaluation.composite_score or None,
            "Tier": p.evaluation.tier, "Current Stage": p.stage,
            "Sponsor Sign-off": p.signoff.status_label,
            "Effort": p.effort_score, "Impact": p.impact_score})
    df = pd.DataFrame(rows)
    view = df.copy()
    if bu != "All":
        view = view[view["Business Unit"] == bu]
    if meth != "All":
        view = view[view["Methodology"] == meth]
    if stage != "All":
        view = view[view["Current Stage"] == stage]
    if tier != "All":
        view = view[view["Tier"] == tier]
    if query:
        view = view[view["Project Title"].str.contains(query, case=False) |
                    view["Project ID"].str.contains(query, case=False)]
    st.subheader(f"Master Project Registry ({len(view)} shown)")
    st.dataframe(view.drop(columns=["Effort", "Impact"]),
                 use_container_width=True, hide_index=True)
    st.caption("Quick actions: use the sidebar screens — Evaluate (4), "
               "Sponsor sign-off (5), Manage execution (6) — and pick the "
               "Project ID there.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Effort vs Impact (Value–Complexity) Matrix")
        if not view.empty:
            fig = px.scatter(view, x="Effort", y="Impact",
                             size=view["Projected Net Benefit ($)"].clip(lower=1),
                             color="Current Stage", text="Project ID",
                             hover_name="Project Title")
            fig.add_vline(x=3, line_dash="dash")
            fig.add_hline(y=3, line_dash="dash")
            fig.update_layout(xaxis=dict(range=[0.5, 5.5], title="Effort →"),
                              yaxis=dict(range=[0.5, 5.5], title="Impact →"),
                              paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#d7e5f5")
            plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("Stage-Gate Funnel (count · $ value)")
        order = [Stage.DRAFT.value, Stage.SUBMITTED.value,
                 Stage.UNDER_EVALUATION.value, Stage.PENDING_SPONSOR.value,
                 Stage.APPROVED.value]
        counts, values = [], []
        for stg in order:
            sel = df[df["Current Stage"] == stg]
            counts.append(len(sel))
            values.append(sel["Projected Net Benefit ($)"].sum())
        fig = go.Figure(go.Funnel(
            y=order, x=counts,
            text=[f"{c} · {money(v)}" for c, v in zip(counts, values)],
            textposition="inside"))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#d7e5f5")
        plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# 2 · LSS Intake wizard
# --------------------------------------------------------------------------- #
def page_intake(user) -> None:
    s = store()
    st.title("Lean Six Sigma Project Intake")
    st.caption("Multi-step wizard — complete A → B → C, then save. New "
               "projects appear immediately in the Portfolio Registry.")
    step = st.radio("Wizard step", ["A · Charter & Metadata",
                                    "B · Problem, Goal & SIPOC",
                                    "C · Baseline Metrics & 8 Wastes"],
                    horizontal=True)
    d = st.session_state.setdefault("intake", {})

    if step.startswith("A"):
        d["title"] = st.text_input("Project Title", d.get("title", ""))
        c1, c2 = st.columns(2)
        d["requestor"] = c1.text_input("Requestor Name",
                                       d.get("requestor", user.username))
        d["business_unit"] = c2.selectbox(
            "Qatar Airways Department", BUS,
            index=BUS.index(d["business_unit"]) if d.get("business_unit") in BUS else 0)
        subs = DEPARTMENTS.get(d["business_unit"], [])
        d["sub_department"] = c1.selectbox(
            "Sub-Department", subs,
            index=subs.index(d["sub_department"])
            if d.get("sub_department") in subs else 0)
        d["category"] = c2.selectbox(
            "Project Category", CATEGORIES,
            index=CATEGORIES.index(d["category"])
            if d.get("category") in CATEGORIES else 0)
        d["sponsor"] = c1.text_input("Project Sponsor", d.get("sponsor", ""))
        d["process_owner"] = c2.text_input("Process Owner",
                                           d.get("process_owner", ""))
        d["start_date"] = str(c1.date_input("Target Start Date", date(2027, 1, 15)))
        d["end_date"] = str(c2.date_input("Target End Date", date(2027, 6, 30)))
        d["methodology"] = c1.selectbox(
            "Methodology", [m.value for m in Methodology],
            help="DMAIC improve · DMADV design · Kaizen rapid · Lean waste · Hybrid Agile")
        d["belt_required"] = c2.selectbox(
            "Belt Certification Required", [b.value for b in Belt],
            help="Yellow basic · Green intermediate · Black advanced")
        d["belt_lead"] = st.text_input("Belt Lead (name)",
                                       d.get("belt_lead", ""))
    elif step.startswith("B"):
        d["problem"] = st.text_area(
            "Problem Statement — what is wrong, where/when, measurable magnitude?",
            d.get("problem", ""), height=90)
        d["goal"] = st.text_area("Goal Statement (SMART target)",
                                 d.get("goal", ""), height=70)
        c1, c2 = st.columns(2)
        d["in_scope"] = c1.text_area("In-Scope", d.get("in_scope", ""))
        d["out_scope"] = c2.text_area("Out-of-Scope", d.get("out_scope", ""))
        st.subheader("SIPOC Builder")
        cols = st.columns(5)
        for col, name in zip(cols, ["Suppliers", "Inputs", "Process",
                                    "Outputs", "Customers"]):
            d[f"sipoc_{name}"] = col.text_area(name, d.get(f"sipoc_{name}", ""),
                                               height=110)
    else:
        d["ctq"] = st.text_input("Primary Metric / CTQ (Critical to Quality)",
                                 d.get("ctq", ""))
        c1, c2, c3, c4 = st.columns(4)
        d["dpmo"] = c1.number_input("Baseline Defect Rate / DPMO", 0.0,
                                    value=float(d.get("dpmo", 0)))
        d["sigma"] = c2.slider("Current Sigma Level", 1.0, 6.0,
                               float(d.get("sigma", 3.0)), 0.1)
        d["cycle"] = c3.number_input("Cycle / Lead Time (days)", 0.0,
                                     value=float(d.get("cycle", 0)))
        d["capacity"] = c4.text_input("Process Capacity",
                                      d.get("capacity", ""))
        st.subheader("8 Wastes (DOWNTIME) Checklist")
        wastes = {}
        for w in WASTES:
            c1, c2 = st.columns([1, 3])
            if c1.checkbox(w, key=f"waste_{w}"):
                wastes[w] = c2.text_input(f"{w} impact note",
                                          key=f"waste_note_{w}")
        d["wastes"] = wastes
        c1, c2 = st.columns(2)
        d["effort"] = c1.slider("Effort / complexity (1–5)", 1.0, 5.0,
                                float(d.get("effort", 3.0)), 0.5)
        d["impact"] = c2.slider("Impact (1–5)", 1.0, 5.0,
                                float(d.get("impact", 3.0)), 0.5)

    st.divider()
    save_as = st.radio("Save as", [Stage.DRAFT.value, Stage.SUBMITTED.value],
                       horizontal=True)
    if st.button("💾 Save project to Portfolio Registry", type="primary"):
        if not d.get("title", "").strip():
            st.error("Project Title is required (Step A).")
            return
        p = Project(stage=save_as,
                    effort_score=float(d.get("effort", 3.0)),
                    impact_score=float(d.get("impact", 3.0)))
        p.charter = Charter(
            title=d["title"], requestor=d.get("requestor", user.username),
            business_unit=d.get("business_unit", BUS[0]),
            department=d.get("business_unit", BUS[0]),
            sub_department=d.get("sub_department", ""),
            category=d.get("category", "Lean Six Sigma"),
            sponsor=d.get("sponsor", ""), process_owner=d.get("process_owner", ""),
            start_date=d.get("start_date", ""), end_date=d.get("end_date", ""),
            methodology=d.get("methodology", Methodology.DMAIC.value),
            belt_required=d.get("belt_required", Belt.GREEN.value),
            belt_lead=d.get("belt_lead", ""),
            problem_statement=d.get("problem", ""),
            goal_statement=d.get("goal", ""),
            in_scope=d.get("in_scope", ""), out_of_scope=d.get("out_scope", ""),
            sipoc=Sipoc(d.get("sipoc_Suppliers", ""), d.get("sipoc_Inputs", ""),
                        d.get("sipoc_Process", ""), d.get("sipoc_Outputs", ""),
                        d.get("sipoc_Customers", "")),
            ctq=d.get("ctq", ""), baseline_dpmo=float(d.get("dpmo", 0)),
            sigma_level=float(d.get("sigma", 3.0)),
            cycle_time_days=float(d.get("cycle", 0)),
            process_capacity=d.get("capacity", ""),
            wastes=d.get("wastes", {}))
        s.add(p, user.username)
        st.session_state["intake"] = {}
        st.success(f"Saved {p.project_id} — {p.title} ({p.stage}). "
                   "Add its business case on Screen 3.")


# --------------------------------------------------------------------------- #
# 3 · Benefit & Business Case
# --------------------------------------------------------------------------- #
def page_benefits(user) -> None:
    s = store()
    st.title("Benefit Intake & Financial Business Case")
    p = project_picker("Project", s.all(), "benefit_project")
    if not p:
        return
    b = p.benefits
    st.subheader("Hard Financial Benefits (annual $)")
    c1, c2 = st.columns(2)
    cost_reduction = c1.number_input("Direct Cost Reduction / OpEx Savings",
                                     0.0, value=float(b.cost_reduction), step=1000.0)
    cost_avoidance = c2.number_input("Cost Avoidance", 0.0,
                                     value=float(b.cost_avoidance), step=1000.0)
    revenue = c1.number_input("Revenue Uplift", 0.0,
                              value=float(b.revenue_uplift), step=1000.0)
    wc = c2.number_input("Working Capital / Inventory Reduction (one-off Y1)",
                         0.0, value=float(b.working_capital), step=1000.0)
    impl = c1.number_input("Implementation / CapEx Cost (one-off)", 0.0,
                           value=float(b.implementation_cost), step=1000.0)
    maint = c2.number_input("Ongoing Maintenance Cost (annual)", 0.0,
                            value=float(b.maintenance_cost), step=1000.0)
    draft = BenefitCase(cost_reduction=cost_reduction,
                        cost_avoidance=cost_avoidance, revenue_uplift=revenue,
                        working_capital=wc, implementation_cost=impl,
                        maintenance_cost=maint, hours_saved=b.hours_saved)
    m = FIN.metrics(draft)
    kpi_cards([
        ("3-Year Gross Benefit", money(m.gross_benefit_3yr), "hard benefits"),
        ("Net Benefit (3-yr)", money(m.net_benefit_3yr), "after all costs"),
        ("NPV @ 8%", money(m.npv), "discounted cash flow"),
        ("ROI", f"{m.roi_pct:.0f}%", "3-year return on cost"),
        ("Payback", f"{m.payback_months:.0f} mo" if m.payback_months is not None
         else ">36 mo", "months to break even"),
    ])
    st.subheader("Soft & Operational Benefits")
    c1, c2, c3 = st.columns(3)
    hours = c1.number_input("Hours Saved / Year", 0.0,
                            value=float(b.hours_saved), step=100.0)
    st.caption(f"FTE equivalent: {hours/2080:.2f}" if hours else "")
    cycle_red = c2.number_input("Cycle Time Reduction %", 0.0, 100.0,
                                value=float(b.cycle_time_reduction_pct))
    err_red = c3.number_input("Error / Rework Reduction %", 0.0, 100.0,
                              value=float(b.error_reduction_pct))
    nps = c1.number_input("Customer Satisfaction (NPS) Lift", 0.0,
                          value=float(b.nps_lift))
    risk = c2.text_input("Regulatory / Compliance Risk Reduction",
                         b.risk_reduction)
    partner = c3.text_input("Finance Partner", b.finance_partner)
    validated = st.checkbox("Validated by Finance Partner",
                            value=b.finance_validated)

    st.subheader("Benefit Realization Schedule (phasing $)")
    phasing = b.phasing or FinanceEngine.default_phasing(draft)
    phase_df = pd.DataFrame(
        [{"Period": k, "Benefit ($)": phasing.get(k, 0.0)}
         for k in [f"Y{y}Q{q}" for y in (1, 2, 3) for q in (1, 2, 3, 4)]])
    edited = st.data_editor(phase_df, use_container_width=True,
                            hide_index=True, key=f"phasing_{p.project_id}")
    if st.button("💾 Save business case", type="primary"):
        p.benefits = BenefitCase(
            cost_reduction=cost_reduction, cost_avoidance=cost_avoidance,
            revenue_uplift=revenue, working_capital=wc,
            implementation_cost=impl, maintenance_cost=maint,
            hours_saved=hours, cycle_time_reduction_pct=cycle_red,
            error_reduction_pct=err_red, nps_lift=nps, risk_reduction=risk,
            finance_partner=partner, finance_validated=validated,
            phasing={r["Period"]: float(r["Benefit ($)"])
                     for _, r in edited.iterrows()},
            realized_by_month=b.realized_by_month)
        s.update(p, user.username, "Business case saved",
                 f"NPV {money(FIN.metrics(p.benefits).npv)}")
        st.success(f"Business case saved for {p.project_id}.")


# --------------------------------------------------------------------------- #
# 4 · Evaluation & Stage-Gate
# --------------------------------------------------------------------------- #
def page_evaluation(user) -> None:
    s = store()
    st.title("Project Evaluation & Stage-Gate Approval")
    st.caption("EPMO Review Board workbench — Golden Diamond governance.")
    p = project_picker("Project", s.all(), "eval_project")
    if not p:
        return
    m = FIN.metrics(p.benefits)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📋 LSS Charter")
        st.markdown(f"**{p.title}** · {p.charter.business_unit} · "
                    f"{p.charter.methodology} · {p.charter.belt_lead}")
        st.markdown(f"**Problem:** {p.charter.problem_statement}")
        st.markdown(f"**Goal:** {p.charter.goal_statement}")
        st.markdown(f"**CTQ:** {p.charter.ctq} · baseline "
                    f"{p.charter.sigma_level}σ / {p.charter.baseline_dpmo:,.0f} DPMO")
        st.markdown(f"**Sponsor:** {p.charter.sponsor} · **Process owner:** "
                    f"{p.charter.process_owner}")
    with c2:
        st.subheader("💰 Benefit Business Case")
        kpi_cards([("Net Benefit 3-yr", money(m.net_benefit_3yr), ""),
                   ("NPV @ 8%", money(m.npv), ""),
                   ("ROI", f"{m.roi_pct:.0f}%",
                    f"payback {m.payback_months or '>36'} mo")])
        st.markdown(f"Finance partner: {p.benefits.finance_partner or '—'} · "
                    f"validated: {'✓' if p.benefits.finance_validated else 'no'}")
        st.markdown(f"Soft: {p.benefits.hours_saved:,.0f} hrs/yr saved · "
                    f"NPS +{p.benefits.nps_lift:g}")

    st.subheader("Weighted Scoring Matrix (1–5)")
    scores = {}
    for key_name, label in LABELS.items():
        scores[key_name] = st.slider(label, 1, 5,
                                     int(getattr(p.evaluation, key_name)),
                                     key=f"score_{p.project_id}_{key_name}")
    composite = ScoringEngine.composite(scores)
    tier = ScoringEngine.tier_for(composite)
    kpi_cards([("Weighted Composite Score", f"{composite:.0f} / 100", ""),
               ("Recommended Priority Tier", tier.split(" ")[0] + " " +
                tier.split(" ")[1], tier),
               ("Current Stage", p.stage, p.signoff.status_label)])

    st.subheader("Governance Decision")
    notes = st.text_area("Reviewer Notes / Conditions of Approval")
    reason = st.text_input("Reject reason code (mandatory for Reject)")
    b1, b2, b3, b4 = st.columns(4)
    decision = None
    if b1.button("✅ Approve & Route to Sponsor", type="primary"):
        decision = "approve"
    if b2.button("↩️ Request Revisions"):
        decision = "revise"
    if b3.button("⏸️ Defer / Hold"):
        decision = "defer"
    if b4.button("⛔ Reject"):
        decision = "reject"
    if decision:
        ScoringEngine.apply(p.evaluation, scores, user.username, notes)
        try:
            s.decide(p, user.username, decision, notes=notes, reason=reason)
            st.success(f"{p.project_id} → {p.stage} "
                       f"(score {composite:.0f}, {tier}).")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    st.subheader("Immutable Audit Log")
    if p.audit:
        st.dataframe(pd.DataFrame([{
            "Timestamp": a.timestamp, "Reviewer/Actor": a.actor,
            "Action": a.action, "Score": a.score, "Detail": a.detail}
            for a in reversed(p.audit)]),
            use_container_width=True, hide_index=True)
    else:
        st.info("No audit entries yet.")


# --------------------------------------------------------------------------- #
# 5 · Sponsor & Customer Acknowledgement
# --------------------------------------------------------------------------- #
def page_signoff(user) -> None:
    s = store()
    st.title("Sponsor & Customer Acknowledgement")
    p = project_picker("Project", s.all(), "signoff_project")
    if not p:
        return
    m = FIN.metrics(p.benefits)
    st.subheader("Charter & Commitment Summary")
    kpi_cards([("Stage", p.stage, p.signoff.status_label),
               ("Net Benefit 3-yr", money(m.net_benefit_3yr),
                f"ROI {m.roi_pct:.0f}%"),
               ("Target", f"{p.charter.sigma_level:g}σ → improvement",
                p.charter.goal_statement[:60])])
    st.markdown(f"**{p.title}** · Scope: {p.charter.in_scope} · "
                f"CTQ: {p.charter.ctq} · Resource commitment: "
                f"{p.charter.belt_lead}, {money(p.benefits.implementation_cost)} "
                f"implementation, {p.charter.start_date} → {p.charter.end_date}")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Executive Sponsor Acknowledgement")
        if p.signoff.sponsor_signed_at:
            st.success(f"Signed by {p.signoff.sponsor_name} "
                       f"({p.signoff.sponsor_title}) · "
                       f"{p.signoff.sponsor_signed_at}")
        else:
            name = st.text_input("Sponsor digital signature (full name)",
                                 key="sponsor_name")
            title = st.text_input("Sponsor title", key="sponsor_title")
            attest = st.checkbox("I confirm budget authorization, resource "
                                 "allocation and barrier removal.",
                                 key="sponsor_attest")
            if st.button("✍️ Sign as Sponsor", type="primary"):
                if name.strip() and attest:
                    from datetime import datetime
                    p.signoff.sponsor_name = name
                    p.signoff.sponsor_title = title
                    p.signoff.sponsor_attested = True
                    p.signoff.sponsor_signed_at = datetime.now().isoformat(
                        timespec="seconds")
                    s.record_signoff(p, user.username)
                    st.rerun()
                st.error("Signature name and attestation are required.")
    with c2:
        st.subheader("Customer / Process Owner Acknowledgement")
        if p.signoff.owner_signed_at:
            st.success(f"Signed by {p.signoff.owner_name} "
                       f"({p.signoff.owner_title}) · "
                       f"{p.signoff.owner_signed_at}")
        else:
            name = st.text_input("Process owner digital signature (full name)",
                                 key="owner_name")
            title = st.text_input("Process owner title", key="owner_title")
            attest = st.checkbox("I confirm operational readiness, CTQ "
                                 "alignment and acceptance of the post-project "
                                 "Control Plan handover.", key="owner_attest")
            if st.button("✍️ Sign as Process Owner", type="primary"):
                if name.strip() and attest:
                    from datetime import datetime
                    p.signoff.owner_name = name
                    p.signoff.owner_title = title
                    p.signoff.owner_attested = True
                    p.signoff.owner_signed_at = datetime.now().isoformat(
                        timespec="seconds")
                    s.record_signoff(p, user.username)
                    st.rerun()
                st.error("Signature name and attestation are required.")
    if p.signoff.complete:
        st.success("Dual sign-off complete — project is Approved / Active and "
                   "the Project Management workspace (Screen 6) is unlocked.")


# --------------------------------------------------------------------------- #
# 6 · Project Management & Execution
# --------------------------------------------------------------------------- #
def page_pm(user) -> None:
    s = store()
    st.title("Project Management & Execution")
    active = [p for p in s.all() if p.stage == Stage.APPROVED.value]
    p = project_picker("Active project", active or s.all(), "pm_project")
    if not p:
        return
    st.subheader(f"{p.project_id} — {p.title}")
    chev = '<div class="chev">' + "".join(
        f'<span class="{"on" if ph == p.dmaic_phase else ""}">{ph}</span>'
        for ph in DMAIC_PHASES) + "</div>"
    st.markdown(chev, unsafe_allow_html=True)
    c1, c2 = st.columns([1, 2])
    new_phase = c1.selectbox("Current DMAIC phase", DMAIC_PHASES,
                             index=DMAIC_PHASES.index(p.dmaic_phase)
                             if p.dmaic_phase in DMAIC_PHASES else 0)
    if c1.button("Update phase"):
        p.dmaic_phase = new_phase
        s.update(p, user.username, "Phase updated", new_phase)
        st.rerun()
    with c2:
        st.markdown("**Gate exit criteria**")
        for item, done in list(p.gate_checklist.items()):
            p.gate_checklist[item] = st.checkbox(
                item, value=done, key=f"gate_{p.project_id}_{item}")
        if st.button("Save gate checklist"):
            s.update(p, user.username, "Gate checklist saved")
            st.success("Saved.")

    st.subheader("Tasks & Milestones")
    if p.tasks:
        task_df = pd.DataFrame([{
            "Task": t.title, "Owner": t.owner, "Due": t.due_date,
            "Phase": t.phase, "% Complete": t.pct_complete}
            for t in p.tasks])
        edited = st.data_editor(task_df, use_container_width=True,
                                hide_index=True, key=f"tasks_{p.project_id}")
        if st.button("Save task updates"):
            for t, (_, row) in zip(p.tasks, edited.iterrows()):
                t.title, t.owner = str(row["Task"]), str(row["Owner"])
                t.due_date, t.phase = str(row["Due"]), str(row["Phase"])
                t.pct_complete = int(row["% Complete"])
            s.update(p, user.username, "Tasks updated")
            st.success("Tasks saved.")
    with st.expander("➕ Add task"):
        t_title = st.text_input("Task title", key="new_task_title")
        t_owner = st.text_input("Owner", key="new_task_owner")
        t_due = str(st.date_input("Due date", date(2027, 1, 31),
                                  key="new_task_due"))
        t_phase = st.selectbox("Phase", DMAIC_PHASES, key="new_task_phase")
        if st.button("Add task") and t_title.strip():
            p.tasks.append(Task(title=t_title, owner=t_owner, due_date=t_due,
                                phase=t_phase))
            s.update(p, user.username, "Task added", t_title)
            st.rerun()

    st.subheader("RAID Log")
    if p.raid:
        st.dataframe(pd.DataFrame([{
            "Type": r.kind, "Description": r.description,
            "Severity": r.severity, "Owner": r.owner,
            "Mitigation": r.mitigation, "Status": r.status}
            for r in p.raid]), use_container_width=True, hide_index=True)
    with st.expander("➕ Add RAID item"):
        kind = st.selectbox("Type", ["Risk", "Assumption", "Issue",
                                     "Dependency"], key="raid_kind")
        desc = st.text_input("Description", key="raid_desc")
        sev = st.selectbox("Severity / Impact",
                           ["Low", "Medium", "High", "Critical"],
                           key="raid_sev")
        owner = st.text_input("Mitigation owner", key="raid_owner")
        mitigation = st.text_input("Mitigation", key="raid_mit")
        if st.button("Add RAID item") and desc.strip():
            p.raid.append(RaidItem(kind=kind, description=desc, severity=sev,
                                   owner=owner, mitigation=mitigation))
            s.update(p, user.username, "RAID item added", desc)
            st.rerun()

    st.subheader("Benefit Tracking — Projected vs Actual")
    projected_monthly = p.benefits.annual_hard_benefit / 12.0
    months = sorted(p.benefits.realized_by_month) or ["2026-11"]
    track = pd.DataFrame([{
        "Month": mo, "Projected ($)": round(projected_monthly),
        "Actual ($)": p.benefits.realized_by_month.get(mo, 0.0),
        "Variance ($)": round(p.benefits.realized_by_month.get(mo, 0.0)
                              - projected_monthly)} for mo in months])
    st.dataframe(track, use_container_width=True, hide_index=True)
    if len(track) > 1:
        fig = px.bar(track, x="Month", y=["Projected ($)", "Actual ($)"],
                     barmode="group")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#d7e5f5")
        plotly_chart(fig, use_container_width=True)
    c1, c2 = st.columns(2)
    month = c1.text_input("Report month (YYYY-MM)", "2026-12")
    actual = c2.number_input("Actual realized savings ($)", 0.0, step=1000.0)
    if st.button("Record actuals"):
        p.benefits.realized_by_month[month] = actual
        s.update(p, user.username, "Benefit actual recorded",
                 f"{month}: {money(actual)}")
        st.rerun()


PAGES = {ALL_SCREENS[0]: page_dashboard, ALL_SCREENS[1]: page_intake,
         ALL_SCREENS[2]: page_benefits, ALL_SCREENS[3]: page_evaluation,
         ALL_SCREENS[4]: page_signoff, ALL_SCREENS[5]: page_pm}


def main() -> None:
    user = st.session_state.get("user")
    if not user:
        login_page()
        return
    st.sidebar.title("💎 StratFlow EPMO")
    st.sidebar.caption("Unlock Potential · Increase Profitability · "
                       "Achieve Excellence")
    st.sidebar.markdown(f"**{user.display_name}**  \n{user.role}  \n"
                        f"`{user.username}`")
    page = st.sidebar.radio("Navigate", ALL_SCREENS)
    if page not in user.screens:
        st.sidebar.caption("ℹ️ Outside your role's usual screens — demo "
                           "access remains open.")
    st.sidebar.divider()
    st.sidebar.caption("Golden Diamond: Finance · EPMO · Data & Analytics · "
                       "Enabling Units. Data persists to data/projects.json "
                       "where writable (ephemeral on Streamlit Cloud).")
    if st.sidebar.button("Log out", use_container_width=True):
        del st.session_state["user"]
        st.rerun()
    PAGES[page](user)


if __name__ == "__main__":
    main()
