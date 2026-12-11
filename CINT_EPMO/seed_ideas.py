"""Structured idea bank: LSS + AI projects per Qatar Airways department.

Tuple: (title, sub_department, category, methodology, belt,
        annual_hard_benefit_$k, implementation_cost_$k, opportunity_note)
Categories: "Lean Six Sigma" | "AI Adoption" | "LSS Training".
Opportunity estimates are illustrative, benchmarked from industry
examples (Delta/Emirates predictive maintenance, Lufthansa/Air India/
IndiGo virtual agents, Alaska Flyways fuel optimisation, American
Smart Gating, United GenAI delay messages, Singapore/KLM crew &
schedule optimisation, AI revenue pricing, disruption rebooking,
baggage prediction, cargo document AI, manual knowledge assistants).
"""
from __future__ import annotations

LSS, AI, TRN = "Lean Six Sigma", "AI Adoption", "LSS Training"
DMAIC, DMADV, KAIZEN, LEAN, AGILE = ("DMAIC", "DMADV",
    "Kaizen / Rapid Improvement", "Lean Waste Elimination", "Hybrid Agile")
Y, G, B, M = "Yellow Belt", "Green Belt", "Black Belt", "Master Black Belt"

IDEAS: dict[str, list[tuple]] = {
"Flight Operations": [
 ("AI Flight Fuel & Route Optimisation (Flyways-style)", "Fuel Efficiency & Flight Performance", AI, AGILE, B, 4200, 900, "Wind/route/taxi optimisation cuts fuel burn 1-2% on long-haul sectors."),
 ("DMAIC: Dispatch Release & Flight Plan Accuracy", "Flight Dispatch & Operations Control", LSS, DMAIC, G, 650, 120, "Reduce flight-plan rework and departure delays from late releases."),
 ("AI Crew Pairing & Roster Optimisation", "Crew Planning & Rostering", AI, AGILE, B, 1800, 600, "Singapore/KLM-style optimisation: fewer deadheads, better fatigue balance."),
],
"Cabin Services": [
 ("Kaizen: Cabin Turnaround Service Readiness", "Inflight Service & Product", LSS, KAIZEN, G, 480, 60, "Standard work for cabin checks; fewer departure delays and defects."),
 ("AI Inflight Service Personalisation & Pre-order", "Inflight Entertainment & Connectivity", AI, AGILE, G, 950, 350, "Predict meal/amenity preferences; cut catering waste and lift NPS."),
 ("DMAIC: Cabin Defect Reporting & Closure Cycle", "Cabin Crew Management", LSS, DMAIC, G, 390, 80, "Close cabin defect loop faster; fewer repeat defects per 1,000 sectors."),
],
"Airport Services & Ground Handling": [
 ("AI Baggage Mishandling Prediction & Prevention", "Baggage Services", AI, DMAIC, B, 1600, 500, "Predict at-risk bags at Hamad hub; proactive re-flight and messaging."),
 ("AI Smart Gating & Taxi-Time Reduction", "Ramp Operations", AI, AGILE, B, 1100, 450, "American Smart Gating-style gate assignment cuts taxi and gate-wait time."),
 ("Lean: Check-in Queue & Counter Utilisation", "Check-in & Boarding (Hamad Intl / Outstations)", LSS, LEAN, G, 720, 90, "Queue simulation + counter staffing standard work at peak banks."),
],
"Engineering & Maintenance": [
 ("AI Predictive Maintenance — Component Failure Forecasting", "Components & Workshops", AI, DMAIC, M, 5200, 1400, "Delta/Emirates-style prediction: fewer AOG events, higher technician utilisation."),
 ("AI Maintenance Manual Knowledge Assistant (GenAI)", "Engineering Quality & Technical Records", AI, AGILE, B, 880, 300, "GenAI assistant over AMM/IPC manuals; faster troubleshooting, fewer errors."),
 ("DMAIC: Base Maintenance Check Turnaround Time", "Base / Heavy Maintenance", LSS, DMAIC, B, 2300, 400, "Critical-path and kitting improvements shorten C-check elapsed time."),
],
"Cargo & Logistics": [
 ("AI Cargo Capacity & Dynamic Pricing Optimisation", "Cargo Revenue Management", AI, AGILE, B, 2600, 700, "Forecast demand by lane/commodity; price belly + freighter capacity dynamically."),
 ("AI Cargo Document Processing (e-AWB / Customs OCR)", "Cargo Digital & e-AWB", AI, AGILE, G, 740, 280, "OCR + validation of AWBs/customs docs; fewer holds and manual keying."),
 ("Lean: Cargo Warehouse Build-up Flow (Value Stream)", "Cargo Operations & Warehousing", LSS, LEAN, G, 560, 110, "Value-stream redesign cuts build-up lead time and mis-builds."),
],
"Commercial — Sales & Marketing": [
 ("AI Marketing Mix & Campaign Optimisation", "Marketing & Brand", AI, AGILE, G, 1250, 380, "Attribution + budget optimisation across markets; lower cost per booking."),
 ("DMAIC: Corporate Account Onboarding Cycle Time", "Global Sales & Corporate Accounts", LSS, DMAIC, G, 430, 70, "Cut contract-to-ticketing lead time for corporate deals."),
 ("AI E-commerce Conversion & Abandoned-Booking Recovery", "E-commerce & Direct Sales", AI, AGILE, B, 1950, 520, "Personalised offers and recovery journeys lift direct-channel conversion."),
],
"Revenue Management & Network Planning": [
 ("AI Revenue Management Pricing (Continuous Pricing)", "Revenue Management & Pricing", AI, AGILE, M, 6800, 1600, "AI dynamic pricing by flight/date/channel; industry-proven RASK uplift."),
 ("AI Network Schedule Optimisation & Connectivity", "Network Planning & Scheduling", AI, AGILE, B, 3100, 800, "Bank structure and connection optimisation at Hamad hub."),
 ("DMAIC: Route Profitability Review Cadence", "Route Profitability & Analytics", LSS, DMAIC, G, 520, 90, "Standard route P&L pack and decision cycle; faster exit/fix calls."),
],
"Loyalty & Customer Experience": [
 ("AI Virtual Agent for Customer Care (Multilingual)", "Customer Care & Contact Centres", AI, AGILE, B, 1700, 550, "Lufthansa/Air India/IndiGo-style agent deflects routine contacts 24/7."),
 ("AI GenAI Disruption Messages & Proactive Rebooking", "Service Recovery & Complaints", AI, AGILE, B, 1450, 480, "United-style personalised delay messages + auto-rebooking options."),
 ("DMAIC: Privilege Club Tier & Miles Posting Accuracy", "Privilege Club (Loyalty)", LSS, DMAIC, G, 610, 130, "Reduce missing-miles claims and tier-review rework."),
],
"Finance": [
 ("AI Invoice Processing & AP Automation (IDP)", "Accounting & Reporting", AI, AGILE, G, 690, 240, "Intelligent document processing for invoices; touchless three-way match."),
 ("DMAIC: Month-End Close Cycle Reduction", "Financial Planning & Analysis", LSS, DMAIC, B, 840, 150, "Close from 8 to 4 days; earlier management decisions."),
 ("AI Revenue Accounting Leakage Detection", "Revenue Accounting", AI, DMAIC, B, 1320, 420, "ML detection of interline/proration leakage and unflown coupon value."),
],
"Human Resources & People": [
 ("AI Talent Screening & Crew Recruitment Funnel", "Talent Acquisition", AI, AGILE, G, 580, 220, "Screening and scheduling automation for high-volume cabin-crew hiring."),
 ("Lean: Employee Onboarding Lead Time", "HR Operations & Shared Services", LSS, LEAN, G, 350, 60, "Cut offer-to-productivity time; fewer onboarding defects."),
 ("DMAIC: Absenteeism & Roster Wellbeing Analytics", "Employee Experience & Engagement", LSS, DMAIC, G, 460, 80, "Root-cause absence hotspots; targeted wellbeing interventions."),
],
"IT, Digital, Data & AI": [
 ("AI Adoption — Enterprise GenAI Copilot Rollout", "AI & Automation (GenAI / ML)", AI, AGILE, M, 2400, 900, "Copilots for office, engineering and commercial teams with governance."),
 ("DMAIC: IT Incident Resolution & Problem Management", "IT Infrastructure & Cybersecurity", LSS, DMAIC, B, 920, 200, "Reduce MTTR and repeat incidents for operational systems."),
 ("AI Data Quality & Master Data Automation", "Data Engineering & Analytics", AI, DMAIC, G, 670, 260, "Automated DQ checks/lineage across commercial and ops data products."),
],
"Procurement & Supply Chain": [
 ("AI Supplier Risk & Contract Analytics", "Supplier Management & Contracts", AI, AGILE, G, 780, 300, "Contract clause extraction, spend analytics and supplier risk scoring."),
 ("Lean: Purchase Requisition-to-PO Lead Time", "Strategic Sourcing", LSS, LEAN, G, 410, 70, "Remove approval queues; catalogue buying for tail spend."),
 ("DMAIC: Inventory Accuracy & Cycle Counting", "Inventory & Materials Planning", LSS, DMAIC, G, 530, 100, "Raise inventory record accuracy; fewer stock-outs and expedites."),
],
"Safety, Security, Quality & Compliance": [
 ("AI Safety Report Triage & Hazard Prediction", "Flight Safety", AI, DMAIC, B, 600, 350, "NLP triage of safety reports; predict hazard trends earlier."),
 ("DMAIC: Audit Finding Closure Cycle Time", "Quality Assurance & Audits", LSS, DMAIC, G, 380, 60, "IOSA/internal audit findings closed on time, fewer repeats."),
 ("Kaizen: Security Screening Queue Flow (Crew/Staff)", "Aviation Security", LSS, KAIZEN, Y, 240, 40, "Crew/staff screening flow redesign at peak report times."),
],
"Corporate Affairs, Legal & Strategy": [
 ("AI Legal Contract Review Assistant", "Legal & Contracts", AI, AGILE, G, 490, 200, "GenAI first-pass contract review and obligation tracking."),
 ("Lean: EPMO Stage-Gate Governance Cycle Time", "Strategy & Transformation (EPMO)", LSS, LEAN, B, 720, 120, "Faster intake-to-decision cycle with standard business cases."),
 ("DMAIC: Corporate Communications Approval Process", "Corporate Communications & PR", LSS, DMAIC, Y, 210, 35, "Cut press/content approval lead time without quality loss."),
],
"Sustainability & Environment": [
 ("AI Fuel & Emissions Analytics (SAF Optimisation)", "Sustainable Aviation Fuel (SAF)", AI, AGILE, B, 980, 400, "Optimise SAF uplift by station/price; verified emissions reporting."),
 ("Lean: Cabin & Catering Waste Reduction", "Waste & Circular Economy", LSS, LEAN, G, 440, 90, "Segregation and return-catering redesign cuts landfill waste."),
 ("DMAIC: Carbon Reporting Data Quality (CORSIA/EU ETS)", "Carbon & Emissions Reporting", LSS, DMAIC, G, 360, 110, "Audit-ready emissions data with fewer manual reconciliations."),
],
"Qatar Aircraft Catering Company": [
 ("AI Catering Demand Forecasting & Waste Reduction", "Catering Production", AI, DMAIC, B, 1150, 380, "Forecast meals by flight/load; cut over-production and waste."),
 ("Lean: Catering Uplift & Truck Turnaround Flow", "Catering Logistics & Uplift", LSS, LEAN, G, 520, 80, "Standard uplift sequencing; fewer catering-caused delays."),
 ("DMAIC: Food Safety Non-Conformance Reduction", "Food Safety & Quality", LSS, DMAIC, G, 300, 60, "Reduce temperature/quality deviations across production lines."),
],
"Qatar Duty Free": [
 ("AI Retail Demand Forecasting & Assortment", "Merchandising & Buying", AI, AGILE, G, 860, 300, "Forecast by flight mix/nationality; better availability, less markdown."),
 ("AI Pre-order Personalisation & Retail Media", "Duty Free E-commerce / Pre-order", AI, AGILE, G, 640, 240, "Personalised pre-order offers tied to itinerary and Privilege Club."),
 ("Kaizen: Duty Free Checkout Queue & Conversion", "Retail Operations (Hamad Intl)", LSS, KAIZEN, Y, 330, 50, "Queue and staffing kaizen at peak departure banks."),
],
"Qatar Executive": [
 ("DMAIC: Charter Quote-to-Confirmation Cycle", "Private Jet Charter Sales", LSS, DMAIC, G, 470, 80, "Faster, error-free charter quoting for VIP clients."),
 ("AI VIP Client Preference & Trip Personalisation", "VIP Client Services", AI, AGILE, G, 390, 180, "Preference profiles and proactive trip customisation."),
 ("Lean: Executive Aircraft Turnaround Readiness", "Executive Flight Operations", LSS, LEAN, G, 280, 45, "Standard readiness checks; on-time VIP departures."),
],
"Qatar Airways Holidays & Destination": [
 ("AI Holiday Package Dynamic Pricing & Bundling", "Holiday Packages & Tours", AI, AGILE, G, 720, 260, "Dynamic flight+hotel bundling for stopover and holidays demand."),
 ("DMAIC: Stopover Programme Conversion Funnel", "Stopover Programme", LSS, DMAIC, G, 540, 90, "Lift transit-to-stopover conversion at Hamad hub."),
 ("Kaizen: Tour Operations Supplier Confirmation", "Destination Management (Discover Qatar)", LSS, KAIZEN, Y, 190, 30, "Faster supplier confirmations, fewer guest-impacting errors."),
],
"Operations Control & Hub Management": [
 ("AI Disruption Recovery & Network Re-optimisation", "Disruption Management & Recovery", AI, AGILE, M, 2900, 850, "Optimise aircraft/crew/passenger recovery during hub disruption."),
 ("DMAIC: Hub Bank Connection Success Rate", "Hub Control Centre (Hamad Intl)", LSS, DMAIC, B, 1240, 220, "Raise minimum-connect success; fewer misconnects and hotel costs."),
 ("AI Turnaround Milestone Prediction (A-CDM)", "Turnaround Management", AI, DMAIC, B, 1050, 420, "Predict off-block time from turnaround milestones; earlier intervention."),
],
"Medical & Occupational Health": [
 ("AI Crew Fatigue Risk Analytics", "Crew Health & Fatigue Management", AI, DMAIC, B, 550, 300, "Fatigue-risk scoring from roster/ops data; targeted mitigations."),
 ("Lean: Crew Medical Certification Lead Time", "Aviation Medicine", LSS, LEAN, Y, 180, 30, "Cut medical renewal cycle; fewer roster disruptions."),
 ("DMAIC: Occupational Injury Rate Reduction", "Occupational Health & Safety", LSS, DMAIC, G, 320, 70, "Root-cause ramp/workshop injuries; safer ground operations."),
],
"Properties, Facilities & Engineering Projects": [
 ("AI Building Energy Optimisation (Facilities)", "Energy & Utilities Management", AI, AGILE, G, 610, 280, "HVAC/energy optimisation across HQ, hangars and facilities."),
 ("Lean: Facilities Work-Order Cycle Time", "Facilities Management", LSS, LEAN, Y, 230, 40, "Faster reactive maintenance closure, higher first-time fix."),
 ("DMAIC: Capital Project Cost & Schedule Variance", "Capital Projects & Construction", LSS, DMAIC, B, 890, 160, "Stage-gate controls cut overruns on facilities projects."),
],
}

