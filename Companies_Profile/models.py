"""Data model for Companies Profile dashboard."""
from __future__ import annotations
from dataclasses import dataclass, field
import pandas as pd

SHEET_ID = "1RPohM7B5pgYkvnibx-dxNNHgg9UG_dUOGdQ_UTd2oz8"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit"
TABS = ["README_Data_Model", "Companies", "Contacts", "Projects",
        "Sales", "Purchase_Orders", "Invoices"]
DATA_TABS = TABS[1:]
# Anchor column used to locate the real header row in gviz CSV exports
# (exports include a title row + blank row above the headers).
ANCHORS = {
    "README_Data_Model": "Purpose",
    "Companies": "Company_ID",
    "Contacts": "Contact_ID",
    "Projects": "Project_ID",
    "Sales": "Sale_ID",
    "Purchase_Orders": "PO_ID",
    "Invoices": "Invoice_ID",
}


@dataclass
class CompanyProfileData:
    """All tabs as DataFrames plus provenance."""
    tables: dict[str, pd.DataFrame]
    source: str = "Committed CSV fallback"
    live: bool = False

    def table(self, name: str) -> pd.DataFrame:
        return self.tables.get(name, pd.DataFrame())

    @property
    def companies(self): return self.table("Companies")
    @property
    def contacts(self): return self.table("Contacts")
    @property
    def projects(self): return self.table("Projects")
    @property
    def sales(self): return self.table("Sales")
    @property
    def purchase_orders(self): return self.table("Purchase_Orders")
    @property
    def invoices(self): return self.table("Invoices")


@dataclass
class Kpis:
    companies: int = 0
    contacts: int = 0
    projects: int = 0
    pipeline_estimated_cad: float = 0.0
    pipeline_weighted_cad: float = 0.0
    po_total_cad: float = 0.0
    invoiced_cad: float = 0.0
    paid_cad: float = 0.0
    outstanding_cad: float = 0.0
    extra: dict = field(default_factory=dict)
