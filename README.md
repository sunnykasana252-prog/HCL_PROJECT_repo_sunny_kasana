# Credit Card Transaction & Fraud Pattern Analysis System

**HCL Career Training Program — B.Tech CSE (`CSE_36`) | Project No. 7 (Banking & Finance)**
**Submitted by:** Sunny Kasana (Roll No.: `2500320101200`)

An end-to-end, explainable **Credit Card Transaction and Fraud Pattern Analysis System** built with **Python (Pandas, NumPy, Matplotlib, Seaborn, FastAPI, SQLAlchemy)**, **Oracle 19c+ SQL (with local SQLite mirror)**, **Jupyter Notebook**, **Pytest**, and **Power BI Desktop**.

---

## Key Features & Project 7 Alignment

- **Authentic ULB Dataset + Reproducible 10% Stratified Sample (`prepare_dataset.py`):** Fetches the public ULB Credit Card Fraud Detection dataset (`284,807` transactions, `492` frauds) and generates a deterministic `10%` stratified chronological sample (`28,481` rows, `49` frauds, `seed=42`).
- **8-Point Data Cleaning & Quality Audit (`data_cleaning.py`):** Validates schema, removes exact duplicates, drops negative/missing amounts, invalid timestamps, and invalid labels, median-imputes PCA nulls, retains `$0.00` card checks, audits IQR amount outliers, and exports `cleaned_transactions.csv`, `data_quality_report.csv`, and `data_quality_summary.json`.
- **5 Explainable Fraud Rules & Composite Risk Scoring (`fraud_rules.py`):**
  1. **High-Value Transaction** (`+20` pts) — 95th percentile & `Q3 + 3.0 * IQR` fence
  2. **Velocity Anomaly** (`+25` pts) — Rolling `300s` window count (`>= 4` tx) using documented behavioral cohort `velocity_group_key`
  3. **Midnight / Unusual Time** (`+15` pts) — `00:00–05:59` with exact `23:59 -> 00:00` boundary handling
  4. **Duplicate / Suspicious Near-Duplicate** (`+20` pts) — Matching amount & cohort within `120s` (distinct from exact duplicates)
  5. **Statistical Outlier** (`+40` pts) — Multi-component PCA IQR + robust MAD Z-score (`>= 4.2`)
- **Imbalance-Aware Evaluation (`evaluation.py`):** Computes TP, TN, FP, FN, Precision, Recall, F1-score, Specificity, Accuracy, and False Positive Rate dynamically.
- **Oracle 19c+ Star Schema (`database/`):** 4 tables (`FACT_TRANSACTIONS`, `DIM_TIME`, `DIM_RISK_PROFILE`, `DIM_INGESTION_BATCH`), 7 analytical views, and window-function queries (`COUNT OVER RANGE`, `LAG`, `ROW_NUMBER`, `RANK`, `DENSE_RANK`).
- **FastAPI Backend (`backend/app/main.py`):** REST API with Swagger UI at `/docs`, CSV upload, rule tuning, SQL analytics, and CSV exports.
- **Power BI Ready (`powerbi/`):** Pre-enriched `powerbi_export.csv`, complete [DAX_Measures.md](powerbi/DAX_Measures.md), and 6-page dashboard build guide in [README_POWERBI.md](powerbi/README_POWERBI.md).

---

## Observed Results on Demo Dataset (`creditcard_demo.csv`)

- **Raw -> Clean Rows:** `28,481 -> 28,471` (`10` exact duplicates removed; Quality Status: `WARNING`)
- **Actual Fraud Cases (`Class = 1`):** `49` (`0.1721%`)
- **Flagged Alerts (`risk_score >= 40`):** `1,226` (`4.31%`)
- **Confusion Matrix:** `TP = 31` | `FP = 1,195` | `FN = 18` | `TN = 27,227`
- **Precision:** `2.53%` (~`14.7x` lift over `0.1721%` base rate) | **Recall:** `63.27%` | **F1-Score:** `4.86%` (exact 62/1275; earlier 4.87% was a rounding bug, fixed) | **Specificity:** `95.80%`
- **Tests:** `21 passed, 0 failed` via `python -m pytest backend tests -v` (15 original + 6 consistency tests)

---

## Repository Structure

