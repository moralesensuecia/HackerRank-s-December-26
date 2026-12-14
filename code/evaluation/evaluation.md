# Evaluation

## Method
- Deterministic engine: SQLite -> filter by as_of (no future evidence) -> cost_per_outcome + secondary rate -> allocator cheapest-first respecting max_spend_usd caps.
- LLM (Gemini gemini-3.5-flash-lite, temperature 0.0) only for rationale / comparisons / creative. Never for numbers.
- Fallback: if LLM fails or returns empty, deterministic fallback from the same numbers is used, so no field is left empty unless there is only 1 candidate to compare.

## Results on 500 cases
- Total: 500
- With allocation: 499
- Without allocation: 1 (no confirmed ad met guardrail at as_of, budget left unallocated per rule)
- With comparisons: 499 (1 case has only 1 candidate, no pair to compare)
- With creative: 500
- Budget check: alloc + unallocated = budget in 500 / 500 cases (bad_budget = 0)
- Guardrail check: 0 funded ads are pending or fail guardrail (bad_pending = 0)
- Total allocated: 66304.0 USD

## Spot check: case_01
- Expected from sample_output.csv: ad_13 in scope_29 $110, ad_12 in scope_110 $55, unallocated $15.
- Got: same. ad_13 in scope_110 excluded (secondary 12.0% > 10% limit), ad_12 in scope_29 excluded (pending).

## Leakage check
- All evidence filtered by reported_on <= as_of. Reports after as_of are ignored.
- Secondary pending (no row or NULL numerator) is never treated as 0 or as pass.
- Per-case secondary_limit_pct is used, never hardcoded.

## Limitations
- Gemini rate limits can cause fallback for some cases; numbers are unchanged in that case.
- Comparisons require at least 2 candidates.