# Solution README - Campaign Agent

Agent that allocates marketing budget using only confirmed evidence at cutoff.

## Rule

- Fund only ads with `secondary_status = confirmed` and `meets_limit = true`.
- Never fund pending, projected, or failed guardrail ads.
- Never use evidence after `as_of`.
- `allocations + unallocated = budget` for every case.
- LLM is used only for text: `rationale`, `comparisons`, `creative`. Never for numbers.
- If there is no API key or Gemini fails, a deterministic fallback is used.

## Run

```bash
# Full dataset, no LLM (deterministic, recommended for grading)
python code/main.py --requests dataset/marketing_requests.csv --output output.csv --no-llm

# Sample dataset, with LLM
python code/main.py --requests dataset/sample_marketing_requests.csv --output output.csv