"""Allocator with caps: cheapest first, respect max_spend_usd per (scope, ad)."""
from __future__ import annotations
from dataclasses import dataclass
from ..config import MIN_CONFIRMED_OUTCOMES_TO_FUND

@dataclass(frozen=True)
class Allocation:
    scope_id: str
    ad_id: str
    amount_usd: float

def allocate_budget(candidates: list[dict], budget_usd: float) -> tuple[list[Allocation], float]:
    try:
        budget = float(str(budget_usd).strip() or 0)
    except ValueError:
        budget = 0.0
    if budget < 0:
        budget = 0.0
    qualified = []
    for c in candidates:
        norm = {str(k).strip().lower(): v for k, v in c.items()}
        # Only fund confirmed outcomes that pass the guardrail.
        # Pending, failing, or unknown secondary never gets money.
        if str(norm.get("secondary_status") or "").strip().lower() != "confirmed":
            continue
        if norm.get("meets_limit") is not True:
            continue
        if norm.get("cost_per_outcome") is None:
            continue
        if (norm.get("qualifying_outcomes") or 0) < MIN_CONFIRMED_OUTCOMES_TO_FUND:
            continue
        qualified.append(c)
    # Deterministic order: cheapest cost first, then scope_id A-Z, then ad_id A-Z.
    # Same input always gives same allocation, no matter the DB order.
    def _sort_key(x: dict) -> tuple:
        norm = {str(k).strip().lower(): v for k, v in x.items()}
        cost = norm.get("cost_per_outcome")
        if cost is None:
            cost = 999999
        scope = str(norm.get("scope_id") or "").strip().lower()
        ad = str(norm.get("ad_id") or "").strip().lower()
        return (float(cost), scope, ad)
    qualified.sort(key=_sort_key)
    remaining = round(budget, 2)
    allocs: list[Allocation] = []
    for q in qualified:
        if remaining <= 0:
            break
        cap = q.get("max_spend_usd")
        if cap is None:
            cap = remaining
        else:
            cap = float(cap)
        amt = min(cap, remaining)
        if amt <= 0:
            continue
        allocs.append(Allocation(scope_id=str(q.get("scope_id")), ad_id=str(q.get("ad_id")), amount_usd=round(amt, 2)))
        remaining = round(remaining - amt, 2)
    return allocs, round(remaining, 2)