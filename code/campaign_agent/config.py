"""
Central configuration for the campaign agent.

Why this file exists:
    All paths, model names, and tunables live here so any team member
    can change behaviour without hunting for magic numbers in the code.

Team rule:
    Never hardcode a path or a limit in another file. Import from here.
"""
from __future__ import annotations

from pathlib import Path

# Repository root = two levels up from this file: code/campaign_agent/config.py -> repo/
REPO_ROOT: Path = Path(__file__).resolve().parents[2]
DATASET_DIR: Path = REPO_ROOT / "dataset"
DEFAULT_REQUESTS_CSV: Path = DATASET_DIR / "marketing_requests.csv"
DEFAULT_OUTPUT_CSV: Path = REPO_ROOT / "output.csv"

# LLM configuration (loaded from .env, never hardcoded secrets).
# If no API key is set, the agent runs in deterministic --no-llm mode.
AGENT_MODEL: str = "gemini-3.5-flash-lite"
JUDGE_MODEL: str = "gemini-3.5-flash-lite"
LLM_TEMPERATURE: float = 0.0  # Deterministic: same input -> same output.

# Allocation rules (from problem_statement.md + sample_output.csv).
# Pending or failing ads are NEVER funded. Leave money unallocated.
MIN_CONFIRMED_OUTCOMES_TO_FUND: int = 8
