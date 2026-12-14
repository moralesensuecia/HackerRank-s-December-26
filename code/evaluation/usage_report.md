# Usage Report

## Model
- Agent / Judge: gemini-3.5-flash-lite, temperature 0.0, via google.genai (new package).
- API key from .env (GEMINI_API_KEY), never hardcoded, never committed.

## How to run
- Deterministic only: python code/main.py --requests dataset/marketing_requests.csv --output output.csv --no-llm
- With LLM: python code/main.py --requests dataset/marketing_requests.csv --output output.csv
- Sample: python code/main.py --requests dataset/sample_marketing_requests.csv --output output.csv

## What LLM does / does not do
- Does: rationale (2-3 sentences), comparisons_json, creative_recommendations_json.
- Does NOT: decide allocations, compute cost_per_outcome, decide guardrail pass/fail, or invent numbers. All numbers come from SQLite + deterministic engine and are passed to the LLM as context.

## Cost / calls
- 1 LLM call per case (500 calls for full run). Fallback is free and deterministic if a call fails.
- .env is gitignored.