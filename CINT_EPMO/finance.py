"""Financial business-case calculations (NPV, ROI, payback)."""
from __future__ import annotations

from dataclasses import dataclass

from models import BenefitCase

DISCOUNT_RATE = 0.08  # 8% corporate hurdle, illustrative


@dataclass
class FinancialMetrics:
    gross_benefit_3yr: float
    total_cost_3yr: float
    net_benefit_3yr: float
    npv: float
    roi_pct: float
    payback_months: float | None  # None = beyond 3 years / never
    fte_equivalent: float


class FinanceEngine:
    """Stateless calculator for a BenefitCase over a 3-year horizon."""

    def __init__(self, discount_rate: float = DISCOUNT_RATE):
        self.discount_rate = discount_rate

    def yearly_cashflows(self, b: BenefitCase) -> list[float]:
        """Net cash flow per year: Y1 includes working-capital release and
        implementation cost; annual benefit net of maintenance thereafter."""
        annual = b.annual_hard_benefit - b.maintenance_cost
        return [annual + b.working_capital - b.implementation_cost,
                annual, annual]

    def metrics(self, b: BenefitCase) -> FinancialMetrics:
        gross = b.annual_hard_benefit * 3 + b.working_capital
        cost = b.implementation_cost + b.maintenance_cost * 3
        flows = self.yearly_cashflows(b)
        npv = sum(cf / (1 + self.discount_rate) ** (i + 1)
                  for i, cf in enumerate(flows))
        roi = ((gross - cost) / cost * 100.0) if cost > 0 else 0.0
        payback = self._payback_months(b)
        return FinancialMetrics(
            gross_benefit_3yr=gross, total_cost_3yr=cost,
            net_benefit_3yr=gross - cost, npv=npv, roi_pct=roi,
            payback_months=payback,
            fte_equivalent=round(b.hours_saved / 2080.0, 2) if b.hours_saved else 0.0)

    @staticmethod
    def _payback_months(b: BenefitCase) -> float | None:
        monthly_net = (b.annual_hard_benefit - b.maintenance_cost) / 12.0
        upfront = b.implementation_cost - b.working_capital
        if upfront <= 0:
            return 0.0
        if monthly_net <= 0:
            return None
        months = upfront / monthly_net
        return round(months, 1) if months <= 36 else None

    @staticmethod
    def default_phasing(b: BenefitCase) -> dict[str, float]:
        """Ramp phasing Y1 40% / Y2 100% / Y3 100% of annual benefit."""
        annual = b.annual_hard_benefit
        phasing: dict[str, float] = {}
        for year, factor in ((1, 0.4), (2, 1.0), (3, 1.0)):
            for q in range(1, 5):
                phasing[f"Y{year}Q{q}"] = round(annual * factor / 4.0, 2)
        return phasing
