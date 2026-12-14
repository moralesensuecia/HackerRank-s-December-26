markdown<div align="center">

# 🚀 HackerRank - Orchestrate December 26

### 💰 Campaign Budget Allocator

**Honest rules. Verifiable code. No magic numbers.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![HackerRank](https://img.shields.io/badge/HackerRank-Orchestrate-green?style=for-the-badge&logo=hackerrank&logoColor=white)](https://www.hackerrank.com/)
[![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)](https://github.com/moralesensuecia/HackerRank-s-December-26)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

---

**Built by [@moralesensuecia](https://github.com/moralesensuecia) for the December 26 Hackathon**

</div>

---

## 🎯 What Does It Do?

> It takes a snapshot of campaigns, ad sets and ads, evaluates performance, and decides **how to allocate budget** for the next period.

| ✅ Feature | 📄 Detail |
| :--- | :--- |
| 📥 **Load Snapshot** | Loads campaigns, ad sets and ads |
| 📊 **Calculate** | Calculates `cost_per_outcome` only with enough data |
| 💸 **Fund** | Funds proven ads |
| ⏸️ **Hold** | Keeps unproven ads on hold |
| 📝 **Output** | Writes a clean and auditable `output.csv` |

---

## 🔥 KEY LOGIC - The Honest Version

<div align="center">

### ⚠️ THE REAL VALUE IS `1`, NOT `8`

</div>

In `code/campaign_agent/config.py`:

```python
MIN_CONFIRMED_OUTCOMES_TO_FUND = 1🔍 Point✅ TruthWhere is it?Fixed constant in config.pyRead per request?NO - Not read from each rowHow much is needed?
Minimum 1 confirmed outcome to fundIf it has 0?Treated as UNPROVEN and not fundedVerified?YES - Verified in code, not from memory💡 Lesson: An earlier version mentioned 8 by mistake.
It was fixed by checking the file live. In this repo the real value is 1.📁 Project Structurebash📦 HackerRank-s-December-26
├── 🧠 code/
│   ├── ▶️ main.py
│   ├── 🤖 campaign_agent/
│   │   ├── ⚙️ config.py
│   │   ├── 🧮 engine/
│   │   │   ├── allocator.py
│   │   │   └── metrics.py
│   │   ├── 💾 data/
│   │   │   ├── loader.py
│   │   │   ├── models.py
│   │   │   └── snapshot.py
│   │   └── 🧠 llm.py
│   └── 📊 evaluation/
├── 📂 dataset/
├── 📄 output.csv
├── 📄 output_min1.csv
├── 📖 problem_statement.md
├── 📝 SUBMISSION.md
└── 🤖 AGENTS.md⚡ How To Runbash# 1. Enter the folder
cd code

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
python main.pyOutput: output.csv is generated in the root.🏆 Results
<div align="center">📊 Metric🔢 ValueCases Evaluated500+Main Outputoutput.csvComparison Outputoutput_min1.csvConstant UsedMIN_CONFIRMED_OUTCOMES_TO_FUND = 1</div>

🚧 Known Gaps / Next Steps
Found during the interview, stated with honesty:❌ Gap🎯 Fix1. No automated testsAdd a test script that blocks a bad write2. No post-allocator validationValidate the allocation after writing it3.
No media readingRead media / creative performance🧠 Lessons Learned:
1. NEVER trust a number from memory2. If the code says 1, say 1, even if 8 sounds smarter. Honesty + Verification > Confident Hallucination<div align="center">

⭐ If you liked the project, give it a star ⭐
Built with ☕ and a lot of live verification by @moralesensuecia
