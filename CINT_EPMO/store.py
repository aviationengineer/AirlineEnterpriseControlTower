"""PortfolioStore — CRUD, JSON persistence (seed fallback), audit, KPIs."""
from __future__ import annotations

import json
from pathlib import Path

from finance import FinanceEngine
from models import Project, Stage
from seed import seed_projects

BASE_DIR = Path(__file__).parent
DEFAULT_PATH = BASE_DIR / "data" / "projects.json"


class PortfolioStore:
    def __init__(self, path: Path | None = None, use_seed: bool = True):
        self.path = path or DEFAULT_PATH
        self.finance = FinanceEngine()
        self.projects: dict[str, Project] = {}
        loaded = self._load()
        if use_seed:
            # Merge any seed projects missing from the persisted file so
            # portfolio expansions appear without wiping user edits.
            missing = [p for p in seed_projects()
                       if p.project_id not in self.projects]
            for p in missing:
                self.projects[p.project_id] = p
            if missing or not loaded:
                self.save()

    # -- persistence ------------------------------------------------------ #
    def _load(self) -> bool:
        try:
            if self.path.exists():
                raw = json.loads(self.path.read_text())
                for d in raw:
                    p = Project.from_dict(d)
                    self.projects[p.project_id] = p
                return bool(self.projects)
        except Exception:
            self.projects = {}
        return False

    def save(self) -> bool:
        """Best-effort JSON write (ephemeral on Streamlit Cloud)."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(
                [p.to_dict() for p in self.all()], indent=1))
            return True
        except Exception:
            return False

    # -- CRUD ------------------------------------------------------------- #
    def all(self) -> list[Project]:
        return sorted(self.projects.values(), key=lambda p: p.project_id)

    def get(self, project_id: str) -> Project | None:
        return self.projects.get(project_id)

    def next_id(self) -> str:
        nums = [int(pid.rsplit("-", 1)[-1]) for pid in self.projects
                if pid.rsplit("-", 1)[-1].isdigit()]
        return f"EPMO-2026-{(max(nums) + 1) if nums else 1:03d}"

    def add(self, project: Project, actor: str) -> Project:
        if not project.project_id:
            project.project_id = self.next_id()
        project.log(actor, "Created", f"Stage: {project.stage}")
        self.projects[project.project_id] = project
        self.save()
        return project

    def update(self, project: Project, actor: str, action: str,
               detail: str = "", score: float | None = None) -> Project:
        project.log(actor, action, detail, score=score)
        self.projects[project.project_id] = project
        self.save()
        return project

    def delete(self, project_id: str) -> bool:
        gone = self.projects.pop(project_id, None) is not None
        if gone:
            self.save()
        return gone

    # -- workflow transitions -------------------------------------------- #
    def decide(self, project: Project, actor: str, decision: str,
               notes: str = "", reason: str = "") -> Project:
        mapping = {
            "approve": Stage.PENDING_SPONSOR.value,
            "revise": Stage.DRAFT.value,
            "defer": Stage.ON_HOLD.value,
            "reject": Stage.REJECTED.value,
        }
        if decision == "reject" and not reason.strip():
            raise ValueError("Reject requires a reason code / explanation.")
        project.stage = mapping[decision]
        detail = notes or reason
        return self.update(project, actor, f"Stage-gate: {decision}",
                           detail, score=project.evaluation.composite_score)

    def record_signoff(self, project: Project, actor: str) -> Project:
        if project.signoff.complete:
            project.stage = Stage.APPROVED.value
            return self.update(project, actor, "Approved / Active",
                               "Dual sign-off complete; PM workspace unlocked.")
        return self.update(project, actor, "Sign-off recorded",
                           project.signoff.status_label)

    # -- portfolio KPIs --------------------------------------------------- #
    def kpis(self) -> dict:
        projects = self.all()
        active = [p for p in projects if p.stage == Stage.APPROVED.value]
        pending = [p for p in projects if p.stage in (
            Stage.SUBMITTED.value, Stage.UNDER_EVALUATION.value,
            Stage.PENDING_SPONSOR.value)]
        metrics = {p.project_id: self.finance.metrics(p.benefits)
                   for p in projects}
        rois = [m.roi_pct for m in metrics.values() if m.roi_pct]
        realized = sum(sum(p.benefits.realized_by_month.values())
                       for p in projects)
        projected_active = sum(metrics[p.project_id].net_benefit_3yr
                               for p in active)
        return {
            "active_value": sum(metrics[p.project_id].net_benefit_3yr
                                for p in active),
            "approved_count": len(active),
            "pending_approvals": len(pending),
            "avg_roi_pct": round(sum(rois) / len(rois), 1) if rois else 0.0,
            "realized": realized,
            "projected_active_3yr": projected_active,
            "total_projects": len(projects),
        }
