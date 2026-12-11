"""Qatar Airways Group department & sub-department taxonomy.

Illustrative structure assembled from Qatar Airways Group divisions /
subsidiaries (Cargo, Qatar Aircraft Catering Company, Qatar Airways
Holidays, United Media International, Qatar Duty Free, Qatar Aviation
Services, Qatar Distribution Company, Qatar Executive) and core airline
functions. Estimates in this platform are illustrative, not company data.
"""
from __future__ import annotations

# department -> sub-departments
DEPARTMENTS: dict[str, list[str]] = {
    "Flight Operations": ["Flight Crew (Pilots)", "Flight Dispatch & Operations Control",
                          "Crew Planning & Rostering", "Flight Training & Standards",
                          "Fuel Efficiency & Flight Performance"],
    "Cabin Services": ["Cabin Crew Management", "Inflight Service & Product",
                       "Cabin Crew Training", "Inflight Entertainment & Connectivity",
                       "Uniforms & Crew Welfare"],
    "Airport Services & Ground Handling": ["Check-in & Boarding (Hamad Intl / Outstations)",
                                           "Ramp Operations", "Baggage Services",
                                           "Lounges & Premium Services",
                                           "Qatar Aviation Services (Ground Handling)"],
    "Engineering & Maintenance": ["Line Maintenance", "Base / Heavy Maintenance",
                                  "Components & Workshops", "Maintenance Planning & Control",
                                  "Engineering Quality & Technical Records"],
    # Qatar Airways MRO (Maintenance, Repair & Overhaul) — 5 groups,
    # 18 sub-departments (structure supplied 2026-12-11). Group noted
    # in comments; "Line Maintenance" carries an (MRO) suffix because
    # the name already exists under Engineering & Maintenance.
    "MRO — Maintenance, Repair & Overhaul": [
        # 1. Line, Light & Outstation Maintenance
        "Line Maintenance (MRO)", "Light Maintenance & Outstations",
        "Cabin & IFE Maintenance", "Defect Control",
        # 2. Base / Heavy Maintenance & Specialized Services
        "Heavy Maintenance", "Specialized Services",
        # 3. Component, Engine & Workshop MRO
        "Engine Shop / Engine MRO", "Avionics Workshops",
        "Wheels and Brakes Workshop",
        "Heat Exchanger & Specialty Component Shops",
        "Cabin & Modification Services",
        # 4. Engineering, Airworthiness & CAMO
        "Engineering & Technical", "Airworthiness / CAMO",
        "Quality & Safety / Compliance",
        # 5. Planning, Supply Chain & Commercial Support
        "Production Planning",
        "Supply Chain & Materials / Parts Induction",
        "MRO Commercial & Customer Operations",
        "Maintenance Finance & Ops Coordination"],
    "Cargo & Logistics": ["Qatar Airways Cargo — Commercial", "Cargo Operations & Warehousing",
                          "Cargo Revenue Management", "Special Products (Pharma, Perishables, Live Animals)",
                          "Cargo Digital & e-AWB"],
    "Commercial — Sales & Marketing": ["Global Sales & Corporate Accounts", "Marketing & Brand",
                                       "E-commerce & Direct Sales", "Alliances & Partnerships (oneworld)",
                                       "Qatar Airways Holidays"],
    "Revenue Management & Network Planning": ["Revenue Management & Pricing", "Network Planning & Scheduling",
                                              "Fleet Planning", "Route Profitability & Analytics",
                                              "Codeshare & Interline"],
    "Loyalty & Customer Experience": ["Privilege Club (Loyalty)", "Customer Care & Contact Centres",
                                      "Customer Experience Design", "Service Recovery & Complaints",
                                      "Digital Customer Channels (App / Web)"],
    "Finance": ["Financial Planning & Analysis", "Accounting & Reporting", "Treasury",
                "Revenue Accounting", "Procurement Finance & Cost Control"],
    "Human Resources & People": ["Talent Acquisition", "Learning & Development",
                                 "Compensation & Benefits", "Employee Experience & Engagement",
                                 "HR Operations & Shared Services"],
    "IT, Digital, Data & AI": ["IT Infrastructure & Cybersecurity", "Digital Product & Engineering",
                               "Data Engineering & Analytics", "AI & Automation (GenAI / ML)",
                               "Enterprise Systems (ERP, Crew, MRO IT)"],
    "Procurement & Supply Chain": ["Strategic Sourcing", "Supplier Management & Contracts",
                                   "Logistics & Warehousing", "Inventory & Materials Planning",
                                   "Qatar Distribution Company"],
    "Safety, Security, Quality & Compliance": ["Flight Safety", "Aviation Security",
                                               "Quality Assurance & Audits", "Regulatory Compliance (QCAA / EASA / IOSA)",
                                               "Emergency Response & Business Continuity"],
    "Corporate Affairs, Legal & Strategy": ["Legal & Contracts", "Government & Regulatory Affairs",
                                            "Corporate Communications & PR", "Strategy & Transformation (EPMO)",
                                            "United Media International"],
    "Sustainability & Environment": ["Sustainable Aviation Fuel (SAF)", "Carbon & Emissions Reporting",
                                     "Waste & Circular Economy", "Community & CSR",
                                     "Environmental Compliance"],
    "Qatar Aircraft Catering Company": ["Catering Production", "Menu Design & Culinary",
                                        "Catering Logistics & Uplift", "Food Safety & Quality",
                                        "Catering Procurement"],
    "Qatar Duty Free": ["Retail Operations (Hamad Intl)", "Merchandising & Buying",
                        "Duty Free E-commerce / Pre-order", "Retail Marketing & Promotions",
                        "Retail Supply Chain"],
    "Qatar Executive": ["Private Jet Charter Sales", "Executive Flight Operations",
                        "VIP Client Services", "Executive Maintenance Coordination"],
    "Qatar Airways Holidays & Destination": ["Holiday Packages & Tours", "Destination Management (Discover Qatar)",
                                             "Hotel & Ground Product Contracting", "Stopover Programme"],
    "Operations Control & Hub Management": ["Hub Control Centre (Hamad Intl)", "Disruption Management & Recovery",
                                            "Slot & Airport Coordination", "Turnaround Management"],
    "Medical & Occupational Health": ["Aviation Medicine", "Crew Health & Fatigue Management",
                                      "Occupational Health & Safety", "Medical Services & Clinics"],
    "Properties, Facilities & Engineering Projects": ["Facilities Management", "Real Estate & Properties",
                                                      "Capital Projects & Construction", "Energy & Utilities Management"],
}

DEPARTMENT_NAMES: list[str] = list(DEPARTMENTS)


def sub_departments(department: str) -> list[str]:
    return DEPARTMENTS.get(department, [])


def taxonomy_rows() -> list[dict]:
    return [{"Department": d, "Sub-Department": s}
            for d, subs in DEPARTMENTS.items() for s in subs]
