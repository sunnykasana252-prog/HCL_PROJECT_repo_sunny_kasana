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
        |-- Power BI CSV + DAX + 6-page specification (PBIX not created yet)
```

---

## 2. Repository Status

The project is already hosted in the public repository linked from the root README. Final changes for this review will be committed and pushed after validation. Use the repository root as the working directory.

```bash
git status --short --branch
```

---

## 3. Demo Video Script and Capture Plan

The current 6–8 minute factual narration, scene timing, actual screen-capture plan, and recording instructions are in [DEMO_VIDEO_SCENE_PLAN.md](DEMO_VIDEO_SCENE_PLAN.md). The final video is not yet recorded. Do not demonstrate a Power BI PBIX or Oracle session until those deliverables have actually been created and verified.

---

## 4. Screenshots Checklist for HCL Submission

- [ ] Terminal output of `python prepare_dataset.py`
- [ ] Terminal output of `python notebooks/fraud_analysis_pipeline.py`
- [ ] Terminal output of `python -m pytest backend tests -v` (all tests passing)
- [ ] Executed `notebooks/fraud_analysis.ipynb` plots (Class Imbalance, Hourly Trend, Confusion Matrix, Rule Precision)
- [ ] FastAPI Swagger UI (`http://localhost:8000/docs`) and sample JSON from `/api/metrics` & `/api/analysis`
- [ ] ER Diagram (`schema/er_diagram.png`)
- [ ] Genuine Oracle execution screenshots (Oracle has not been run here; SQLite output is documented separately)
- [ ] Power BI Desktop pages 1–6 only after the real PBIX is built and verified
