"""One-click PDF snapshot of all AeroStrat outputs.

Builds a single executive PDF: cover KPIs, strategic positioning matrix,
leaderboard, pillar scores, historical rank trajectory, ranking-standards
directory, and data/method notes — reflecting current sidebar weights.
"""

from __future__ import annotations

import io
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

import data_engine as de

NAVY = colors.HexColor("#0a2242")
ACCENT = colors.HexColor("#14509c")
LIGHT = colors.HexColor("#eaf2fb")
QUAD_COLORS = {"Global Titans": "#2ecc71", "Niche Premium Leaders": "#f1c40f",
               "Volume Discounters": "#3498db",
               "Stranded / Vulnerable": "#e74c3c"}


def _chart_png(fig) -> io.BytesIO:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def _matrix_chart(scored: pd.DataFrame) -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for quad, grp in scored.groupby("Quadrant"):
        ax.scatter(grp["X_Coord"], grp["Y_Coord"],
                   s=grp["ASK"] / grp["ASK"].max() * 420 + 40,
                   c=QUAD_COLORS.get(quad, "#888"), alpha=.75,
                   edgecolors="white", label=quad)
    for _, r in scored.iterrows():
        ax.annotate(r["IATA_Code"], (r["X_Coord"], r["Y_Coord"]),
                    fontsize=8, ha="center", va="center", fontweight="bold")
    ax.axvline(50, ls="--", c="#7fb2e5"); ax.axhline(50, ls="--", c="#7fb2e5")
    ax.set_xlabel("Cost & Operational Efficiency →")
    ax.set_ylabel("Revenue Yield & Brand Premium →")
    ax.set_title("Strategic Positioning Matrix (bubble = ASK capacity)")
    ax.legend(fontsize=8, loc="best"); ax.grid(alpha=.25)
    return _chart_png(fig)


def _bump_chart(history: pd.DataFrame) -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for code, grp in history.groupby("IATA_Code"):
        ax.plot(grp["Year"], grp["Rank"], marker="o", lw=1.4, label=code)
    ax.invert_yaxis(); ax.set_ylabel("Composite rank (1 = best)")
    ax.set_xlabel("Year"); ax.set_title("Composite Strategic Rank, 2020–2026")
    ax.legend(fontsize=7, ncol=6, loc="upper center",
              bbox_to_anchor=(.5, -.14)); ax.grid(alpha=.25)
    return _chart_png(fig)


def _table(df: pd.DataFrame, col_widths=None) -> Table:
    data = [[str(c) for c in df.columns]] + \
           [[("" if pd.isna(v) else str(v)) for v in row]
            for row in df.itertuples(index=False)]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#b9cee6")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build_pdf_snapshot(data: de.AeroStratData, year: int,
                       overrides: dict | None = None) -> bytes:
    """Return PDF bytes with every AeroStrat output for ``year``."""
    scored = de.score_airlines(data, year, overrides)
    history = de.score_all_years(data, overrides)
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1x", parent=styles["Title"], textColor=NAVY)
    h2 = ParagraphStyle("h2x", parent=styles["Heading2"], textColor=ACCENT)
    body = styles["BodyText"]
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            leftMargin=14*mm, rightMargin=14*mm,
                            topMargin=12*mm, bottomMargin=12*mm,
                            title="AeroStrat Analytics — PDF Snapshot",
                            author="Ehsan Ullah")
    story = [Paragraph("✈️ AeroStrat Analytics — PDF Snapshot", h1),
             Paragraph(f"Global Airline Strategic Positioning &amp; Competitive "
                       f"Intelligence · Year {year} · Generated "
                       f"{date.today().isoformat()} · Illustrative data · "
                       f"Source: {data.source}", body), Spacer(1, 6)]

    if not scored.empty:
        leader = scored.iloc[0]
        kpis = pd.DataFrame([{
            "Airlines in scope": len(scored), "Year": year,
            "Composite leader": f"{leader['IATA_Code']} · "
                                f"{leader['Airline_Name']} · "
                                f"{leader['Composite_Score']:.1f}",
            "Median composite": f"{scored['Composite_Score'].median():.1f}",
            "Global Titans": int((scored["Quadrant"] ==
                                  "Global Titans").sum()),
        }])
        story += [Paragraph("Executive KPIs", h2), _table(kpis), Spacer(1, 8),
                  Paragraph("Strategic Positioning Matrix", h2),
                  Image(_matrix_chart(scored), width=245*mm, height=142*mm),
                  PageBreak()]

        board = scored[["Rank", "IATA_Code", "Airline_Name", "Region",
                        "Business_Model", "Composite_Score", "Quadrant"]].copy()
        board["Composite_Score"] = board["Composite_Score"].round(1)
        story += [Paragraph("Leaderboard — Composite Strategic Index", h2),
                  _table(board), Spacer(1, 8)]

        pillars = scored[["IATA_Code"] + de.PILLARS].copy()
        for p in de.PILLARS:
            pillars[p] = pillars[p].round(1)
        story += [Paragraph("Pillar Scores (0–100)", h2), _table(pillars),
                  PageBreak()]

    if not history.empty:
        story += [Paragraph("Historical Trajectory — Rank Over Time", h2),
                  Image(_bump_chart(history), width=245*mm, height=125*mm),
                  Spacer(1, 6)]
        first, last = history["Year"].min(), history["Year"].max()
        piv = history.pivot_table(index=["IATA_Code", "Airline_Name"],
                                  columns="Year", values="Rank")
        delta = pd.DataFrame({
            "IATA": [i[0] for i in piv.index],
            "Airline": [i[1] for i in piv.index],
            f"Rank {first}": piv[first].values,
            f"Rank {last}": piv[last].values})
        delta["Change"] = delta[f"Rank {first}"] - delta[f"Rank {last}"]
        story += [_table(delta.sort_values("Change", ascending=False)),
                  PageBreak()]

    story += [Paragraph("Global Ranking & Rating Standards Directory", h2),
              _table(data.standards), PageBreak(),
              Paragraph("Data, Method & Governance", h2),
              Paragraph("Composite Strategic Index = weighted pillar scores "
                        "(winsorized min-max normalization against Excel "
                        "bounds; CASK and fleet age inverted). Quadrant "
                        "axes blend Cost &amp; Operational Efficiency (X) "
                        "with Revenue Yield &amp; Brand Premium (Y). "
                        "All figures are illustrative sample data for a "
                        "fictionalised peer set — not real airline numbers. "
                        "Master data: committed CSV copy in repo "
                        "AeroStrat_Analytics/data/, mirrored in Google "
                        "Sheets; download/edit/re-upload via the app "
                        "sidebar or Page 4.", body),
              Spacer(1, 6), _table(de.data_quality_report(data))]
    doc.build(story)
    return buf.getvalue()