# Ehsan's favourite: Lean Six Sigma belt training programmes
TRAINING_IDEAS: list[tuple] = [
 ("Lean Six Sigma Yellow Belt Training & Certification Programme",
  "Learning & Development", TRN, DMADV, Y, 650, 180,
  "Train 500+ staff/yr in basic data collection and process improvement; "
  "each cohort delivers kaizen wins in home departments."),
 ("Lean Six Sigma Green Belt Training & Certification Programme",
  "Learning & Development", TRN, DMADV, G, 1850, 420,
  "200 Green Belts/yr leading DMAIC projects; certified project savings "
  "tracked in EPMO registry (benefit = portfolio of GB projects)."),
 ("Lean Six Sigma Black Belt Training & Certification Programme",
  "Learning & Development", TRN, DMADV, B, 3200, 650,
  "40 Black Belts/yr leading enterprise DMAIC/DMADV and mentoring Green "
  "Belts; benefit = BB-led project portfolio."),
 ("Lean Six Sigma Master Black Belt Training & Certification Programme",
  "Learning & Development", TRN, DMADV, M, 2100, 500,
  "Master Black Belt academy: strategy deployment, coaching, curriculum "
  "and governance of the enterprise LSS programme."),
]
TRAINING_DEPARTMENT = "Human Resources & People"

