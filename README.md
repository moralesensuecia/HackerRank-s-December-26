markdown# HackerRank - Orchestrate December 26

Campaign budget allocator built for the HackerRank Orchestrate Hackathon.

It takes a snapshot of campaigns / ad sets / ads, evaluates performance, and decides how to allocate budget for the next period — with honest, verifiable rules, no magic numbers.

## What it does

- Loads a snapshot of campaigns, ad sets and ads
- Calculates `cost_per_outcome` only when there is enough data
- Funds proven ads, keeps unproven ads on hold
- Writes a clean `output.csv` ready for evaluation
- Logs every decision so it can be audited

## Key logic - the honest version

In `code/campaign_agent/config.py`:

```python
MIN_CONFIRMED_OUTCOMES_TO_FUND = 1Fixed constant in config, not read from each request rowAn ad needs at least 1 confirmed outcome to be considered for fundingBelow that, the ad is treated as unproven and is not fundedVerified in code, not from memoryPrevious versions / discussions mentioned 8 — that was incorrect and was fixed by checking the actual file. This repo documents the real value: 1.
Project structurejavascript.
├── code/
│   ├── main.py
│   ├── campaign_agent/
│   │   ├── config.py
│   │   ├── engine/
│   │   │   ├── allocator.py
│   │   │   └── metrics.py
│   │   ├── data/
│   │   │   ├── loader.py
│   │   │   ├── models.py
│   │   │   └── snapshot.py
│   │   └── llm.py
│   └── evaluation/
├── dataset/
├── output.csv
├── output_min1.csv
├── problem_statement.md
├── SUBMISSION.md
└── AGENTS.mdHow to runbashcd code
pip install -r requirements.txt
python main.pyOutput is written to output.csv.
Results
output.csv - main run with MIN_CONFIRMED_OUTCOMES_TO_FUND = 1output_min1.csv - same run, kept for comparison500+ cases evaluatedKnown gaps / next improvements
Be honest about this — these were found during the interview:
No automated tests - no test script blocks a bad write before it happensNo post-allocator validation - nothing stops an invalid allocation after it is writtenNo media reading - the allocator does not read media / creative performance yetFixing those 3 is the next step.
Lessons learned
Don't trust a number from memory — verify it with Get-Content / catIf the code says 1, say 1, even if 8 sounds smarterHonesty + verification beats a confident hallucinationAuthor
Built by @moralesensuecia during the December 26 Hackathon.
