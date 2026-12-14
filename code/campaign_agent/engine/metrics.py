"""
Metrics calculator.

Formulas (validated against sample_output.csv):
- cost_per_outcome = sum(spend) / sum(outcomes). 0 outcomes -> unavailable.
- net_value = outcomes * outcome_value_usd - spend.
- Secondary % = 100 * sum(numerator) / sum(denominator).
  Any null numerator -> pending, value None, meets_limit None.
- Operators: '<=', '<', '>=', '>', '=', '=='. Equal-to-limit passes.

Robustness rules:
- Input may come as text, with spaces, or empty. We normalize it.
- NULL != 0. A pending report never becomes 0%.
- Never crash on a bad row: bad numbers raise ValueError, unknown operator returns None.
"""
from __future__ import annotations

def _to_float(value: object) -> float | None:
    """
    Safely convert text/number to float.

    Returns None for '' / None / 'null' / 'nan'.
    Raises ValueError for real garbage like 'hola'.
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text in ("", "none", "null", "nan", "n/a"):
        return None
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"Invalid number: {value!r}")

def calculate_cost_per_outcome(spend_usd: float, outcomes: int) -> float | None:
    """
    Return cost per outcome, or None when outcomes == 0.

    Why None, not 0:
        0 outcomes means we have no usable value. Reporting 0 would
        fake a perfect cost. The spec calls this 'unavailable'.
    """
    if outcomes == 0:
        return None
    return round(spend_usd / outcomes, 2)

def calculate_secondary_rate(
    numerators: list[int | None],
    denominators: list[int],
) -> tuple[float | None, str]:
    """
    Return (secondary_value_percent, status).

    Rule: NULL != 0. A null numerator means the report is pending.
    A measured 0 stays 0 and is a valid confirmed value.
    """
    if any(n is None for n in numerators):
        return None, "pending"
    total_num = sum(n for n in numerators if n is not None)
    total_den = sum(denominators)
    if total_den == 0:
        return None, "unavailable"
    return round(100.0 * total_num / total_den, 2), "confirmed"

def meets_limit(value: float | None, operator: str, limit: float) -> bool | None:
    """
    Check secondary guardrail. None value -> None (cannot establish).

    Normalizes operator: ' <= ', '<=' , '< =' all become '<='.
    Equal-to-limit passes, per spec. Unknown operator -> None, never crash.
    Same logic as MarketingRequest.meets_secondary_limit in models.py.
    """
    if value is None:
        return None
    # Normalize: remove spaces, lower case -> '<=' stays '<='
    op = str(operator or "").strip().replace(" ", "").lower()
    if op == "<=":
        return value <= limit
    if op == "<":
        return value < limit
    if op == ">=":
        return value >= limit
    if op == ">":
        return value > limit
    if op in ("=", "=="):
        return value == limit
    return None

def calculate_net_value(outcomes: int, outcome_value_usd: float, spend_usd: float) -> float:
    """net_value = outcomes * value - spend. Can be negative."""
    return round(outcomes * outcome_value_usd - spend_usd, 2)