# Qatar Airways MRO — tentative projects, one per MRO sub-department
# (structure/descriptions supplied 2026-12-11; $ illustrative).
# Appended after training in seed.py so IDs continue EPMO-2026-077+.
MRO_DEPARTMENT = "MRO — Maintenance, Repair & Overhaul"
MRO_IDEAS: list[tuple] = [
 # 1. Line, Light & Outstation Maintenance
 ("DMAIC: Line Maintenance Turnaround Defect Rectification",
  "Line Maintenance (MRO)", LSS, DMAIC, B, 1150, 220,
  "Transit/turnaround servicing and overnight checks: cut defect "
  "rectification time and technical delays on active flights."),
 ("Lean: Light Check & Outstation Maintenance Standard Work",
  "Light Maintenance & Outstations", LSS, LEAN, G, 680, 110,
  "Scheduled light checks and station support across outstations: "
  "standard work packs, spares/tooling positioning, fewer AOG waits."),
 ("AI Cabin & IFE Fault Prediction and First-Time-Fix",
  "Cabin & IFE Maintenance", AI, DMAIC, G, 920, 300,
  "Predict cabin/IFE failures from defect history; pre-position parts "
  "and raise first-time-fix rate for cabin equipment and IFE systems."),
 ("AI Repeat-Defect Prediction & Defect Control Prioritisation",
  "Defect Control", AI, DMAIC, B, 1350, 520,
  "Tracking/troubleshooting fault resolution across operating aircraft: "
  "ML flags repeat defects and prioritises rectification before delays."),
 # 2. Base / Heavy Maintenance & Specialized Services
 ("DMAIC: Heavy Maintenance Non-Routine Findings & Hangar TAT",
  "Heavy Maintenance", LSS, DMAIC, B, 1900, 420,
  "Major hangar checks, structural inspections and airframe work: "
  "faster non-routine finding disposition shortens check turnaround."),
 ("Kaizen: Specialized Services Dispatch & Team Utilisation",
  "Specialized Services", LSS, KAIZEN, G, 540, 80,
  "Dedicated technical support/specialty teams: dispatch standard work "
  "raises utilisation and cuts waiting time for specialist tasks."),
 # 3. Component, Engine & Workshop MRO
 ("DMAIC: Engine Shop Test-Cell Throughput & Queue Reduction",
  "Engine Shop / Engine MRO", LSS, DMAIC, B, 1500, 350,
  "Engine maintenance, testing and overhaul support: debottleneck "
  "test-cell scheduling and build/test queues to lift throughput."),
 ("AI Avionics Workshop No-Fault-Found & Bench-Test Analytics",
  "Avionics Workshops", AI, DMAIC, G, 760, 260,
  "Testing/repair of avionics and electronic units: predict "
  "no-fault-found outcomes and target bench-test capacity."),
 ("Lean: Wheels and Brakes Workshop Turnaround Time",
  "Wheels and Brakes Workshop", LSS, LEAN, G, 890, 140,
  "Inspection, servicing and overhaul of wheel/brake assemblies: "
  "cell layout and kitting cut turnaround and rotable pool needs."),
 ("DMAIC: Heat Exchanger & Specialty Component Repair Flow",
  "Heat Exchanger & Specialty Component Shops", LSS, DMAIC, G, 620, 100,
  "In-house cleaning, inspection, repair and testing of specialised "
  "components (e.g. air-to-air heat exchangers): less rework/scrap."),
 ("AI Cabin Modification Planning & Kit Configuration",
  "Cabin & Modification Services", AI, AGILE, G, 710, 240,
  "Off-wing cabin component repair, refurbishment and aircraft "
  "modifications: AI kit/configuration planning cuts mod downtime."),
 # 4. Engineering, Airworthiness & CAMO
 ("AI Engineering Repair-Scheme & Technical Support Assistant",
  "Engineering & Technical", AI, AGILE, B, 980, 320,
  "Aircraft systems engineering, modifications and repair engineering: "
  "GenAI assistant over repair schemes/technical records speeds answers."),
 ("AI CAMO Airworthiness Directive Compliance Automation",
  "Airworthiness / CAMO", AI, AGILE, B, 1240, 380,
  "Continuing airworthiness management: automate AD/SB applicability "
  "assessment, maintenance-programme compliance and regulatory tracking."),
 ("DMAIC: MRO Quality Audit Findings & Inspection Escapes",
  "Quality & Safety / Compliance", LSS, DMAIC, G, 580, 90,
  "Regulatory adherence, QA and inspection standards: reduce repeat "
  "audit findings and inspection escapes across maintenance areas."),
 # 5. Planning, Supply Chain & Commercial Support
 ("AI Production Planning — Work-Package & Man-Hour Optimisation",
  "Production Planning", AI, AGILE, B, 1400, 550,
  "Scheduling maintenance events, work packages, man-hour capacity "
  "and turnaround times (TAT): optimise hangar/line capacity loading."),
 ("Lean: Parts Induction & Quarantine Lead-Time Reduction",
  "Supply Chain & Materials / Parts Induction", LSS, LEAN, G, 840, 130,
  "Sourcing, incoming inspection, quarantine controls and stock "
  "induction: cut parts quarantine lead time without compliance loss."),
 ("AI MRO Commercial Quoting & Variation Prediction",
  "MRO Commercial & Customer Operations", AI, AGILE, G, 960, 300,
  "Third-party MRO contracts/customer accounts: predict work-package "
  "cost and variations for faster, more accurate quoting."),
 ("AI Maintenance Cost, Billing & Variation Anomaly Detection",
  "Maintenance Finance & Ops Coordination", AI, DMAIC, G, 780, 260,
  "Cost control and billing/variation tracking aligned with flight "
  "operations: flag cost anomalies and unbilled variation work early."),
]
