"""Main: loader + allocator + Gemini for rationale/comparisons/creative."""
from __future__ import annotations
import csv, json, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from campaign_agent.config import DATASET_DIR
from campaign_agent.data.models import MarketingRequest
from campaign_agent.data.loader import load_candidates
from campaign_agent.engine.allocator import allocate_budget
from campaign_agent.llm import generate_rationale, _fallback

HEADER = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json", "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]

def _j(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)

def run(req_csv: Path, out_csv: Path, use_llm: bool) -> int:
    with open(req_csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # Deterministic order: same input always gives same output order.
    rows.sort(key=lambda r: r.get("case_id", "").strip().lower())
    out = []
    for raw in rows:
        req = MarketingRequest.from_raw_row(raw)
        cands = load_candidates(req, DATASET_DIR)
        allocs, unalloc = allocate_budget(cands, req.budget_usd)
        # Allocations: only funded placements, with scope and amount.
        alloc_json = [
            {"ad_variant_id": a.ad_id, "scope": {"scope_id": a.scope_id}, "allocation_usd": a.amount_usd}
            for a in allocs
        ]
        # Decision metrics: primary is always cost_per_outcome per spec.
        metrics = []
        for c in cands:
            metrics.append({
                "ad_variant_id": c["ad_id"],
                "scope": {"scope_id": c["scope_id"]},
                "spend_usd": c["spend_usd"],
                "qualifying_outcomes": c["qualifying_outcomes"],
                "primary": {
                    "name": "cost_per_outcome",
                    "value": c["cost_per_outcome"],
                    "unit": "USD",
                    "status": "confirmed" if c["qualifying_outcomes"] > 0 else "unavailable",
                },
                "secondary": {
                    "name": req.secondary_metric,
                    "value": c["secondary_value"],
                    "unit": "percent",
                    "status": c["secondary_status"],
                    "operator": req.secondary_operator,
                    "limit": req.secondary_limit_pct,
                    "meets_limit": c["meets_limit"],
                },
            })
        # Evidence refs: one row per claim, with source_id and detail.
        ev = [{"source_id": req.case_id, "detail": f"Budget ${req.budget_usd} limit {req.secondary_limit_pct}% cutoff {req.as_of}"}]
        for c in cands:
            ev.append({"source_id": c["delivery_id"], "detail": f"{c['ad_id']} in {c['scope_id']} cost {c['cost_per_outcome']} sec {c['secondary_value']}"})
        # Rationale, comparisons, creative: LLM if enabled, else deterministic fallback.
        if use_llm:
            llm = generate_rationale(req, cands, allocs, unalloc)
            rationale, comps, creat = llm["rationale"], llm["comparisons"], llm["creative"]
        else:
            fb = _fallback(req, cands, allocs, unalloc)
            rationale, comps, creat = fb["rationale"], fb["comparisons"], fb["creative"]
        out.append({
            "case_id": req.case_id,
            "allocations_json": _j(alloc_json),
            "unallocated_budget_usd": unalloc,
            "decision_metrics_json": _j(metrics),
            "creative_recommendations_json": _j(creat),
            "comparisons_json": _j(comps),
            "evidence_refs_json": _j(ev),
            "rationale": rationale,
        })
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(out)
    return len(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", default="dataset/sample_marketing_requests.csv")
    ap.add_argument("--output", default="output.csv")
    ap.add_argument("--no-llm", action="store_true")
    a = ap.parse_args()
    n = run(Path(a.requests), Path(a.output), use_llm=not a.no_llm)
    print(f"Wrote {n} rows to {a.output}")