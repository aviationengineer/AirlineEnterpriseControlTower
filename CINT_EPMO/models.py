"""Domain models for StratFlow EPMO — dataclasses + enums (all classes)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import date, datetime
from enum import Enum


class Stage(str, Enum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    UNDER_EVALUATION = "Under Evaluation"
    PENDING_SPONSOR = "Pending Sponsor Sign-off"
    APPROVED = "Approved / Active"
    ON_HOLD = "On Hold"
    REJECTED = "Rejected"


class Methodology(str, Enum):
    DMAIC = "DMAIC"
    DMADV = "DMADV"
    KAIZEN = "Kaizen / Rapid Improvement"
    LEAN_WASTE = "Lean Waste Elimination"
    HYBRID_AGILE = "Hybrid Agile"


class Belt(str, Enum):
    YELLOW = "Yellow Belt"
    GREEN = "Green Belt"
    BLACK = "Black Belt"
    MASTER_BLACK = "Master Black Belt"


class Tier(str, Enum):
    TIER1 = "Tier 1 Strategic"
    TIER2 = "Tier 2 Operational"
    TIER3 = "Tier 3 Local"
    UNRATED = "Unrated"


WASTES = ["Defects", "Overproduction", "Waiting", "Non-Utilized Talent",
          "Transportation", "Inventory", "Motion", "Extra-Processing"]
DMAIC_PHASES = ["Define", "Measure", "Analyze", "Improve", "Control",
                "Benefits Realized"]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class User:
    username: str
    password: str  # demo only: username == password
    role: str
    display_name: str
    screens: list[str] = field(default_factory=list)


@dataclass
class Sipoc:
    suppliers: str = ""
    inputs: str = ""
    process: str = ""
    outputs: str = ""
    customers: str = ""


@dataclass
class Charter:
    title: str = ""
    requestor: str = ""
    business_unit: str = ""
    department: str = ""        # Qatar Airways department (taxonomy)
    sub_department: str = ""
    category: str = "Lean Six Sigma"  # Lean Six Sigma | AI Adoption | LSS Training
    sponsor: str = ""
    process_owner: str = ""
    start_date: str = ""
    end_date: str = ""
    methodology: str = Methodology.DMAIC.value
    belt_required: str = Belt.GREEN.value
    belt_lead: str = ""
    problem_statement: str = ""
    goal_statement: str = ""
    in_scope: str = ""
    out_of_scope: str = ""
    sipoc: Sipoc = field(default_factory=Sipoc)
    ctq: str = ""
    baseline_dpmo: float = 0.0
    sigma_level: float = 3.0
    cycle_time_days: float = 0.0
    process_capacity: str = ""
    wastes: dict[str, str] = field(default_factory=dict)  # waste -> impact note


@dataclass
class BenefitCase:
    cost_reduction: float = 0.0        # annual hard benefits ($)
    cost_avoidance: float = 0.0
    revenue_uplift: float = 0.0
    working_capital: float = 0.0       # one-off Year-1 release
    implementation_cost: float = 0.0   # one-off CapEx / project cost
    maintenance_cost: float = 0.0      # annual ongoing
    hours_saved: float = 0.0
    cycle_time_reduction_pct: float = 0.0
    error_reduction_pct: float = 0.0
    nps_lift: float = 0.0
    risk_reduction: str = ""
    finance_partner: str = ""
    finance_validated: bool = False
    phasing: dict[str, float] = field(default_factory=dict)  # "Y1Q1" -> $
    realized_by_month: dict[str, float] = field(default_factory=dict)

    @property
    def annual_hard_benefit(self) -> float:
        return self.cost_reduction + self.cost_avoidance + self.revenue_uplift


@dataclass
class Evaluation:
    strategic_alignment: int = 3
    financial_roi: int = 3
    feasibility: int = 3
    customer_impact: int = 3
    resource_readiness: int = 3
    composite_score: float = 0.0
    tier: str = Tier.UNRATED.value
    reviewer: str = ""
    notes: str = ""
    evaluated_at: str = ""


@dataclass
class SignOff:
    sponsor_name: str = ""
    sponsor_title: str = ""
    sponsor_signed_at: str = ""
    sponsor_attested: bool = False
    owner_name: str = ""
    owner_title: str = ""
    owner_signed_at: str = ""
    owner_attested: bool = False

    @property
    def complete(self) -> bool:
        return bool(self.sponsor_signed_at and self.owner_signed_at)

    @property
    def status_label(self) -> str:
        if self.complete:
            return "Signed ✓"
        if self.sponsor_signed_at or self.owner_signed_at:
            return "Partially signed"
        return "Awaiting sign-off"


@dataclass
class Task:
    task_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    title: str = ""
    owner: str = ""
    due_date: str = ""
    pct_complete: int = 0
    phase: str = "Define"


@dataclass
class RaidItem:
    raid_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    kind: str = "Risk"  # Risk | Assumption | Issue | Dependency
    description: str = ""
    severity: str = "Medium"  # Low | Medium | High | Critical
    owner: str = ""
    mitigation: str = ""
    status: str = "Open"


@dataclass
class AuditEntry:
    timestamp: str = field(default_factory=_now)
    actor: str = ""
    action: str = ""
    detail: str = ""
    score: float | None = None


@dataclass
class Project:
    project_id: str = ""
    charter: Charter = field(default_factory=Charter)
    benefits: BenefitCase = field(default_factory=BenefitCase)
    evaluation: Evaluation = field(default_factory=Evaluation)
    signoff: SignOff = field(default_factory=SignOff)
    stage: str = Stage.DRAFT.value
    dmaic_phase: str = "Define"
    gate_checklist: dict[str, bool] = field(default_factory=dict)
    tasks: list[Task] = field(default_factory=list)
    raid: list[RaidItem] = field(default_factory=list)
    audit: list[AuditEntry] = field(default_factory=list)
    effort_score: float = 3.0   # 1-5 for Effort vs Impact matrix
    impact_score: float = 3.0
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)

    @property
    def title(self) -> str:
        return self.charter.title or "(untitled)"

    def log(self, actor: str, action: str, detail: str = "",
            score: float | None = None) -> None:
        self.audit.append(AuditEntry(actor=actor, action=action,
                                     detail=detail, score=score))
        self.updated_at = _now()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Project":
        d = dict(d)
        ch = dict(d.pop("charter", {}))
        ch["sipoc"] = Sipoc(**ch.pop("sipoc", {}))
        return cls(
            charter=Charter(**ch),
            benefits=BenefitCase(**d.pop("benefits", {})),
            evaluation=Evaluation(**d.pop("evaluation", {})),
            signoff=SignOff(**d.pop("signoff", {})),
            tasks=[Task(**t) for t in d.pop("tasks", [])],
            raid=[RaidItem(**r) for r in d.pop("raid", [])],
            audit=[AuditEntry(**a) for a in d.pop("audit", [])],
            **d,
        )
