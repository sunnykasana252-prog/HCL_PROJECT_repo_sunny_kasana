# Project Workflow & Submission Guide

## 1. End-to-End Architecture & Data Flow

```text
[1] Raw ULB Dataset (284,807 rows)
        |  prepare_dataset.py (10% stratified, seed=42)
        v
[2] data/raw/creditcard_demo.csv (28,481 rows, 49 frauds)
        |  data_cleaning.py (schema check, dedup, invalid/missing handling)
        v
[3] Cleaned DataFrame + Data Quality Audit
        |  feature_engineering.py (time buckets, midnight boundary, velocity_group_key)
        |  fraud_rules.py (5 explainable rules -> risk_score -> risk_level & fraud_flag)
        |  evaluation.py (TP, TN, FP, FN, Precision, Recall, F1, dynamic insights)
        v
[4] Persisted Outputs & Star Schema Warehouse
        |-- data/processed/cleaned_transactions.csv
        |-- data/processed/data_quality_report.csv
        |-- data/processed/data_quality_summary.json
        |-- data/processed/fraud_analytics.db (SQLite via SQLAlchemy)
        |-- powerbi/powerbi_export.csv (Power BI Desktop input)
        v
[5] Delivery Channels
        |-- FastAPI REST API + Swagger UI (/docs)
        |-- Jupyter Notebook EDA (notebooks/fraud_analysis.ipynb)
        |-- Oracle 19c+ SQL Scripts (database/01..06_*.sql)
        |-- Power BI 6-Page Dashboard (powerbi/README_POWERBI.md)
```

---

## 2. GitHub Upload Instructions

```bash
# 1. Check status (ensure .env and large raw files are excluded by .gitignore)
git status

# 2. Stage all project files
git add .

# 3. Commit with a clear message
git commit -m "Complete Project 7: Credit Card Transaction and Fraud Pattern Analysis System"

# 4. Push to GitHub main branch
git push -u origin main
```

---

## 3. Demo Video Script (3–5 Minutes)

1. **0:00–0:45 — Problem & Dataset Overview:**
   - Introduce Project 7 (*Credit Card Transaction & Fraud Pattern Analysis System*).
   - Show the severe class imbalance on the ULB dataset (0.1721% fraud) and explain why accuracy alone is misleading, making Precision, Recall, and F1 essential.
2. **0:45–1:45 — Data Preparation, Cleaning & Quality Audit:**
   - Show `prepare_dataset.py` and run `python notebooks/fraud_analysis_pipeline.py`.
   - Highlight `data/processed/data_quality_report.csv` and `data_quality_summary.json` (28,481 raw rows -> 28,471 clean rows after removing 10 exact duplicates).
3. **1:45–2:45 — 5-Rule Fraud Engine & SQL Star Schema:**
   - Walk through `config/dataset_config.json`, `fraud_rules.py`, and `schema/er_diagram.png`.
   - Show `database/04_analysis_queries.sql` (rolling 300s `COUNT OVER` window function, `LAG`, `RANK`, `DENSE_RANK`) and `database/05_views.sql`.
4. **2:45–3:45 — FastAPI Swagger UI & Automated Tests:**
   - Start Uvicorn (`uvicorn app.main:app --reload --port 8000`) and demonstrate `/docs` (`/api/metrics`, `/api/analysis`, `/api/transactions`, `/api/upload`).
   - Run `python -m pytest -v` from `backend/` showing all unit, API, and SQL checks passing.
5. **3:45–4:30 — Power BI Dashboard Walkthrough:**
   - Open `powerbi/powerbi_export.csv` / `.pbix` dashboard and showcase the 6 pages (Executive Overview, Fraud Analysis, Risk Analysis, Rule Performance, Time Analysis, Transaction Details) and interactive slicers.

---

## 4. Screenshots Checklist for HCL Submission

- [ ] Terminal output of `python prepare_dataset.py`
- [ ] Terminal output of `python notebooks/fraud_analysis_pipeline.py`
- [ ] Terminal output of `python -m pytest -v` (all tests passing)
- [ ] Executed `notebooks/fraud_analysis.ipynb` plots (Class Imbalance, Hourly Trend, Confusion Matrix, Rule Precision)
- [ ] FastAPI Swagger UI (`http://localhost:8000/docs`) and sample JSON from `/api/metrics` & `/api/analysis`
- [ ] ER Diagram (`schema/er_diagram.png`)
- [ ] Oracle SQL Developer / SQLite execution screenshots for `04_analysis_queries.sql` and `05_views.sql`
- [ ] Power BI Desktop Pages 1–6 (with slicers active)
