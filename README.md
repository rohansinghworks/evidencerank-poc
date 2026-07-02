# EvidenceRank POC

EvidenceRank is an AI recruiter-style candidate ranking system designed to go beyond traditional keyword matching. Instead of merely filtering candidates based on their listed skills, EvidenceRank deeply understands job descriptions, evaluates candidate evidence (like career history, duration of skills, assessments), integrates behavioral signals (like activity, responsiveness, and open-to-work flags), and ranks candidates intelligently while explaining its reasoning.

## Why EvidenceRank is different from keyword search
Traditional ATS and search systems often fall prey to "keyword stuffers" (candidates who list every possible buzzword with no real experience) while missing strong candidates whose resumes may not perfectly align with the exact search string. 

EvidenceRank addresses this by looking for **evidence**. It evaluates:
- **Job Evidence**: Mentions of relevant tech (FAISS, Milvus) in the context of actual jobs, not just a skills list.
- **Career Fit**: Aligning years of experience and company types (product vs. service) to the role's needs.
- **Skill Trust**: Validating if a claimed "Expert" skill aligns with the actual duration of experience and endorsements.
- **Behavioral & Logistics**: Prioritizing candidates who are active, responsive to recruiters, open to work, and fit the location criteria.
- **Risk Penalties**: Heavily penalizing honeypot profiles, impossible claims (1 month experience but "Expert" in 10 skills), and pure keyword stuffers.

## Getting Started

### 1. Generate Synthetic Data
Since this POC uses no external or private datasets, you must first generate the synthetic candidates:
```bash
python3 scripts/generate_synthetic_data.py
```
This generates `data/synthetic_candidates.jsonl` containing various archetypes (strong matches, adjacent matches, keyword stuffers, honeypots).

### 2. Run the Ranking Engine
To score and rank the candidates:
```bash
python3 rank.py \
  --candidates data/synthetic_candidates.jsonl \
  --out results/submission.csv \
  --report results/top_candidates.json \
  --top-n 25
```

### 3. Validate the Output
Ensure the generated CSV meets the expected schema and constraints:
```bash
python3 validate_submission.py results/submission.csv --expected-rows 25
```

### 4. View the Results

**Option A: Static HTML Dashboard (Dependency-free)**
Generate a standalone HTML file that you can open in any browser:
```bash
python3 scripts/export_dashboard_html.py
# Open results/dashboard_preview.html in your browser
```

**Option B: Interactive Streamlit Dashboard**
If you want the full interactive experience, install the requirements and run Streamlit:
```bash
pip install -r requirements.txt
streamlit run app.py
```
