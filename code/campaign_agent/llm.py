"""LLM client: Gemini only for rationale / comparisons / creative. Never for numbers."""
from __future__ import annotations
import os, json
from pathlib import Path
from .config import AGENT_MODEL, LLM_TEMPERATURE

def _load_env():
    p = Path(__file__).resolve().parents[2] / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def _fallback(req, cands, allocs, unalloc):
    op = req.secondary_operator or "<="
    funded_ids = {(a.scope_id, a.ad_id) for a in allocs}
    funded = [c for c in cands if (c["scope_id"], c["ad_id"]) in funded_ids]
    unfunded = [c for c in cands if (c["scope_id"], c["ad_id"]) not in funded_ids]
    comps = []
    if funded and unfunded:
        f = funded[0]
        u = unfunded[0]
        comps.append({
            "status": "proposed",
            "comparison_id": None,
            "arms": [f"{f['ad_id']} in {f['scope_id']}", f"{u['ad_id']} in {u['scope_id']}"],
            "varied": ["creative opening"],
            "held_fixed": ["audience", "offer", "placement"],
            "decision_rule": f"Switch if the new opening lowers cost per outcome and {req.secondary_metric} stays {op} {req.secondary_limit_pct}% after both arms settle.",
        })
    elif len(cands) >= 2:
        c0, c1 = cands[0], cands[1]
        comps.append({
            "status": "proposed",
            "comparison_id": None,
            "arms": [f"{c0['ad_id']} in {c0['scope_id']}", f"{c1['ad_id']} in {c1['scope_id']}"],
            "varied": ["creative opening"],
            "held_fixed": ["audience", "offer", "placement"],
            "decision_rule": f"Switch if the new opening lowers cost per outcome and {req.secondary_metric} stays {op} {req.secondary_limit_pct}% after both arms settle.",
        })
    creat = []
    for f in funded[:2]:
        creat.append({
            "ad_variant_id": f["ad_id"],
            "element": "video opening",
            "proposed_change": f"Keep the winning opening for {f['ad_id']} in {f['scope_id']} and scale within cap.",
            "reference": f"{f['ad_id']} in {f['scope_id']}",
        })
    if not funded:
        first = cands[0]["ad_id"] if cands else "none"
        creat.append({
            "ad_variant_id": first,
            "element": "video opening",
            "proposed_change": "Do not scale until confirmed evidence is available.",
            "reference": f"as_of {req.as_of}",
        })
    rationale = f"Fund confirmed ads that meet {req.secondary_metric} {op} {req.secondary_limit_pct}%. Unallocated ${unalloc} left because remaining ads fail limit or are pending."
    return {"rationale": rationale, "comparisons": comps, "creative": creat}

def _call_gemini(prompt: str) -> str:
    # New package only: google.genai. Old google.generativeai is deprecated.
    from google import genai
    from google.genai import types
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    client = genai.Client(api_key=key)
    resp = client.models.generate_content(
        model=AGENT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=LLM_TEMPERATURE),
    )
    return resp.text or ""

def generate_rationale(req, cands, allocs, unalloc) -> dict:
    _load_env()
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return _fallback(req, cands, allocs, unalloc)
    try:
        cand_txt = "\n".join([f"{c['ad_id']} in {c['scope_id']} cost={c['cost_per_outcome']} outcomes={c['qualifying_outcomes']} sec={c['secondary_value']} status={c['secondary_status']} meets={c['meets_limit']}" for c in cands])
        alloc_txt = ", ".join([f"{a.ad_id} in {a.scope_id} ${a.amount_usd}" for a in allocs]) or "none"
        prompt = f"""You are a marketing analyst. Case {req.case_id}: budget ${req.budget_usd}, cutoff {req.as_of}, guardrail {req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct}%.
Candidates:\n{cand_txt}\nFunded: {alloc_txt}. Unallocated: ${unalloc}.
Return ONLY JSON: {{"rationale": "2-3 sentences", "comparisons": [{{"status": "proposed", "comparison_id": null, "arms": ["arm A", "arm B"], "varied": ["creative opening"], "held_fixed": ["audience", "offer", "placement"], "decision_rule": "one sentence"}}], "creative": [{{"ad_variant_id": "ad_id", "element": "video opening", "proposed_change": "one sentence", "reference": "one sentence"}}]}}
Do not invent numbers. Use only the numbers above. Do not use evidence after as_of. Do not invent a completed test."""
        txt = _call_gemini(prompt).strip().strip("```json").strip("```").strip()
        data = json.loads(txt)
        fb = _fallback(req, cands, allocs, unalloc)
        return {"rationale": data.get("rationale") or fb["rationale"], "comparisons": data.get("comparisons") or fb["comparisons"], "creative": data.get("creative") or fb["creative"]}
    except Exception:
        return _fallback(req, cands, allocs, unalloc)