```text
HCl_project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes_analysis.py
│   │   │   ├── routes_metrics.py
│   │   │   ├── routes_transactions.py
│   │   │   └── routes_upload.py
│   │   ├── schemas/
│   │   │   └── fraud.py
│   │   ├── services/
│   │   │   ├── analytics.py
│   │   │   ├── data_cleaning.py
│   │   │   ├── evaluation.py
│   │   │   ├── feature_engineering.py
│   │   │   ├── fraud_rules.py
│   │   │   └── pipeline.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   │   ├── test_api.py
│   │   ├── test_cleaning.py
│   │   ├── test_evaluation.py
│   │   └── test_fraud_rules.py
│   ├── Dockerfile
│   └── requirements.txt
├── config/
│   └── dataset_config.json
├── data/
│   ├── raw/
│   │   └── creditcard_demo.csv
│   └── processed/
│       ├── cleaned_transactions.csv
│       ├── data_quality_report.csv
│       └── data_quality_summary.json
├── database/
│   ├── 01_create_tables.sql
│   ├── 02_constraints.sql
│   ├── 03_insert_sample_data.sql
│   ├── 04_analysis_queries.sql
│   ├── 05_views.sql
│   └── 06_validation.sql
├── docs/
│   ├── API_DOCUMENTATION.md
│   └── PROJECT_WORKFLOW.md
├── notebooks/
│   ├── fraud_analysis.ipynb
│   └── fraud_analysis_pipeline.py
├── powerbi/
│   ├── DAX_Measures.md
│   ├── README_POWERBI.md
│   └── powerbi_export.csv
├── reports/
│   ├── problem_statement.md
│   ├── charts/            (PNG charts generated from real outputs)
│   ├── outputs/           (CSV/JSON reports, SQL outputs, pytest results, execution log)
│   └── documentation/     (Word report + 10 Markdown docs + traceability matrix)
├── schema/                (ER diagram PNG + Mermaid)
├── tools/                 (generate_outputs.py, draw_er_diagram.py, build_docs.py, build_report_docx.py)
├── tests/                 (cross-layer consistency tests)
├── .env.example
├── .gitignore
├── docker-compose.yml
├── prepare_dataset.py
└── requirements.txt
```

---

## Quick Start (Windows 10/11 & VS Code)

### 1. Create and Activate Virtual Environment
```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Prepare Dataset (Optional if `creditcard_demo.csv` is already present)
```powershell
python prepare_dataset.py
```
> If offline, download `creditcard.csv` from Kaggle (`https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud`), place it in `data/raw/creditcard.csv`, and re-run `python prepare_dataset.py`.

### 4. Run Fraud Analysis Pipeline
```powershell
python notebooks/fraud_analysis_pipeline.py
```

### 5. Start FastAPI Backend & Swagger UI
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```
Open **Swagger UI** at `http://localhost:8000/docs`.

### 6. Run Automated Tests
```powershell
cd backend
python -m pytest -v
```

### 7. Explore Jupyter Notebook
```powershell
jupyter notebook notebooks/fraud_analysis.ipynb
```

---

## Oracle SQL & Power BI Execution

- **Oracle 19c+ SQL:** Run `database/01_create_tables.sql` -> `02_constraints.sql` -> `03_insert_sample_data.sql` (or load `cleaned_transactions.csv`) -> `05_views.sql` -> `04_analysis_queries.sql` -> `06_validation.sql` in Oracle SQL Developer or SQL*Plus.
- **Power BI Desktop:** Follow [powerbi/README_POWERBI.md](powerbi/README_POWERBI.md) to import `powerbi/powerbi_export.csv`, paste measures from [powerbi/DAX_Measures.md](powerbi/DAX_Measures.md), and build the 6-page `.pbix` dashboard.
- **Docker (Optional):** Copy `.env.example` to `.env` and run `docker compose up --build` (API exposed at `http://localhost:8000/docs`).

---

## HCL Career Training Submission Checklist

- [x] Authentic ULB dataset + reproducible 10% stratified demo sample (`prepare_dataset.py`)
- [x] Python data cleaning pipeline + `cleaned_transactions.csv`, `data_quality_report.csv`, `data_quality_summary.json`
- [x] 5 explainable fraud rules + composite risk scoring + confusion-matrix evaluation
- [x] Oracle 19c+ star schema DDL, constraints, seed data, window-function queries, 7 views, and validation scripts
- [x] Local SQLite relational warehouse integration via SQLAlchemy
- [x] Working FastAPI REST backend with Swagger UI (`/docs`)
- [x] Executed Jupyter EDA notebook (`notebooks/fraud_analysis.ipynb`) + CLI script
- [x] Power BI export CSV, DAX measures, and 6-page dashboard instructions
- [x] ER diagram (`schema/er_diagram.png` & `er_diagram.md`)
- [x] Complete 23-section project report, KPI definitions, data-quality report, insights summary, and testing report
- [x] 15 passing Pytest unit, API, and SQL validation tests
- [x] Demo video script & screenshots checklist ([docs/PROJECT_WORKFLOW.md](docs/PROJECT_WORKFLOW.md))


---

## Final-submission notes (verified in this version)
- Quick start (Windows/VS Code): see `reports/documentation/PROJECT_SETUP_GUIDE.md`.
- All reports in `reports/outputs/`, charts in `reports/charts/`, documentation in `reports/documentation/`, requirement mapping in `reports/documentation/REQUIREMENT_TRACEABILITY_MATRIX.md`.
- **Not done / not executed:** `.pbix` dashboard (spec in `powerbi/dashboard/DASHBOARD_BUILD_SPEC.md`); Oracle scripts (no Oracle instance; analytical queries verified on SQLite only).
- **Caveats:** only one rule (Statistical Outlier) is strongly informative; velocity/duplicate use a derived cohort because the dataset has no card ID; "midnight" is relative to an assumed 00:00 start.
