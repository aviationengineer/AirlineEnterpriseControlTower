"""SheetLoader (live Google Sheet -> CSV fallback) + KpiEngine + Excel export."""
from __future__ import annotations

import csv
import io
from pathlib import Path
from urllib.parse import quote

import pandas as pd

from models import ANCHORS, DATA_TABS, SHEET_ID, TABS, CompanyProfileData, Kpis

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"


def _num(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series.astype(str).str.replace(r"[$,%\s]", "", regex=True)
        .replace({"": None, "nan": None, "None": None}),
        errors="coerce").fillna(0.0)


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.loc[:, [c for c in df.columns if c and not c.startswith("Unnamed")]]
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].fillna("").astype(str).str.strip()
    # Drop fully-empty rows
    if len(df):
        df = df[df.apply(lambda r: any(str(v).strip() for v in r), axis=1)]
    return df.reset_index(drop=True)


def _parse_gviz_csv(text: str, tab: str) -> pd.DataFrame:
    """Parse gviz CSV export: title row, blank row, then real headers."""
    rows = list(csv.reader(io.StringIO(text)))
    anchor = ANCHORS[tab]
    header_idx = None
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row]
        if anchor in cells or (tab == "README_Data_Model" and cells and cells[0] == "Purpose"):
            header_idx = i
            break
    if header_idx is None:
        raise ValueError(f"Header anchor {anchor!r} not found in {tab} export")
    if tab == "README_Data_Model":
        data = [r[:2] for r in rows[header_idx:] if r and r[0].strip()]
        return _clean(pd.DataFrame(data, columns=["Key", "Value"]))
    header = [c.strip() for c in rows[header_idx]]
    while header and not header[-1]:
        header.pop()
    data = []
    for r in rows[header_idx + 1:]:
        vals = (r + [""] * len(header))[:len(header)]
        if any(v.strip() for v in vals):
            data.append(vals)
    return _clean(pd.DataFrame(data, columns=header))


class SheetLoader:
    """Try live Google Sheets CSV export per tab; fall back to data/*.csv."""

    def __init__(self, sheet_id: str = SHEET_ID, data_dir: Path = DATA_DIR,
                 timeout: int = 10):
        self.sheet_id = sheet_id
        self.data_dir = Path(data_dir)
        self.timeout = timeout

    def _live_tab(self, tab: str) -> pd.DataFrame:
        import requests
        url = (f"https://docs.google.com/spreadsheets/d/{self.sheet_id}"
               f"/gviz/tq?tqx=out:csv&sheet={quote(tab)}")
        resp = requests.get(url, timeout=self.timeout)
        resp.raise_for_status()
        text = resp.text
        # Not-shared sheets return an HTML sign-in page, not CSV.
        if text.lstrip().lower().startswith(("<!doctype", "<html")):
            raise ValueError(f"{tab}: sheet not publicly readable (HTML returned)")
        return _parse_gviz_csv(text, tab)

    def load_live(self) -> CompanyProfileData:
        tables = {tab: self._live_tab(tab) for tab in TABS}
        if tables["Companies"].empty:
            raise ValueError("Live sheet returned no companies")
        return CompanyProfileData(tables, source="Live Google Sheet", live=True)

    def load_fallback(self) -> CompanyProfileData:
        tables = {}
        for tab in TABS:
            path = self.data_dir / f"{tab}.csv"
            tables[tab] = _clean(pd.read_csv(path, dtype=str, keep_default_na=False)) \
                if path.exists() else pd.DataFrame()
        return CompanyProfileData(tables, source="Committed CSV fallback", live=False)

    def load(self, prefer_live: bool = True) -> CompanyProfileData:
        if prefer_live:
            try:
                return self.load_live()
            except Exception:
                pass  # not shared / offline -> committed CSVs
        return self.load_fallback()


class KpiEngine:
    """Counts, pipeline, PO/invoice totals, breakdowns. Recomputes formulas."""

    def __init__(self, data: CompanyProfileData):
        self.data = data

    def _col(self, df: pd.DataFrame, name: str) -> pd.Series:
        return _num(df[name]) if name in df.columns else pd.Series(dtype=float)

    def sales_enriched(self) -> pd.DataFrame:
        df = self.data.sales.copy()
        if df.empty:
            return df
        est = self._col(df, "Estimated_Value_CAD")
        prob = self._col(df, "Probability_%")
        weighted = self._col(df, "Weighted_Value_CAD")
        # Sheet formulas export as values or blanks; recompute when missing.
        df["_estimated"] = est
        df["_weighted"] = weighted.where(weighted != 0, est * prob / 100.0)
        return df

    def compute(self) -> Kpis:
        d = self.data
        sales = self.sales_enriched()
        po = d.purchase_orders
        po_total = self._col(po, "Total_CAD")
        if po_total.sum() == 0 and len(po):
            po_total = self._col(po, "Amount_CAD") + self._col(po, "Tax_CAD")
        inv = d.invoices
        invoiced = self._col(inv, "Total_CAD")
        if invoiced.sum() == 0 and len(inv):
            invoiced = self._col(inv, "Amount_CAD") + self._col(inv, "Tax_CAD")
        paid = self._col(inv, "Paid_CAD")
        balance = self._col(inv, "Balance_CAD")
        outstanding = balance.sum() if balance.sum() != 0 else invoiced.sum() - paid.sum()
        return Kpis(
            companies=len(d.companies), contacts=len(d.contacts),
            projects=len(d.projects),
            pipeline_estimated_cad=float(sales["_estimated"].sum()) if len(sales) else 0.0,
            pipeline_weighted_cad=float(sales["_weighted"].sum()) if len(sales) else 0.0,
            po_total_cad=float(po_total.sum()),
            invoiced_cad=float(invoiced.sum()), paid_cad=float(paid.sum()),
            outstanding_cad=float(outstanding),
        )

    @staticmethod
    def counts(df: pd.DataFrame, column: str) -> pd.DataFrame:
        if df.empty or column not in df.columns:
            return pd.DataFrame(columns=[column, "Count"])
        out = (df[column].replace("", "(blank)").value_counts()
               .rename_axis(column).reset_index(name="Count"))
        return out

    def sales_by_service(self) -> pd.DataFrame:
        df = self.sales_enriched()
        if df.empty or "Service_Type" not in df.columns:
            return pd.DataFrame(columns=["Service_Type", "Opportunities",
                                         "Estimated_CAD", "Weighted_CAD"])
        return (df.groupby("Service_Type")
                .agg(Opportunities=("Service_Type", "size"),
                     Estimated_CAD=("_estimated", "sum"),
                     Weighted_CAD=("_weighted", "sum"))
                .reset_index())

    def potential_work(self) -> pd.DataFrame:
        """Split ';'-separated Potential_Work across companies + projects."""
        items: list[str] = []
        for df in (self.data.companies, self.data.projects):
            if "Potential_Work" in df.columns:
                for v in df["Potential_Work"]:
                    items += [p.strip() for p in str(v).split(";") if p.strip()]
        if not items:
            return pd.DataFrame(columns=["Potential_Work", "Count"])
        return (pd.Series(items).value_counts()
                .rename_axis("Potential_Work").reset_index(name="Count"))


def workbook_bytes(data: CompanyProfileData) -> bytes:
    """Rebuild the Excel workbook (all tabs) for download."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for tab in TABS:
            df = data.table(tab)
            df.to_excel(writer, sheet_name=tab[:31], index=False)
    return buf.getvalue()
