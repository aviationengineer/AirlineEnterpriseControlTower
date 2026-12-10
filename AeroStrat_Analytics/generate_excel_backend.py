"""
generate_excel_backend.py — AeroStrat Analytics
================================================
Generates ``airline_strategy_master.xlsx``, the parametric data and
configuration backend for the Global Airline Strategic Positioning &
Competitive Intelligence Platform.

Workbook tabs
-------------
1. Parameters_Weights       Pillar weights (sum 100%), sub-metric weights,
                            normalization bounds, quadrant thresholds.
2. Airline_Master           18 global airlines (FSNC / LCC / ULCC / Hybrid).
3. Historical_KPIs          Multi-year panel, 2020-2026.
4. Global_Ranking_Standards Reference directory of ranking/audit frameworks.

All figures are ILLUSTRATIVE sample data for a portfolio demonstration.
They are directionally realistic but are NOT audited airline results.

Run:  python generate_excel_backend.py [output_path]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RNG = np.random.default_rng(20261210)

# --------------------------------------------------------------------------- #
# 1. Parameters                                                               #
# --------------------------------------------------------------------------- #
# Pillar -> default weight (%). Must sum to 100.
PILLAR_WEIGHTS: dict[str, float] = {
    "Financial Strength": 25.0,
    "Network & Hub Connectivity": 20.0,
    "Operational Reliability": 15.0,
    "Customer Experience & Brand": 15.0,
    "Cost Efficiency": 15.0,
    "Fleet & Sustainability": 10.0,
}

# Pillar -> {KPI column: (sub-metric weight within pillar %, min bound, max
# bound, lower_is_better)}. Bounds are winsorization / scaling thresholds.
SUB_METRICS: dict[str, dict[str, tuple[float, float, float, bool]]] = {
    "Financial Strength": {
        "Operating_Margin_%": (50.0, -15.0, 25.0, False),
        "RASK": (30.0, 3.0, 12.0, False),
        "Yield_Cents": (20.0, 4.0, 16.0, False),
    },
    "Network & Hub Connectivity": {
        "Destinations_Count": (40.0, 20.0, 350.0, False),
        "Hub_Connectivity_Index": (40.0, 0.0, 100.0, False),
        "ASK": (20.0, 10_000.0, 400_000.0, False),
    },
    "Operational Reliability": {
        "OTP_%": (60.0, 55.0, 95.0, False),
        "Load_Factor_%": (40.0, 55.0, 95.0, False),
    },
    "Customer Experience & Brand": {
        "NPS_Score": (70.0, -10.0, 80.0, False),
        "Yield_Cents": (30.0, 4.0, 16.0, False),
    },
    "Cost Efficiency": {
        "CASK": (70.0, 3.0, 12.0, True),          # lower is better
        "Load_Factor_%": (30.0, 55.0, 95.0, False),
    },
    "Fleet & Sustainability": {
        "Fleet_Avg_Age_Yrs": (50.0, 3.0, 18.0, True),  # lower is better
        "SAF_Adoption_%": (50.0, 0.0, 10.0, False),
    },
}

QUADRANT_THRESHOLDS = {
    "X_Threshold": 50.0,   # Cost & Operational Efficiency cutoff (0-100)
    "Y_Threshold": 50.0,   # Revenue Yield & Brand Premium cutoff (0-100)
}

# --------------------------------------------------------------------------- #
# 2. Airline master                                                           #
# --------------------------------------------------------------------------- #
# IATA, ICAO, Name, Region, Alliance, Model, Hub(s),
# base ASK 2026 (millions), yield cents, CASK, margin %, OTP %, fleet age,
# SAF %, NPS, destinations, hub connectivity, growth %/yr
AIRLINES = [
    ("QR", "QTR", "Qatar Airways", "Middle East", "oneworld", "FSNC", "DOH",
     260_000, 9.8, 6.9, 14.0, 84, 7.5, 2.5, 62, 170, 88, 6.0),
    ("EK", "UAE", "Emirates", "Middle East", "Unaligned", "FSNC", "DXB",
     310_000, 9.2, 6.6, 12.5, 82, 9.0, 1.8, 58, 150, 92, 5.0),
    ("SQ", "SIA", "Singapore Airlines", "Asia-Pacific", "Star Alliance", "FSNC", "SIN",
     165_000, 10.6, 7.8, 11.0, 85, 7.0, 2.2, 66, 75, 84, 4.5),
    ("TK", "THY", "Turkish Airlines", "Europe", "Star Alliance", "FSNC", "IST",
     290_000, 8.4, 6.4, 10.5, 78, 9.5, 1.5, 52, 300, 95, 7.0),
    ("LH", "DLH", "Lufthansa", "Europe", "Star Alliance", "FSNC", "FRA;MUC",
     240_000, 9.6, 8.6, 5.5, 72, 12.5, 2.8, 38, 200, 86, 3.0),
    ("AF", "AFR", "Air France", "Europe", "SkyTeam", "FSNC", "CDG",
     175_000, 9.4, 8.4, 5.0, 74, 11.5, 3.2, 42, 180, 83, 3.0),
    ("BA", "BAW", "British Airways", "Europe", "oneworld", "FSNC", "LHR",
     185_000, 10.8, 8.8, 9.0, 73, 12.0, 2.6, 40, 170, 85, 3.5),
    ("DL", "DAL", "Delta Air Lines", "North America", "SkyTeam", "FSNC", "ATL;DTW;MSP",
     330_000, 11.2, 9.4, 9.5, 81, 13.5, 1.6, 48, 290, 90, 3.5),
    ("UA", "UAL", "United Airlines", "North America", "Star Alliance", "FSNC", "ORD;DEN;IAH;SFO",
     340_000, 10.6, 9.2, 7.5, 79, 13.0, 1.9, 40, 300, 91, 4.0),
    ("AA", "AAL", "American Airlines", "North America", "oneworld", "FSNC", "DFW;CLT;MIA",
     350_000, 10.4, 9.6, 5.0, 77, 11.0, 1.2, 34, 330, 89, 3.0),
    ("AC", "ACA", "Air Canada", "North America", "Star Alliance", "FSNC", "YYZ;YVR;YUL",
     140_000, 10.2, 8.9, 6.5, 70, 11.5, 1.4, 36, 180, 80, 4.0),
    ("WS", "WJA", "WestJet", "North America", "Unaligned", "Hybrid", "YYC;YYZ",
     55_000, 9.0, 7.6, 4.5, 71, 10.5, 0.8, 44, 110, 62, 5.0),
    ("NH", "ANA", "ANA", "Asia-Pacific", "Star Alliance", "FSNC", "HND;NRT",
     130_000, 11.4, 9.0, 8.0, 88, 10.0, 2.4, 55, 100, 78, 3.5),
    ("CX", "CPA", "Cathay Pacific", "Asia-Pacific", "oneworld", "FSNC", "HKG",
     120_000, 9.8, 7.4, 7.0, 83, 10.5, 2.0, 50, 85, 82, 4.5),
    ("FR", "RYR", "Ryanair", "Europe", "Unaligned", "ULCC", "DUB;STN;BGY",
     230_000, 5.6, 4.1, 15.0, 83, 9.0, 1.0, 28, 240, 55, 8.0),
    ("U2", "EZY", "easyJet", "Europe", "Unaligned", "LCC", "LGW;LTN;MXP",
     110_000, 6.8, 5.4, 6.0, 68, 9.5, 1.6, 36, 150, 58, 5.0),
    ("WN", "SWA", "Southwest Airlines", "North America", "Unaligned", "LCC", "DAL;MDW;BWI",
     260_000, 9.6, 8.2, 3.5, 76, 12.0, 0.9, 46, 120, 66, 3.0),
    ("6E", "IGO", "IndiGo", "Asia-Pacific", "Unaligned", "LCC", "DEL;BOM;BLR",
     180_000, 6.2, 4.8, 9.0, 80, 5.5, 0.6, 42, 130, 64, 10.0),
]

MASTER_COLUMNS = ["IATA_Code", "ICAO_Code", "Airline_Name", "Region",
                  "Alliance", "Business_Model", "Hub_Airports"]

KPI_COLUMNS = ["Year", "IATA_Code", "ASK", "RPK", "Load_Factor_%",
               "Yield_Cents", "RASK", "CASK", "Operating_Margin_%", "OTP_%",
               "Fleet_Avg_Age_Yrs", "SAF_Adoption_%", "NPS_Score",
               "Destinations_Count", "Hub_Connectivity_Index"]

# Pandemic shock / recovery profile by year (multiplier on capacity & margin
# offset in points). 2026 = base year in AIRLINES table.
YEAR_PROFILE = {
    2020: (0.42, -26.0, 62.0),   # capacity factor, margin offset, load factor cap
    2021: (0.55, -16.0, 68.0),
    2022: (0.80, -4.0, 78.0),
    2023: (0.93, 0.5, 83.0),
    2024: (0.97, 0.8, 85.0),
    2025: (1.00, 0.4, 86.0),
    2026: (1.04, 0.0, 86.0),
}


def build_master() -> pd.DataFrame:
    return pd.DataFrame([a[:7] for a in AIRLINES], columns=MASTER_COLUMNS)


def build_kpis() -> pd.DataFrame:
    """Illustrative 2020-2026 panel with pandemic dip and recovery."""
    rows = []
    for a in AIRLINES:
        (iata, _icao, _name, _region, _alliance, _model, _hub, ask26, yld,
         cask, margin, otp, age, saf, nps, dest, hub_idx, growth) = a
        for year, (cap_f, margin_off, lf_cap) in YEAR_PROFILE.items():
            years_back = 2026 - year
            ask = ask26 * cap_f / ((1 + growth / 100) ** years_back) * 1.04
            lf = min(lf_cap, 78 + (86 - lf_cap) * -0.4 + RNG.normal(2.5, 1.5))
            lf = float(np.clip(lf + (4 if a[5] in ("ULCC", "LCC") else 0), 45, 96))
            rpk = ask * lf / 100
            y = yld * (0.88 + 0.02 * (year - 2020)) * RNG.normal(1, 0.015)
            rask = y * lf / 100 + RNG.normal(0.6, 0.08)   # + ancillary/other
            c = cask * (1.18 - 0.03 * (year - 2020)) * RNG.normal(1, 0.015)
            m = margin + margin_off + RNG.normal(0, 1.2)
            rows.append({
                "Year": year,
                "IATA_Code": iata,
                "ASK": round(ask),
                "RPK": round(rpk),
                "Load_Factor_%": round(lf, 1),
                "Yield_Cents": round(float(y), 2),
                "RASK": round(float(rask), 2),
                "CASK": round(float(c), 2),
                "Operating_Margin_%": round(float(m), 1),
                "OTP_%": round(float(np.clip(otp + RNG.normal(0, 1.6)
                                             + (3 if year in (2020, 2021) else 0),
                                             50, 97)), 1),
                "Fleet_Avg_Age_Yrs": round(float(age + 0.35 * years_back
                                                 + RNG.normal(0, 0.15)), 1),
                "SAF_Adoption_%": round(float(max(0.0, saf * (year - 2019) / 7
                                                  + RNG.normal(0, 0.08))), 2),
                "NPS_Score": round(float(nps + RNG.normal(0, 2.2)
                                         - (6 if year in (2020, 2021) else 0)), 0),
                "Destinations_Count": int(round(dest * (0.72 + 0.045 * (year - 2020)))),
                "Hub_Connectivity_Index": round(float(np.clip(
                    hub_idx * (0.8 + 0.03 * (year - 2020)) + RNG.normal(0, 1.2),
                    0, 100)), 1),
            })
    return pd.DataFrame(rows, columns=KPI_COLUMNS).sort_values(
        ["Year", "IATA_Code"]).reset_index(drop=True)


STANDARDS = [
    ("Skytrax World Airline Star Rating", "Skytrax", "Service & Product",
     "Audit", "Annual (rolling audits)",
     "Cabin product, seat comfort, IFE, catering, staff service, airport services",
     "Audit-based and commercially contested; star level can lag real change; limited operational/financial content."),
    ("Skytrax World's Best Airlines (Awards)", "Skytrax", "Service & Product",
     "Passenger Vote", "Annual",
     "Passenger satisfaction survey across product and service touchpoints",
     "Crowd-sourced: sample bias toward engaged/premium passengers; marketing influence debated."),
    ("APEX World Class", "APEX (Airline Passenger Experience Association)",
     "Service & Product", "Audit", "Annual",
     "Guest experience, sustainability, safety/well-being, service delivery audits",
     "Participation is voluntary and fee-based; smaller peer set than Skytrax."),
    ("APEX Official Airline Ratings", "APEX (Airline Passenger Experience Association)",
     "Service & Product", "Passenger Vote", "Annual",
     "Verified passenger ratings: seat comfort, cabin service, food & beverage, entertainment, Wi-Fi",
     "Verified-flyer votes reduce fraud but skew to APEX app users and premium cabins."),
    ("AirlineRatings.com Airline Excellence Awards", "AirlineRatings.com",
     "Service & Product", "Audit", "Annual",
     "Editorial scoring of product, innovation, safety rating, fleet age, profitability",
     "Editorial judgement; methodology weights not fully disclosed."),
    ("AirlineRatings.com Safety Rating", "AirlineRatings.com",
     "Safety & Compliance", "Audit", "Continuous / Annual",
     "IOSA status, incident history, fleet age, government audit outcomes (7-star scale)",
     "Coarse star scale; most major carriers cluster at 7 stars, limiting discrimination."),
    ("Cirium On-Time Performance Review", "Cirium", "Operational Punctuality",
     "Operational Telemetry", "Annual (monthly data)",
     "Arrival OTP (A14/A15), completion factor, tracked flight-level telemetry",
     "Punctuality only — schedule padding can flatter OTP; no service or financial view."),
    ("OAG Megahubs Index", "OAG Aviation", "Network Connectivity",
     "Operational Telemetry", "Annual",
     "Hub connectivity: possible connections vs destinations served, schedule-based",
     "Measures hub potential, not realised traffic, yield, or profitability of connections."),
    ("IATA IOSA (Operational Safety Audit)", "IATA", "Safety & Compliance",
     "Audit", "Every 2 years",
     "Operational management & control systems across 8 audit areas (ISM standards)",
     "Pass/fail registry, not a ranking; absence may reflect non-membership, not unsafe operation."),
    ("JACDEC Safety Index", "JACDEC (Jet Airliner Crash Data Evaluation Centre)",
     "Safety & Compliance", "Operational Telemetry", "Annual",
     "Accidents/incidents per ASK, fleet and operational risk factors over 30 years",
     "Backward-looking rare-event statistics; methodology and data vintage debated by industry."),
]
STANDARD_COLUMNS = ["Standard_Name", "Issuing_Body", "Primary_Focus",
                    "Methodology_Type", "Update_Frequency", "Key_Metrics",
                    "Strategic_Limitations"]


def build_standards() -> pd.DataFrame:
    return pd.DataFrame(STANDARDS, columns=STANDARD_COLUMNS)


# --------------------------------------------------------------------------- #
# Workbook writer                                                             #
# --------------------------------------------------------------------------- #
HEADER_FILL = PatternFill("solid", fgColor="0B2A4A")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(color="0B2A4A", bold=True, size=13)
NOTE_FONT = Font(color="666666", italic=True, size=10)


def _style_header(ws, row: int, ncols: int) -> None:
    for col in range(1, ncols + 1):
        c = ws.cell(row=row, column=col)
        c.fill, c.font = HEADER_FILL, HEADER_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autosize(ws, widths: list[int]) -> None:
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _write_frame(ws, df: pd.DataFrame, start_row: int = 1) -> None:
    for j, col in enumerate(df.columns, start=1):
        ws.cell(row=start_row, column=j, value=col)
    _style_header(ws, start_row, len(df.columns))
    for i, (_, r) in enumerate(df.iterrows(), start=start_row + 1):
        for j, v in enumerate(r, start=1):
            ws.cell(row=i, column=j, value=v)
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1).coordinate


def build_workbook(path: Path) -> Path:
    wb = Workbook()

    # --- Parameters_Weights -------------------------------------------------
    ws = wb.active
    ws.title = "Parameters_Weights"
    ws["A1"] = "AeroStrat Analytics — Parametric Configuration (ILLUSTRATIVE)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = ("Edit weights/bounds here or via the Streamlit Parameter Sandbox. "
                "Pillar weights must sum to 100%.")
    ws["A2"].font = NOTE_FONT

    ws["A4"] = "Strategic Pillar Weights"
    ws["A4"].font = Font(bold=True, size=12)
    _write_frame(ws, pd.DataFrame(
        [{"Pillar": k, "Weight_%": v} for k, v in PILLAR_WEIGHTS.items()]),
        start_row=5)
    total_row = 5 + len(PILLAR_WEIGHTS) + 1
    ws.cell(row=total_row, column=1, value="TOTAL").font = Font(bold=True)
    ws.cell(row=total_row, column=2,
            value=f"=SUM(B6:B{5 + len(PILLAR_WEIGHTS)})").font = Font(bold=True)

    sub_rows = [{"Pillar": p, "KPI_Metric": m, "Sub_Weight_%": w,
                 "Norm_Min": lo, "Norm_Max": hi,
                 "Lower_Is_Better": "Yes" if lib else "No"}
                for p, metrics in SUB_METRICS.items()
                for m, (w, lo, hi, lib) in metrics.items()]
    sub_start = total_row + 2
    ws.cell(row=sub_start - 1, column=1,
            value="Sub-Metric Weights & Normalization Bounds").font = Font(bold=True, size=12)
    _write_frame(ws, pd.DataFrame(sub_rows), start_row=sub_start)

    q_start = sub_start + len(sub_rows) + 3
    ws.cell(row=q_start - 1, column=1,
            value="Strategic Quadrant Thresholds (0-100 scale)").font = Font(bold=True, size=12)
    _write_frame(ws, pd.DataFrame(
        [{"Threshold": k, "Value": v} for k, v in QUADRANT_THRESHOLDS.items()]),
        start_row=q_start)
    _autosize(ws, [34, 16, 14, 14, 14, 16])

    # --- Data tabs ---------------------------------------------------------- #
    master, kpis, standards = build_master(), build_kpis(), build_standards()
    ws2 = wb.create_sheet("Airline_Master")
    _write_frame(ws2, master)
    _autosize(ws2, [12, 12, 24, 18, 16, 16, 22])

    ws3 = wb.create_sheet("Historical_KPIs")
    _write_frame(ws3, kpis)
    _autosize(ws3, [8, 12] + [15] * 13)

    ws4 = wb.create_sheet("Global_Ranking_Standards")
    _write_frame(ws4, standards)
    _autosize(ws4, [42, 34, 22, 22, 20, 52, 58])
    for row in ws4.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def main(argv: list[str] | None = None) -> Path:
    argv = argv if argv is not None else sys.argv[1:]
    out = Path(argv[0]) if argv else Path(__file__).parent / "airline_strategy_master.xlsx"
    build_workbook(out)
    print(f"Wrote {out} "
          f"({len(AIRLINES)} airlines, {len(YEAR_PROFILE)} years, "
          f"{len(STANDARDS)} ranking standards)")
    return out


if __name__ == "__main__":
    main()
