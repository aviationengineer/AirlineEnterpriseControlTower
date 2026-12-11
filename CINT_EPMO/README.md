# StratFlow EPMO — Intake, Governance & Delivery Platform

Python (Streamlit) Enterprise Portfolio Management Office platform digitizing
the full project lifecycle: Lean Six Sigma intake → financial benefit case →
weighted stage-gate evaluation → dual sponsor/process-owner sign-off → active
DMAIC execution tracking.

**Branding themes** (from EPMO Strategic Transformation material): 3 Pillars
of CI&T — Unlock Potential, Increase Profitability, Achieve Excellence;
Golden Diamond collaboration (Finance, EPMO, Data & Analytics, Enabling
Units); Six Sigma belts Yellow/Green/Black; roadmap Day 90 framework →
Day 180 compliance & capability → Year 2 end state; implementation phases
Preparation & Vision Alignment → Operationalization & Change Management →
Full Enterprise Integration.

## Demo logins (username = password)

| Username | Password | Role |
|---|---|---|
| admin | admin | EPMO Administrator |
| manager | manager | EPMO Manager |
| sponsor | sponsor | Executive Sponsor |
| lead | lead | Black Belt Project Lead |
| specialist | specialist | CI Specialist |

Demo authentication only — replace with SSO/OIDC for real use.

## Screens

1. **Portfolio Registry & Executive Dashboard** — KPI cards, filters/search,
   master registry, Effort vs Impact matrix, stage-gate funnel.
2. **LSS Project Intake** — 3-step wizard: charter, problem/goal/SIPOC,
   CTQ/baseline DPMO-sigma/8 Wastes (DOWNTIME).
3. **Benefit & Business Case** — hard/soft benefits, auto NPV/ROI/payback/
   3-year gross, quarterly phasing Y1–Y3, finance-partner validation.
4. **Evaluation & Stage-Gate** — charter vs benefit side-by-side, weighted
   scoring 25/25/20/15/15 → composite 0–100 + priority tier, governance
   decisions, immutable audit log.
5. **Sponsor & Customer Acknowledgement** — dual digital sign-off; both
   signatures move the project to Approved / Active.
6. **Project Management & Execution** — DMAIC chevron + gate checklist,
   tasks, RAID log, projected vs actual benefit tracking.

End-to-end flow works in session: intake → registry → evaluation → sponsor
sign-off → PM workspace. Six seeded enterprise projects cover Draft,
Submitted, Under Evaluation, Pending Sponsor Sign-off, and two
Approved/Active.

## Architecture (all classes)

- `models.py` — dataclasses: Project, Charter, Sipoc, BenefitCase,
  Evaluation, SignOff, Task, RaidItem, AuditEntry, User + enums.
- `store.py` — PortfolioStore: CRUD, JSON persistence (`data/projects.json`,
  seed fallback), stage-gate/sign-off transitions, portfolio KPIs.
- `finance.py` — FinanceEngine: NPV, ROI, payback, 3-year benefit, phasing.
- `scoring.py` — ScoringEngine: weighted matrix → composite + tier.
- `auth.py` — AuthService: dummy users, role screen hints.
- `seed.py` — realistic seed portfolio.
- `app.py` — Streamlit UI (executive slate/navy/gold, high-contrast sidebar).

Persistence note: JSON file where writable; on Streamlit Cloud the
filesystem is ephemeral, so data resets to seed on reboot — session state
carries the live flow.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Qatar Airways expansion (2026-12-10, MRO added 2026-12-11)

- **Departments:** `departments.py` — 23 Qatar Airways departments /
  123 sub-departments (incl. Cargo, Qatar Aircraft Catering Company,
  Qatar Duty Free, Qatar Aviation Services, Qatar Executive, Qatar
  Airways Holidays, United Media International, Qatar Distribution
  Company). Shown on the dashboard and used as intake/filter options.
- **MRO:** "MRO — Maintenance, Repair & Overhaul" department with 18
  sub-departments in 5 groups (Line, Light & Outstation Maintenance;
  Base / Heavy Maintenance & Specialized Services; Component, Engine &
  Workshop MRO; Engineering, Airworthiness & CAMO; Planning, Supply
  Chain & Commercial Support), each with a tentative project
  (EPMO-2026-077 to -094; 9 Lean Six Sigma + 9 AI Adoption).
- **Portfolio:** 94 seeded projects — 48 Lean Six Sigma, 42 AI Adoption,
  4 LSS belt training programmes (Yellow, Green, Black, Master Black
  Belt) — every department has ≥3 projects. Estimated opportunity
  $106.22M/yr annual hard benefit, $282.63M 3-year net (illustrative).
  AI ideas benchmarked from
  industry examples (predictive maintenance, virtual agents, fuel/route
  and crew optimisation, Smart Gating, GenAI disruption messages, AI
  pricing, baggage prediction, cargo document AI, manual assistants).
  All opportunity $ figures are illustrative estimates.
- **Excel/CSV:** dashboard "Download Excel" generates
  `EPMO_Project_Registry.xlsx` (Project_Registry, Departments,
  Opportunities_Summary). Committed CSV masters in `data/`:
  `projects_registry.csv`, `departments.csv`,
  `opportunities_summary.csv` (binary xlsx is generated, not committed).
- Store merges new seed projects into existing `data/projects.json`
  without wiping user edits.
