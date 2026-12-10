"""Registry export — CSV master copies + Excel workbook generation.

Binary .xlsx cannot be snapshot-pushed to GitHub, so committed masters
are CSVs (data/projects_registry.csv, data/departments.csv) and the app
generates .xlsx bytes on demand for download.
"""
from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

from departments import DEPARTMENTS, taxonomy_rows
from finance import FinanceEngine
from models import Project

FIN = FinanceEngine()
BASE_DIR = Path(__file__).parent


def registry_rows(projects: list[Project]) -> list[dict]:
    rows = []
    for p in projects:
        m = FIN.metrics(p.benefits)
        rows.append({
            "Project ID": p.project_id, "Project Title": p.title,
            "Category": p.charter.category,
            "Department": p.charter.department or p.charter.business_unit,
            "Sub-Department": p.charter.sub_department,
            "Business Unit": p.charter.business_unit,
            "Methodology": p.charter.methodology,
            "Belt Required": p.charter.belt_required,
            "Belt Lead": p.charter.belt_lead,
            "Stage": p.stage, "DMAIC Phase": p.dmaic_phase,
            "Strategic Score": p.evaluation.composite_score,
            "Priority Tier": p.evaluation.tier,
            "Sponsor": p.charter.sponsor,
            "Process Owner": p.charter.process_owner,
            "Est. Annual Hard Benefit ($)": round(p.benefits.annual_hard_benefit),
            "Implementation Cost ($)": round(p.benefits.implementation_cost),
            "Maintenance Cost/yr ($)": round(p.benefits.maintenance_cost),
            "Working Capital Release ($)": round(p.benefits.working_capital),
            "3-Yr Gross Benefit ($)": round(m.gross_benefit_3yr),
            "3-Yr Net Benefit ($)": round(m.net_benefit_3yr),
            "NPV @8% ($)": round(m.npv), "ROI %": round(m.roi_pct, 1),
            "Payback (months)": m.payback_months,
            "Hours Saved/yr": round(p.benefits.hours_saved),
            "FTE Equivalent": m.fte_equivalent,
            "Realized to Date ($)": round(
                sum(p.benefits.realized_by_month.values())),
            "Sponsor Sign-off": p.signoff.status_label,
            "Problem / Opportunity": p.charter.problem_statement,
            "Goal": p.charter.goal_statement,
            "CTQ": p.charter.ctq,
            "Notes": "Illustrative estimate",
        })
    return rows


def opportunity_summary(projects: list[Project]) -> list[dict]:
    by_dept: dict[str, list[Project]] = defaultdict(list)
    for p in projects:
        by_dept[p.charter.department or p.charter.business_unit].append(p)
    rows = []
    for dept in DEPARTMENTS:
        ps = by_dept.get(dept, [])
        belts = Counter(p.charter.belt_required for p in ps)
        rows.append({
            "Department": dept,
            "Sub-Departments": len(DEPARTMENTS[dept]),
            "Projects": len(ps),
            "AI Adoption Projects": sum(
                p.charter.category == "AI Adoption" for p in ps),
            "LSS Projects": sum(
                p.charter.category == "Lean Six Sigma" for p in ps),
            "LSS Training Projects": sum(
                p.charter.category == "LSS Training" for p in ps),
            "Est. Annual Opportunity ($)": round(sum(
                p.benefits.annual_hard_benefit for p in ps)),
            "Est. 3-Yr Net Benefit ($)": round(sum(
                FIN.metrics(p.benefits).net_benefit_3yr for p in ps)),
            "Belt Mix": ", ".join(f"{b}: {c}" for b, c in sorted(belts.items())),
        })
    return rows


def portfolio_totals(projects: list[Project]) -> dict:
    cats = Counter(p.charter.category for p in projects)
    return {
        "total_projects": len(projects),
        "ai_projects": cats.get("AI Adoption", 0),
        "lss_projects": cats.get("Lean Six Sigma", 0),
        "training_projects": cats.get("LSS Training", 0),
        "annual_opportunity": sum(p.benefits.annual_hard_benefit
                                  for p in projects),
        "net_3yr": sum(FIN.metrics(p.benefits).net_benefit_3yr
                       for p in projects),
        "departments_covered": len({p.charter.department for p in projects
                                    if p.charter.department}),
    }


def excel_bytes(projects: list[Project]) -> bytes:
    """EPMO_Project_Registry.xlsx bytes (3 sheets) for app download."""
    import pandas as pd
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        pd.DataFrame(registry_rows(projects)).to_excel(
            writer, sheet_name="Project_Registry", index=False)
        pd.DataFrame(taxonomy_rows()).to_excel(
            writer, sheet_name="Departments", index=False)
        pd.DataFrame(opportunity_summary(projects)).to_excel(
            writer, sheet_name="Opportunities_Summary", index=False)
    return buf.getvalue()


def write_csv_masters(projects: list[Project],
                      data_dir: Path | None = None) -> list[Path]:
    data_dir = data_dir or (BASE_DIR / "data")
    data_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, rows in (("projects_registry.csv", registry_rows(projects)),
                       ("departments.csv", taxonomy_rows()),
                       ("opportunities_summary.csv",
                        opportunity_summary(projects))):
        path = data_dir / name
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        written.append(path)
    return written
