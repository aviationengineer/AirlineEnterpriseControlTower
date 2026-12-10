"""
data_engine.py — AeroStrat Analytics scoring engine
====================================================
Modular backend that:

1. Ingests ``airline_strategy_master.xlsx`` with pandas, validates schemas,
   and imputes missing values.
2. Normalizes KPIs (min-max against Excel bounds, winsorized; inverted
   where lower is better, e.g. CASK and Fleet_Avg_Age_Yrs).
3. Computes weighted Pillar Scores and a Composite Strategic Index (0-100).
4. Computes 2D Strategic Positioning Matrix coordinates.
5. Accepts override dictionaries from the Streamlit UI (real-time what-if
   without touching the Excel file) and can save parameters back to Excel.

Edge cases handled: division by zero in normalization (degenerate bounds
score 50), mismatched Excel schemas (SchemaError with a readable message),
empty filter selections (empty DataFrame returned, no crash).
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, BinaryIO

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).parent
DEFAULT_WORKBOOK = BASE_DIR / "airline_strategy_master.xlsx"
# Committed master copy: the four workbook tabs as CSVs in git (the binary
# xlsx cannot be snapshot-pushed). This is the backend source of truth.
MASTER_CSV_DIR = BASE_DIR / "data"
MASTER_TABS = ["Parameters_Weights", "Airline_Master", "Historical_KPIs",
               "Global_Ranking_Standards"]

MASTER_COLUMNS = ["IATA_Code", "ICAO_Code", "Airline_Name", "Region",
                  "Alliance", "Business_Model", "Hub_Airports"]
KPI_COLUMNS = ["Year", "IATA_Code", "ASK", "RPK", "Load_Factor_%",
               "Yield_Cents", "RASK", "CASK", "Operating_Margin_%", "OTP_%",
               "Fleet_Avg_Age_Yrs", "SAF_Adoption_%", "NPS_Score",
               "Destinations_Count", "Hub_Connectivity_Index"]
STANDARD_COLUMNS = ["Standard_Name", "Issuing_Body", "Primary_Focus",
                    "Methodology_Type", "Update_Frequency", "Key_Metrics",
                    "Strategic_Limitations"]

PILLARS = ["Financial Strength", "Network & Hub Connectivity",
           "Operational Reliability", "Customer Experience & Brand",
           "Cost Efficiency", "Fleet & Sustainability"]

# Default 2D matrix axes: pillar blends (weights within axis, sum to 1).
AXIS_DEFINITIONS: dict[str, dict[str, float]] = {
    "Cost & Operational Efficiency": {"Cost Efficiency": 0.6,
                                      "Operational Reliability": 0.4},
    "Revenue Yield & Brand Premium": {"Financial Strength": 0.5,
                                      "Customer Experience & Brand": 0.5},
    "Network & Hub Connectivity": {"Network & Hub Connectivity": 1.0},
    "Financial Strength": {"Financial Strength": 1.0},
    "Operational Reliability": {"Operational Reliability": 1.0},
    "Customer Experience & Brand": {"Customer Experience & Brand": 1.0},
    "Cost Efficiency": {"Cost Efficiency": 1.0},
    "Fleet & Sustainability": {"Fleet & Sustainability": 1.0},
    "Composite Strategic Index": {},  # special-cased to the composite score
}

QUADRANT_LABELS = {
    (True, True): "Global Titans",
    (False, True): "Niche Premium Leaders",
    (True, False): "Volume Discounters",
    (False, False): "Stranded / Vulnerable",
}


class SchemaError(ValueError):
    """Raised when the workbook does not match the expected schema."""


@dataclass
class Parameters:
    pillar_weights: dict[str, float]                     # %; sums to 100
    sub_metrics: dict[str, dict[str, dict[str, Any]]]    # pillar -> metric -> cfg
    quadrant_thresholds: dict[str, float] = field(
        default_factory=lambda: {"X_Threshold": 50.0, "Y_Threshold": 50.0})

    def normalized_weights(self) -> dict[str, float]:
        total = sum(self.pillar_weights.values())
        if total <= 0:  # degenerate: equal weights rather than div-by-zero
            return {p: 100.0 / len(self.pillar_weights) for p in self.pillar_weights}
        return {p: w / total * 100.0 for p, w in self.pillar_weights.items()}


@dataclass
class AeroStratData:
    parameters: Parameters
    master: pd.DataFrame
    kpis: pd.DataFrame
    standards: pd.DataFrame
    source: str = "airline_strategy_master.xlsx"


# --------------------------------------------------------------------------- #
# Ingestion                                                                   #
# --------------------------------------------------------------------------- #
def _require_columns(df: pd.DataFrame, required: list[str], tab: str) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise SchemaError(
            f"Tab '{tab}' is missing required column(s): {', '.join(missing)}. "
            f"Expected: {', '.join(required)}.")


def _parse_parameters(raw: pd.DataFrame) -> Parameters:
    """Parse the Parameters_Weights tab (three stacked tables)."""
    grid = raw.fillna("").astype(object).values.tolist()

    def find_row(label: str) -> int:
        for i, row in enumerate(grid):
            if any(str(c).strip() == label for c in row):
                return i
        raise SchemaError(f"Parameters_Weights: could not find '{label}' table.")

    # Pillar weights: header row 'Pillar'/'Weight_%', data until TOTAL/blank.
    hdr = find_row("Pillar")
    pillar_weights: dict[str, float] = {}
    for row in grid[hdr + 1:]:
        name = str(row[0]).strip()
        if not name or name.upper() == "TOTAL":
            break
        try:
            pillar_weights[name] = float(row[1])
        except (TypeError, ValueError):
            continue
    if not pillar_weights:
        raise SchemaError("Parameters_Weights: no pillar weights found.")

    # Sub-metrics table.
    hdr = find_row("KPI_Metric")
    sub: dict[str, dict[str, dict[str, Any]]] = {}
    for row in grid[hdr + 1:]:
        pillar, metric = str(row[0]).strip(), str(row[1]).strip()
        if not pillar or not metric:
            break
        try:
            sub.setdefault(pillar, {})[metric] = {
                "weight": float(row[2]),
                "min": float(row[3]),
                "max": float(row[4]),
                "lower_is_better": str(row[5]).strip().lower() in ("yes", "true", "1"),
            }
        except (TypeError, ValueError, IndexError):
            continue
    if not sub:
        raise SchemaError("Parameters_Weights: no sub-metric rows found.")

    # Quadrant thresholds (optional; defaults 50/50).
    thresholds = {"X_Threshold": 50.0, "Y_Threshold": 50.0}
    try:
        hdr = find_row("Threshold")
        for row in grid[hdr + 1:]:
            key = str(row[0]).strip()
            if key in thresholds:
                thresholds[key] = float(row[1])
    except (SchemaError, TypeError, ValueError):
        pass

    return Parameters(pillar_weights, sub, thresholds)


def _impute(kpis: pd.DataFrame) -> pd.DataFrame:
    """Median-impute numeric KPI gaps (per airline, then global median)."""
    df = kpis.copy()
    numeric = [c for c in KPI_COLUMNS if c not in ("Year", "IATA_Code")]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df.groupby("IATA_Code")[col].transform(
            lambda s: s.fillna(s.median()))
        df[col] = df[col].fillna(df[col].median()).fillna(0.0)
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
    return df.dropna(subset=["Year"]).assign(Year=lambda d: d["Year"].astype(int))


def _load_from_csv_master(csv_dir: Path = MASTER_CSV_DIR) -> AeroStratData:
    """Load the committed CSV master copy (data/*.csv) — backend truth."""
    params_raw = pd.read_csv(csv_dir / "Parameters_Weights.csv", header=None)
    master = pd.read_csv(csv_dir / "Airline_Master.csv")
    kpis = pd.read_csv(csv_dir / "Historical_KPIs.csv")
    standards = pd.read_csv(csv_dir / "Global_Ranking_Standards.csv")
    _require_columns(master, MASTER_COLUMNS, "Airline_Master")
    _require_columns(kpis, KPI_COLUMNS, "Historical_KPIs")
    _require_columns(standards, STANDARD_COLUMNS, "Global_Ranking_Standards")
    return AeroStratData(
        parameters=_parse_parameters(params_raw),
        master=master.dropna(subset=["IATA_Code"]).reset_index(drop=True),
        kpis=_impute(kpis[KPI_COLUMNS]),
        standards=standards.dropna(subset=["Standard_Name"]).reset_index(drop=True),
        source="committed master copy (data/*.csv in repo)",
    )


def master_workbook_bytes(data: "AeroStratData",
                          overrides: dict | None = None) -> bytes:
    """Full master workbook (.xlsx bytes) for front-end download/save.

    Includes current (possibly overridden) pillar weights so users can
    save their scenario, edit offline, and re-upload via Page 4.
    """
    params = apply_overrides(data.parameters, overrides or {})
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        rows = [["AeroStrat Analytics — Parametric Configuration (ILLUSTRATIVE)"],
                ["Edit weights/bounds here or via the Streamlit Parameter Sandbox. "
                 "Pillar weights must sum to 100%."], [],
                ["Pillar", "Weight_%"]]
        rows += [[p, w] for p, w in params.pillar_weights.items()]
        rows += [["TOTAL", sum(params.pillar_weights.values())], [],
                 ["Pillar", "KPI_Metric", "Sub_Weight_%", "Norm_Min",
                  "Norm_Max", "Lower_Is_Better"]]
        for pillar, metrics in params.sub_metrics.items():
            for metric, cfg in metrics.items():
                rows.append([pillar, metric, cfg["weight"], cfg["min"],
                             cfg["max"],
                             "Yes" if cfg["lower_is_better"] else "No"])
        rows += [[], ["Threshold", "Value"]]
        rows += [[k, v] for k, v in params.quadrant_thresholds.items()]
        pd.DataFrame(rows).to_excel(writer, sheet_name="Parameters_Weights",
                                    index=False, header=False)
        data.master.to_excel(writer, sheet_name="Airline_Master", index=False)
        data.kpis.to_excel(writer, sheet_name="Historical_KPIs", index=False)
        data.standards.to_excel(writer, sheet_name="Global_Ranking_Standards",
                                index=False)
    return buf.getvalue()


def load_workbook(source: str | Path | BinaryIO | bytes | None = None) -> AeroStratData:
    """
    Load and validate the workbook. If the default file is missing (e.g.
    Streamlit Cloud, where the binary xlsx is not in git), generate it
    on the fly via generate_excel_backend.
    """
    if source is None:
        # Prefer the committed CSV master copy in data/ (live backend).
        if all((MASTER_CSV_DIR / f"{t}.csv").exists() for t in MASTER_TABS):
            return _load_from_csv_master()
        source = DEFAULT_WORKBOOK
        if not Path(source).exists():
            from generate_excel_backend import build_workbook
            build_workbook(Path(source))
    if isinstance(source, (bytes, bytearray)):
        source = io.BytesIO(source)

    try:
        sheets = pd.read_excel(source, sheet_name=None, engine="openpyxl")
    except Exception as exc:  # unreadable file / wrong format
        raise SchemaError(f"Could not read workbook: {exc}") from exc

    required_tabs = {"Parameters_Weights", "Airline_Master",
                     "Historical_KPIs", "Global_Ranking_Standards"}
    missing_tabs = required_tabs - set(sheets)
    if missing_tabs:
        raise SchemaError(f"Workbook is missing tab(s): {', '.join(sorted(missing_tabs))}.")

    if isinstance(source, io.BytesIO):
        source.seek(0)
    params_raw = pd.read_excel(source, sheet_name="Parameters_Weights",
                               header=None, engine="openpyxl")

    master, kpis, standards = (sheets["Airline_Master"], sheets["Historical_KPIs"],
                               sheets["Global_Ranking_Standards"])
    _require_columns(master, MASTER_COLUMNS, "Airline_Master")
    _require_columns(kpis, KPI_COLUMNS, "Historical_KPIs")
    _require_columns(standards, STANDARD_COLUMNS, "Global_Ranking_Standards")

    return AeroStratData(
        parameters=_parse_parameters(params_raw),
        master=master.dropna(subset=["IATA_Code"]).reset_index(drop=True),
        kpis=_impute(kpis[KPI_COLUMNS]),
        standards=standards.dropna(subset=["Standard_Name"]).reset_index(drop=True),
        source=str(source) if isinstance(source, (str, Path)) else "uploaded workbook",
    )


# --------------------------------------------------------------------------- #
# Scoring                                                                     #
# --------------------------------------------------------------------------- #
def normalize_value(value: float, lo: float, hi: float,
                    lower_is_better: bool = False) -> float:
    """Winsorized min-max scaling to 0-100; degenerate bounds score 50."""
    if hi == lo:
        return 50.0
    clipped = min(max(value, lo), hi)
    score = (clipped - lo) / (hi - lo) * 100.0
    return 100.0 - score if lower_is_better else score


def apply_overrides(params: Parameters,
                    overrides: dict[str, Any] | None) -> Parameters:
    """
    Return a copy of params with UI overrides applied. Supported keys:
    ``pillar_weights`` {pillar: %}, ``quadrant_thresholds`` {key: value}.
    The base parameters (and Excel file) are never mutated.
    """
    if not overrides:
        return params
    weights = dict(params.pillar_weights)
    weights.update({k: float(v) for k, v in
                    (overrides.get("pillar_weights") or {}).items()
                    if k in weights})
    thresholds = dict(params.quadrant_thresholds)
    thresholds.update({k: float(v) for k, v in
                       (overrides.get("quadrant_thresholds") or {}).items()
                       if k in thresholds})
    return Parameters(weights, params.sub_metrics, thresholds)


def score_airlines(data: AeroStratData, year: int,
                   overrides: dict[str, Any] | None = None,
                   regions: list[str] | None = None,
                   alliances: list[str] | None = None,
                   models: list[str] | None = None) -> pd.DataFrame:
    """
    Score every airline for ``year``. Returns one row per airline with
    pillar scores, Composite Strategic Index, matrix coordinates (default
    axes), quadrant archetype, rank, and the raw KPIs. Empty selections
    return an empty DataFrame with the expected columns.
    """
    params = apply_overrides(data.parameters, overrides)
    weights = params.normalized_weights()

    df = data.kpis[data.kpis["Year"] == year].merge(
        data.master, on="IATA_Code", how="inner")
    if regions:
        df = df[df["Region"].isin(regions)]
    if alliances:
        df = df[df["Alliance"].isin(alliances)]
    if models:
        df = df[df["Business_Model"].isin(models)]
    if df.empty:
        return df.assign(**{p: pd.Series(dtype=float) for p in PILLARS},
                         Composite_Score=pd.Series(dtype=float),
                         X_Coord=pd.Series(dtype=float),
                         Y_Coord=pd.Series(dtype=float),
                         Quadrant=pd.Series(dtype=str),
                         Rank=pd.Series(dtype=int))

    out = df.copy()
    for pillar in PILLARS:
        metrics = params.sub_metrics.get(pillar, {})
        total_w = sum(m["weight"] for m in metrics.values()) or 1.0
        score = pd.Series(0.0, index=out.index)
        for metric, cfg in metrics.items():
            if metric not in out.columns:
                continue
            norm = out[metric].astype(float).map(
                lambda v, c=cfg: normalize_value(v, c["min"], c["max"],
                                                 c["lower_is_better"]))
            score += norm * (cfg["weight"] / total_w)
        out[pillar] = score.clip(0, 100)

    out["Composite_Score"] = sum(
        out[p] * weights.get(p, 0.0) / 100.0 for p in PILLARS).clip(0, 100)
    out["X_Coord"] = axis_values(out, "Cost & Operational Efficiency")
    out["Y_Coord"] = axis_values(out, "Revenue Yield & Brand Premium")
    xt = params.quadrant_thresholds.get("X_Threshold", 50.0)
    yt = params.quadrant_thresholds.get("Y_Threshold", 50.0)
    out["Quadrant"] = [QUADRANT_LABELS[(x >= xt, y >= yt)]
                       for x, y in zip(out["X_Coord"], out["Y_Coord"])]
    out = out.sort_values("Composite_Score", ascending=False).reset_index(drop=True)
    out["Rank"] = np.arange(1, len(out) + 1)
    return out


def axis_values(scored: pd.DataFrame, axis_name: str) -> pd.Series:
    """Matrix coordinate for a named axis from a scored DataFrame."""
    if scored.empty:
        return pd.Series(dtype=float)
    if axis_name == "Composite Strategic Index":
        return scored["Composite_Score"]
    blend = AXIS_DEFINITIONS.get(axis_name, {})
    if not blend:
        return scored["Composite_Score"]
    total = sum(blend.values()) or 1.0
    return sum(scored[p] * w / total for p, w in blend.items()
               if p in scored.columns)


def score_all_years(data: AeroStratData,
                    overrides: dict[str, Any] | None = None) -> pd.DataFrame:
    """Score every year (for trajectory / bump charts)."""
    frames = [score_airlines(data, int(y), overrides)
              for y in sorted(data.kpis["Year"].unique())]
    frames = [f for f in frames if not f.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def data_quality_report(data: AeroStratData) -> pd.DataFrame:
    """Completeness audit per tab/column."""
    rows = []
    for tab, df in [("Airline_Master", data.master),
                    ("Historical_KPIs", data.kpis),
                    ("Global_Ranking_Standards", data.standards)]:
        for col in df.columns:
            total = len(df)
            present = int(df[col].notna().sum())
            rows.append({"Tab": tab, "Column": col, "Rows": total,
                         "Present": present,
                         "Completeness_%": round(present / total * 100, 1) if total else 0.0})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Persistence                                                                 #
# --------------------------------------------------------------------------- #
def save_parameters_to_excel(params: Parameters,
                             path: str | Path | None = None) -> Path:
    """
    Write pillar weights and quadrant thresholds back into the
    Parameters_Weights tab, preserving the rest of the workbook.
    On Streamlit Cloud the filesystem is ephemeral: the change lasts for
    the session/container only (noted in the UI and README).
    """
    from openpyxl import load_workbook as _load

    target = Path(path) if path else DEFAULT_WORKBOOK
    if not target.exists():
        from generate_excel_backend import build_workbook
        build_workbook(target)
    wb = _load(target)
    ws = wb["Parameters_Weights"]
    for row in ws.iter_rows():
        label = str(row[0].value).strip() if row[0].value is not None else ""
        if label in params.pillar_weights and len(row) > 1:
            row[1].value = round(float(params.pillar_weights[label]), 2)
        elif label in params.quadrant_thresholds and len(row) > 1:
            row[1].value = round(float(params.quadrant_thresholds[label]), 2)
    wb.save(target)
    return target


def export_report(data: AeroStratData, year: int,
                  overrides: dict[str, Any] | None = None) -> bytes:
    """Formatted multi-sheet executive export as xlsx bytes."""
    scored = score_airlines(data, year, overrides)
    history = score_all_years(data, overrides)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        cols = (["Rank", "IATA_Code", "Airline_Name", "Region", "Alliance",
                 "Business_Model", "Composite_Score"] + PILLARS +
                ["X_Coord", "Y_Coord", "Quadrant"])
        scored[[c for c in cols if c in scored.columns]].to_excel(
            writer, sheet_name=f"Scores_{year}", index=False)
        if not history.empty:
            history[["Year", "Rank", "IATA_Code", "Airline_Name",
                     "Composite_Score", "Quadrant"]].to_excel(
                writer, sheet_name="Scores_History", index=False)
        data.standards.to_excel(writer, sheet_name="Ranking_Standards", index=False)
        data_quality_report(data).to_excel(writer, sheet_name="Data_Quality", index=False)
    return buf.getvalue()
