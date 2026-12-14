"""Loader: sqlite -> candidates. No LLM here, pure SQL + metrics."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from .models import MarketingRequest
from ..engine.metrics import calculate_cost_per_outcome, calculate_secondary_rate, meets_limit

# Helper: run one parameterized query, return list of dicts. Empty list if DB missing.
def _q(db: Path, sql: str, params: tuple = ()):
    if not db.exists():
        return []
    con = sqlite3.connect(str(db))
    con.row_factory = sqlite3.Row
    try:
        cur = con.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        con.close()

def load_candidates(req: MarketingRequest, dataset_dir: Path) -> list[dict]:
    # 1. Scopes for this case, only eligible scopes.
    scopes = _q(dataset_dir / "case_scopes.sqlite",
        "SELECT * FROM case_scopes WHERE case_id=? AND eligible=1", (req.case_id,))
    if not scopes:
        return []
    scope_ids = [s["scope_id"] for s in scopes]
    scope_by_id = {s["scope_id"]: s for s in scopes}
    # 2. Deliveries for those scopes.
    placeholders = ",".join("?" * len(scope_ids))
    # Only deliveries that already happened at as_of. Future delivery_date is leakage.
    deliveries = _q(dataset_dir / "delivery_report.sqlite",
        f"SELECT * FROM delivery_report WHERE scope_id IN ({placeholders}) AND delivery_date <= ?", tuple(scope_ids) + (req.as_of,))
    # 3. Ad limits: cap per (scope, ad).
    # Only limits reported at or before as_of. Ordered so the most recent
    # effective limit wins when building the cap dict below.
    limits = _q(dataset_dir / "ad_limits.sqlite",
        f"SELECT * FROM ad_limits WHERE scope_id IN ({placeholders}) AND reported_on <= ? ORDER BY effective_on ASC, reported_on ASC", tuple(scope_ids) + (req.as_of,))
    cap = {(l["scope_id"], l["ad_id"]): l for l in limits}
    # Cap priority: ad_limits max_spend_usd first, else scope max_spend_usd.
    candidates = []
    for d in deliveries:
        sid, aid = d["scope_id"], d["ad_id"]
        # Outcomes: only reports with reported_on <= as_of. Rows with a future
        # settles_on have count NULL by DB constraint, so they add 0. Only
        # confirmed counts are summed.
        outs = _q(dataset_dir / "outcome_reports.sqlite",
            "SELECT * FROM outcome_reports WHERE delivery_id=? AND reported_on<=? AND event=?",
            (d["delivery_id"], req.as_of, req.success_event))
        outcomes = sum((o["count"] or 0) for o in outs)
        # Secondary: reports for this delivery, metric matches, reported_on <= as_of.
        secs = _q(dataset_dir / "secondary_reports.sqlite",
            "SELECT * FROM secondary_reports WHERE delivery_id=? AND reported_on<=? AND metric=?",
            (d["delivery_id"], req.as_of, req.secondary_metric))
        # If no secondary row at all -> pending (not 0).
        if not secs:
            sec_val, sec_status = None, "pending"
        else:
            # If any row has NULL numerator -> pending.
            nums = [s["numerator"] for s in secs]
            dens = [s["denominator"] for s in secs]
            sec_val, sec_status = calculate_secondary_rate(nums, dens)
        cost = calculate_cost_per_outcome(float(d["spend_usd"] or 0), outcomes)
        ml = meets_limit(sec_val, req.secondary_operator, req.secondary_limit_pct) if req.secondary_limit_pct is not None else None
        # Cap: ad_limits max_spend_usd if exists, else scope max_spend_usd.
        l = cap.get((sid, aid))
        max_spend = None
        if l and l.get("max_spend_usd") is not None:
            max_spend = float(l["max_spend_usd"])
        elif scope_by_id.get(sid, {}).get("max_spend_usd") is not None:
            max_spend = float(scope_by_id[sid]["max_spend_usd"])
        candidates.append({
            "scope_id": sid, "ad_id": aid, "delivery_id": d["delivery_id"],
            "spend_usd": float(d["spend_usd"] or 0), "qualifying_outcomes": outcomes,
            "cost_per_outcome": cost, "secondary_value": sec_val,
            "secondary_status": sec_status, "meets_limit": ml,
            "max_spend_usd": max_spend, "scope": scope_by_id.get(sid, {}),
        })
    return candidates