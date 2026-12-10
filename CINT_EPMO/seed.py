"""Seed portfolio — 6 realistic enterprise projects across all stages."""
from __future__ import annotations

from models import (BenefitCase, Charter, Evaluation, Project, RaidItem,
                    SignOff, Sipoc, Stage, Task)
from finance import FinanceEngine
from scoring import ScoringEngine


def _finish(p: Project, scores: dict | None = None) -> Project:
    if not p.benefits.phasing:
        p.benefits.phasing = FinanceEngine.default_phasing(p.benefits)
    if scores:
        ScoringEngine.apply(p.evaluation, scores, reviewer="manager",
                            notes="Seed evaluation.")
    return p


def seed_projects() -> list[Project]:
    projects: list[Project] = []

    # 1 — Draft
    p = Project(project_id="EPMO-2026-001", stage=Stage.DRAFT.value,
                effort_score=2.5, impact_score=3.0)
    p.charter = Charter(
        title="Invoice-to-Pay Cycle Time Reduction", requestor="lead",
        business_unit="Finance", sponsor="VP Finance",
        process_owner="AP Manager", start_date="2027-01-15",
        end_date="2027-06-30", methodology="DMAIC",
        belt_required="Green Belt", belt_lead="Green Belt — A. Rahman",
        problem_statement="What: 18% of supplier invoices paid late. Where/when: "
                          "AP shared services, monthly close. Magnitude: "
                          "$420k/yr in late fees and lost early-pay discounts.",
        goal_statement="Reduce invoice cycle time from 23 to 10 days by "
                       "2027-06-30; late payments below 3%.",
        in_scope="PO and non-PO invoices, three-way match",
        out_of_scope="Treasury payment runs, supplier onboarding",
        sipoc=Sipoc("Suppliers, Procurement", "Invoices, POs, GRNs",
                    "Receive → match → approve → pay",
                    "Paid invoices, remittance advice",
                    "Suppliers, Finance, auditors"),
        ctq="On-time, accurate payment", baseline_dpmo=18200, sigma_level=2.4,
        cycle_time_days=23, process_capacity="14,000 invoices/month",
        wastes={"Waiting": "Approvals queue 9 days average",
                "Defects": "11% first-pass match failure",
                "Extra-Processing": "Duplicate manual keying"})
    p.benefits = BenefitCase(cost_reduction=420_000, cost_avoidance=80_000,
                             implementation_cost=150_000,
                             maintenance_cost=30_000, hours_saved=3_200,
                             cycle_time_reduction_pct=57,
                             error_reduction_pct=60, nps_lift=4,
                             finance_partner="Finance BP — J. Lee")
    p.log("lead", "Created", "Draft intake started.")
    projects.append(_finish(p))

    # 2 — Under Evaluation
    p = Project(project_id="EPMO-2026-002",
                stage=Stage.UNDER_EVALUATION.value,
                effort_score=4.0, impact_score=4.5)
    p.charter = Charter(
        title="Aircraft Turnaround Delay Reduction (Hub Operations)",
        requestor="specialist", business_unit="Operations",
        sponsor="VP Operations", process_owner="Hub Control Manager",
        start_date="2027-02-01", end_date="2027-10-31", methodology="DMAIC",
        belt_required="Black Belt", belt_lead="Black Belt — S. Okafor",
        problem_statement="What: 22% of hub departures delayed >15 min. "
                          "Where/when: main hub, evening bank. Magnitude: "
                          "1,900 delay minutes/month, ~$2.1M/yr knock-on cost.",
        goal_statement="Cut turnaround delay minutes 40% by 2027-10-31; "
                       "OTP +3 pts.",
        in_scope="Turnaround critical path: fuel, catering, cleaning, boarding",
        out_of_scope="ATC slots, weather disruption handling",
        sipoc=Sipoc("Fuel, catering, ground handling", "Aircraft, crew, loads",
                    "Arrival → service → boarding → pushback",
                    "On-time departure", "Passengers, network control"),
        ctq="On-time departure (D0/D15)", baseline_dpmo=22000, sigma_level=2.2,
        cycle_time_days=0.04, process_capacity="210 turns/day",
        wastes={"Waiting": "Fuel bowser waits avg 12 min",
                "Transportation": "Equipment staged across piers",
                "Motion": "Crew walking to remote stands"})
    p.benefits = BenefitCase(cost_reduction=1_400_000, revenue_uplift=700_000,
                             cost_avoidance=500_000,
                             implementation_cost=650_000,
                             maintenance_cost=120_000, hours_saved=5_600,
                             cycle_time_reduction_pct=25,
                             error_reduction_pct=35, nps_lift=6,
                             finance_partner="Finance BP — M. Chen",
                             finance_validated=True)
    p.log("specialist", "Submitted", "Intake + benefit case submitted.")
    p.log("manager", "Evaluation started", "EPMO review board.")
    projects.append(_finish(p, {"strategic_alignment": 5, "financial_roi": 5,
                                "feasibility": 3, "customer_impact": 5,
                                "resource_readiness": 3}))

    # 3 — Pending Sponsor Sign-off
    p = Project(project_id="EPMO-2026-003",
                stage=Stage.PENDING_SPONSOR.value,
                effort_score=3.5, impact_score=4.0)
    p.charter = Charter(
        title="Maintenance Parts Inventory Optimisation (MRO)",
        requestor="lead", business_unit="Engineering & Maintenance",
        sponsor="VP Engineering", process_owner="Supply Chain Manager",
        start_date="2027-01-01", end_date="2027-09-30",
        methodology="Lean Waste Elimination", belt_required="Black Belt",
        belt_lead="Black Belt — R. Patel",
        problem_statement="What: $38M slow-moving rotable inventory, 9% "
                          "stock-outs on AOG-critical parts. Magnitude: "
                          "$3.2M/yr carrying cost + AOG lease fees.",
        goal_statement="Release $8M working capital and halve AOG stock-outs "
                       "by 2027-09-30.",
        in_scope="Rotables planning, min/max, pooling",
        out_of_scope="Engine shop-visit contracts",
        sipoc=Sipoc("OEMs, repair vendors", "Parts, demand history",
                    "Forecast → stock → issue → repair loop",
                    "Available serviceable parts",
                    "Line maintenance, planning"),
        ctq="Part available at first demand", baseline_dpmo=9100,
        sigma_level=2.8, cycle_time_days=14,
        process_capacity="62,000 SKUs",
        wastes={"Inventory": "$38M slow-moving stock",
                "Waiting": "AOG waits avg 26 hrs",
                "Transportation": "Inter-station expedites weekly"})
    p.benefits = BenefitCase(cost_reduction=1_100_000, working_capital=8_000_000,
                             cost_avoidance=900_000,
                             implementation_cost=480_000,
                             maintenance_cost=90_000, hours_saved=2_400,
                             cycle_time_reduction_pct=40,
                             error_reduction_pct=45, nps_lift=2,
                             finance_partner="Finance BP — J. Lee",
                             finance_validated=True)
    p.signoff = SignOff(sponsor_name="VP Engineering",
                        sponsor_title="Vice President, Engineering",
                        sponsor_signed_at="2026-12-08T10:00:00",
                        sponsor_attested=True)
    p.log("manager", "Approved at stage-gate", "Routed to sponsor sign-off.",
          score=84.0)
    p.log("sponsor", "Sponsor signed", "Awaiting process-owner sign-off.")
    projects.append(_finish(p, {"strategic_alignment": 4, "financial_roi": 5,
                                "feasibility": 4, "customer_impact": 4,
                                "resource_readiness": 4}))

    # 4 — Approved / Active (Improve phase)
    p = Project(project_id="EPMO-2026-004", stage=Stage.APPROVED.value,
                dmaic_phase="Improve", effort_score=4.5, impact_score=5.0)
    p.charter = Charter(
        title="Digital Check-in & Bag-Drop Adoption (Customer Experience)",
        requestor="manager", business_unit="Customer Experience",
        sponsor="Chief Customer Officer", process_owner="Airport Ops Manager",
        start_date="2026-08-01", end_date="2027-04-30",
        methodology="DMADV", belt_required="Black Belt",
        belt_lead="Master Black Belt — E. Ullah",
        problem_statement="What: only 41% digital check-in; queue times "
                          "35 min peak. Magnitude: $2.8M/yr staffing + "
                          "NPS drag.",
        goal_statement="70% digital adoption, queue <10 min by 2027-04-30.",
        in_scope="App/web check-in, self bag-drop at 6 stations",
        out_of_scope="Loyalty programme redesign",
        sipoc=Sipoc("Passengers, DCS vendor", "Bookings, documents",
                    "Check-in → bag-drop → security",
                    "Boarding pass, tagged bags", "Passengers, airports"),
        ctq="Frictionless departure", baseline_dpmo=31000, sigma_level=2.0,
        cycle_time_days=0.02, process_capacity="48,000 pax/day",
        wastes={"Waiting": "35-min peak queues",
                "Non-Utilized Talent": "Agents on routine transactions",
                "Defects": "Bag-tag errors 1.8%"})
    p.benefits = BenefitCase(cost_reduction=1_900_000, revenue_uplift=1_200_000,
                             implementation_cost=1_100_000,
                             maintenance_cost=240_000, hours_saved=11_000,
                             cycle_time_reduction_pct=70,
                             error_reduction_pct=65, nps_lift=9,
                             finance_partner="Finance BP — M. Chen",
                             finance_validated=True,
                             realized_by_month={"2026-09": 62_000,
                                                "2026-10": 95_000,
                                                "2026-11": 141_000})
    p.signoff = SignOff("Chief Customer Officer", "CCO",
                        "2026-07-20T09:00:00", True,
                        "Airport Ops Manager", "Manager, Airport Operations",
                        "2026-07-21T09:00:00", True)
    p.tasks = [Task(title="Pilot self bag-drop — Station 1", owner="lead",
                    due_date="2026-12-20", pct_complete=80, phase="Improve"),
               Task(title="App check-in UX release 2", owner="specialist",
                    due_date="2027-01-15", pct_complete=45, phase="Improve"),
               Task(title="Control plan & SPC dashboard", owner="lead",
                    due_date="2027-03-01", pct_complete=10, phase="Control")]
    p.raid = [RaidItem(kind="Risk", description="Airport authority approval "
                       "for bag-drop footprint delayed",
                       severity="High", owner="manager",
                       mitigation="Weekly authority steering; fallback counters"),
              RaidItem(kind="Dependency", description="DCS vendor API release",
                       severity="Medium", owner="specialist",
                       mitigation="Contract milestone + test harness")]
    p.gate_checklist = {"Define: charter signed": True,
                        "Measure: baseline validated": True,
                        "Analyze: root causes confirmed": True,
                        "Improve: pilot results reviewed": False,
                        "Control: control plan in place": False}
    p.log("manager", "Approved / Active", "Both sign-offs captured.")
    projects.append(_finish(p, {"strategic_alignment": 5, "financial_roi": 4,
                                "feasibility": 4, "customer_impact": 5,
                                "resource_readiness": 4}))

    # 5 — Approved / Active (Measure phase)
    p = Project(project_id="EPMO-2026-005", stage=Stage.APPROVED.value,
                dmaic_phase="Measure", effort_score=3.0, impact_score=3.5)
    p.charter = Charter(
        title="Crew Roster Disruption Cost Reduction",
        requestor="lead", business_unit="Flight Operations",
        sponsor="VP Flight Operations", process_owner="Crew Planning Manager",
        start_date="2026-11-01", end_date="2027-07-31", methodology="DMAIC",
        belt_required="Green Belt", belt_lead="Green Belt — D. Novak",
        problem_statement="What: reserve call-outs 14% above plan. "
                          "Magnitude: $1.6M/yr overtime and hotel costs.",
        goal_statement="Reserve utilisation within 5% of plan by 2027-07-31.",
        in_scope="Reserve sizing, standby rules, fatigue screening",
        out_of_scope="CBA renegotiation",
        sipoc=Sipoc("Network planning, crew", "Pairings, availability",
                    "Roster → operate → recover",
                    "Crewed flights", "Operations control, crew"),
        ctq="Legal, rested crew on every flight", baseline_dpmo=12500,
        sigma_level=2.6, cycle_time_days=28,
        process_capacity="3,400 crew",
        wastes={"Waiting": "Standby crew idle then rushed",
                "Overproduction": "Over-reserving low-risk bases",
                "Defects": "Illegal roster publications 0.9%"})
    p.benefits = BenefitCase(cost_reduction=1_050_000, cost_avoidance=350_000,
                             implementation_cost=320_000,
                             maintenance_cost=70_000, hours_saved=1_800,
                             cycle_time_reduction_pct=20,
                             error_reduction_pct=50, nps_lift=1,
                             finance_partner="Finance BP — J. Lee",
                             finance_validated=True,
                             realized_by_month={"2026-11": 28_000})
    p.signoff = SignOff("VP Flight Operations", "VP, Flight Operations",
                        "2026-10-15T09:00:00", True,
                        "Crew Planning Manager", "Manager, Crew Planning",
                        "2026-10-16T09:00:00", True)
    p.tasks = [Task(title="Baseline reserve-demand analysis", owner="lead",
                    due_date="2026-12-31", pct_complete=65, phase="Measure"),
               Task(title="Fatigue-risk screen validation", owner="specialist",
                    due_date="2027-02-15", pct_complete=20, phase="Analyze")]
    p.raid = [RaidItem(kind="Issue", description="Historical disruption "
                       "data gaps pre-2025", severity="Medium", owner="lead",
                       mitigation="Proxy from delay codes; sensitivity range")]
    p.gate_checklist = {"Define: charter signed": True,
                        "Measure: baseline validated": False,
                        "Analyze: root causes confirmed": False,
                        "Improve: pilot results reviewed": False,
                        "Control: control plan in place": False}
    p.log("manager", "Approved / Active", "Both sign-offs captured.")
    projects.append(_finish(p, {"strategic_alignment": 4, "financial_roi": 4,
                                "feasibility": 3, "customer_impact": 3,
                                "resource_readiness": 4}))

    # 6 — Submitted (extra, feeds funnel)
    p = Project(project_id="EPMO-2026-006", stage=Stage.SUBMITTED.value,
                effort_score=2.0, impact_score=2.5)
    p.charter = Charter(
        title="Kaizen: Cargo Warehouse Picking Accuracy",
        requestor="specialist", business_unit="Cargo",
        sponsor="VP Cargo", process_owner="Warehouse Manager",
        start_date="2027-03-01", end_date="2027-05-31",
        methodology="Kaizen / Rapid Improvement",
        belt_required="Yellow Belt", belt_lead="Yellow Belt — T. Brooks",
        problem_statement="What: 3.1% mis-picks in cargo build-up. "
                          "Magnitude: $310k/yr rework and claims.",
        goal_statement="Mis-picks below 0.8% within one Kaizen cycle.",
        in_scope="Picking, labelling, build-up checks",
        out_of_scope="ULD fleet renewal",
        sipoc=Sipoc("Forwarders", "AWBs, freight",
                    "Receive → pick → build → load",
                    "Built ULDs", "Airlines, forwarders"),
        ctq="Right freight, right flight", baseline_dpmo=31000,
        sigma_level=2.0, cycle_time_days=1, process_capacity="900 t/day",
        wastes={"Defects": "3.1% mis-picks", "Motion": "Pickers criss-cross "
                "warehouse", "Transportation": "Double-handling to build area"})
    p.benefits = BenefitCase(cost_reduction=310_000, implementation_cost=45_000,
                             maintenance_cost=8_000, hours_saved=950,
                             cycle_time_reduction_pct=18,
                             error_reduction_pct=74, nps_lift=3,
                             finance_partner="Finance BP — M. Chen")
    p.log("specialist", "Submitted", "Kaizen intake submitted.")
    projects.append(_finish(p))
    return projects
