"""Weighted stage-gate scoring matrix (25/25/20/15/15 -> 0-100 + tier)."""
from __future__ import annotations

from models import Evaluation, Tier

WEIGHTS = {
    "strategic_alignment": 0.25,
    "financial_roi": 0.25,
    "feasibility": 0.20,
    "customer_impact": 0.15,
    "resource_readiness": 0.15,
}
LABELS = {
    "strategic_alignment": "Strategic Alignment (25%)",
    "financial_roi": "Financial ROI & Payback (25%)",
    "feasibility": "Operational Feasibility & Data Availability (20%)",
    "customer_impact": "Customer / CTQ Impact (15%)",
    "resource_readiness": "Resource & Change Readiness (15%)",
}


class ScoringEngine:
    @staticmethod
    def composite(scores: dict[str, int]) -> float:
        """Sliders 1-5 -> weighted composite 0-100."""
        total = sum(max(1, min(5, scores.get(k, 3))) * w
                    for k, w in WEIGHTS.items())
        return round(total / 5.0 * 100.0, 1)

    @staticmethod
    def tier_for(composite: float) -> str:
        if composite >= 75:
            return Tier.TIER1.value
        if composite >= 55:
            return Tier.TIER2.value
        return Tier.TIER3.value

    @classmethod
    def apply(cls, ev: Evaluation, scores: dict[str, int],
              reviewer: str, notes: str = "") -> Evaluation:
        from datetime import datetime
        for k in WEIGHTS:
            setattr(ev, k, int(max(1, min(5, scores.get(k, 3)))))
        ev.composite_score = cls.composite(scores)
        ev.tier = cls.tier_for(ev.composite_score)
        ev.reviewer = reviewer
        ev.notes = notes
        ev.evaluated_at = datetime.now().isoformat(timespec="seconds")
        return ev
