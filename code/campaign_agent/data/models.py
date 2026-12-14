"""
Domain models: plain dataclasses for requests, scopes and metrics.

Why dataclasses:
    They make the data shape explicit, give us type checking,
    and keep the SQLite rows from leaking into the rest of the code.
"""
from __future__ import annotations

from dataclasses import dataclass, field

def _to_float(value: str | None) -> float | None:
    """Convert '' -> None, '125.0' -> 125.0. Returns None if empty."""
    text = (value or "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None

@dataclass(frozen=True)
class MarketingRequest:
    """
    One row from marketing_requests.csv.

    Attributes:
        case_id: Unique id, e.g. "case_01".
        campaign_id: Campaign id for the shared brief.
        question: Client question text.
        as_of: Cutoff ISO date. Only evidence at or before this date counts.
        decision_deadline: Deadline ISO date, if any.
        budget_usd: Fixed budget for this case. Never exceed it.
        objective: What to optimise, e.g. "fulfilled orders".
        success_event: Qualifying outcome event name.
        outcome_value_usd: Value per qualifying outcome in USD.
        incentive_cost_usd: Incentive cost per outcome in USD.
        secondary_metric: Guardrail metric name, e.g. "return_rate".
        secondary_operator: Guardrail operator, e.g. "<=".
        secondary_limit_pct: Guardrail limit in percent, e.g. 8.0 or 10.0.
            This limit is per-case. Never hardcode 8.0 for all cases.
        raw_row: Original CSV row for audit.
    """
    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str
    budget_usd: float
    objective: str
    success_event: str
    outcome_value_usd: float | None
    incentive_cost_usd: float | None
    secondary_metric: str
    secondary_operator: str
    secondary_limit_pct: float | None
    raw_row: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_raw_row(cls, row: dict[str, str]) -> "MarketingRequest":
        """Normalize a raw CSV row: '' -> None, '125.0' -> 125.0."""
        budget = _to_float(row.get("budget_usd")) or 0.0
        return cls(
            case_id=(row.get("case_id") or "").strip(),
            campaign_id=(row.get("campaign_id") or "").strip(),
            question=(row.get("question") or "").strip(),
            as_of=(row.get("as_of") or "").strip(),
            decision_deadline=(row.get("decision_deadline") or "").strip(),
            budget_usd=budget,
            objective=(row.get("objective") or "").strip(),
            success_event=(row.get("success_event") or "").strip(),
            outcome_value_usd=_to_float(row.get("outcome_value_usd")),
            incentive_cost_usd=_to_float(row.get("incentive_cost_usd")),
            secondary_metric=(row.get("secondary_metric") or "").strip(),
            secondary_operator=(row.get("secondary_operator") or "").strip(),
            secondary_limit_pct=_to_float(row.get("secondary_limit_pct")),
            raw_row=dict(row),
        )

    def meets_secondary_limit(self, value: float | None) -> bool | None:
        """
        Check a secondary metric value against this case's limit.
        Returns True for pass, False for fail, None if cannot decide.
        """
        if value is None or self.secondary_limit_pct is None:
            return None
        op = self.secondary_operator or "<="
        if op == "<=":
            return value <= self.secondary_limit_pct
        if op == "<":
            return value < self.secondary_limit_pct
        if op == ">=":
            return value >= self.secondary_limit_pct
        if op == ">":
            return value > self.secondary_limit_pct
        if op in ("=", "=="):
            return value == self.secondary_limit_pct
        return None

@dataclass(frozen=True)
class DecisionMetric:
    """One (scope_id, ad_id) pair with primary + secondary metrics."""
    scope_id: str
    ad_id: str
    spend_usd: float
    qualifying_outcomes: int
    cost_per_outcome: float | None  # None = unavailable (0 outcomes)
    net_value: float
    secondary_value: float | None
    secondary_status: str  # confirmed | pending | unavailable | partial_window | projected
    meets_limit: bool | None
    secondary_name: str = ""
    secondary_operator: str = "<="
    secondary_limit: float | None = None