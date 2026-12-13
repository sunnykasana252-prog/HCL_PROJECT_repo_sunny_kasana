# CREDIT CARD TRANSACTION AND FRAUD PATTERN ANALYSIS SYSTEM

---

## 1. Cover Page

| Field | Details |
| --- | --- |
| **Project Title** | Credit Card Transaction and Fraud Pattern Analysis System |
| **Program** | HCL Career Training Program — Data Analytics Track |
| **Project Reference** | Project No. 7 (Banking and Finance) |
| **Degree / Branch** | B.Tech — Computer Science and Engineering (`CSE_36`) |
| **Submitted By** | Sunny Kasana |
| **Roll No.** | `2500320101200` |
| **Repository** | `https://github.com/sunnykasana252-prog/HCL_PROJECT_repo_sunny_kasana.git` |
| **Academic Year** | 2026–2027 |

---

## 2. Abstract

Electronic payment systems process thousands of transactions per minute, with fraudulent activity accounting for less than `0.20%` of total volume. Under such extreme class imbalance, conventional accuracy metrics fail to reflect detection quality, and opaque black-box alerts hinder financial auditing. This project implements an explainable **Credit Card Transaction and Fraud Pattern Analysis System** combining Python (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`, `FastAPI`, `SQLAlchemy`), Oracle SQL scripts with a locally verified SQLite mirror, and a Power BI dataset/DAX/dashboard specification. Tested on a 10% stratified sample (`28,481` rows, `49` actual fraud cases) of the authentic ULB Credit Card Fraud Detection dataset, the pipeline cleans raw data (`28,471` clean rows), applies five configurable fraud rules, computes composite risk scores, reconciles results across Python and SQL views, and reports Precision (`2.53%`, ~`14.7x` lift over base rate), Recall (`63.27%`), and F1-score (`4.86%`). The editable Power BI PBIX and Oracle execution remain unverified.

---

## 3. Introduction

Card-not-present and digital payment volumes continue to expand rapidly, exposing issuing banks and payment processors to unauthorized charges, rapid velocity attacks, and midnight-window exploitation. Financial analysts require transparent, rule-backed triage pipelines that separate anomalous transactions from normal spending while recording clear audit trails for every decision. This system provides an end-to-end analytics workflow from raw CSV ingestion through data cleaning, feature engineering, fraud scoring, relational warehousing, REST API access, and executive BI reporting.

---

## 4. Problem Statement

Fraud detection in transaction logs presents four core challenges:
1. **Severe Class Imbalance:** Only `492` of `284,807` transactions (`0.1727%`) in the ULB dataset—and `49` of `28,471` cleaned demo transactions (`0.1721%`)—are fraudulent. Predicting every transaction as legitimate yields `99.83%` accuracy while detecting zero fraud.
2. **Auditability & Explainability:** Analysts need deterministic, human-readable explanations detailing which rules fired and why.
3. **Anonymised Data Constraints:** Public datasets mask cardholder PANs into PCA features (`V1`–`V28`). Velocity analysis must use a clearly documented behavioral proxy without inventing fake customer or merchant identities.
4. **Multi-Tool Consistency:** Python metrics, SQL warehouse views, and Power BI KPIs must reconcile deterministically.

---

## 5. Project Objectives

1. Ingest and validate authentic ULB credit card transaction data (`Time`, `V1`–`V28`, `Amount`, `Class`).
2. Clean duplicates, missing values, invalid numerics, negative amounts, invalid timestamps, and invalid labels with a structured audit report (`cleaned_transactions.csv`, `data_quality_report.csv`, `data_quality_summary.json`).
3. Engineer temporal features (`tx_day`, `tx_hour`, `tx_minute`, `time_bucket`, `is_midnight`, `is_midnight_boundary`) and a documented behavioral velocity cohort (`velocity_group_key`).
4. Implement five explainable fraud rules and a weighted composite risk score (`Low`, `Medium`, `High`, `Critical`).
5. Evaluate predictions dynamically using TP, TN, FP, FN, Precision, Recall, F1-score, Specificity, and False Positive Rate.
6. Design and populate an Oracle 19c+ compatible star schema (`FACT_TRANSACTIONS`, `DIM_TIME`, `DIM_RISK_PROFILE`, `DIM_INGESTION_BATCH`) with analytical queries and views.
7. Deliver a documented FastAPI REST backend (`/docs`), executed Jupyter EDA notebook, Power BI export + DAX guide, and automated Pytest suite.

---

## 6. Scope

- **In Scope:** Batch CSV ingestion (demo and custom uploads), 8-point data cleaning audit, 5 configurable fraud rules, imbalance-aware metrics, Oracle 19c+ DDL/queries/views, SQLite local execution via SQLAlchemy, FastAPI Swagger UI, Jupyter EDA notebook, Power BI export (`powerbi_export.csv`), six-page dashboard specification, and automated Pytest checks.
- **Out of Scope:** Real-time Kafka payment streaming, live card-network authorization blocking, and production PII/PAN storage (the system operates strictly as an analytical decision-support platform). Oracle 19c execution and an editable Power BI PBIX are pending external tools.

---

## 7. Existing System

Traditional manual log inspection and static single-threshold rules suffer from:
- High manual review latency when scanning tens of thousands of daily card events.
- Reliance on single-variable amount cutoffs that miss moderate-value fraudulent transactions.
- Disconnected spreadsheets lacking relational star schemas, SQL window-function velocity checks, or automated data-quality logs.

---

## 8. Proposed System

The proposed system unifies automated data quality auditing, multi-rule fraud scoring, relational warehousing, and interactive BI consumption into a single reproducible architecture:
- **Reproducible Ingestion:** Stratified sampling script (`prepare_dataset.py`) + dynamic schema validation (`data_cleaning.py`).
- **Explainable Scoring Engine:** Weighted combination of High-Value, Velocity, Midnight, Near-Duplicate, and Multivariate PCA Outlier rules with row-level `explanation_summary`.
- **Relational Star Schema:** Oracle 19c+ SQL scripts paired with a local SQLAlchemy/SQLite warehouse for instant testing and query reconciliation.
- **API & BI Delivery:** FastAPI REST endpoints (`/api/health`, `/api/upload`, `/api/transactions`, `/api/metrics`, `/api/analysis`, `/api/rules`, `/api/data-quality`) and `powerbi/powerbi_export.csv` for Power BI Desktop.

---

## 9. Technology Stack

| Layer | Technologies |
| --- | --- |
| **Analytics & EDA** | Python `3.11+` (verified on `3.14.3`), Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook |
| **Database** | Oracle SQL (`19c+` compatible), SQLite (local execution), SQLAlchemy |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, `pydantic-settings` |
| **BI & Visualization** | Power BI Desktop, DAX Measures, `powerbi_export.csv` |
| **Testing & DevOps** | Pytest, `httpx` / `TestClient`, Git, GitHub, Docker & Docker Compose |

---

## 10. Dataset Description

- **Source:** ULB Machine Learning Group Credit Card Fraud Detection (`https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud`).
- **Original Dataset:** `284,807` transactions over `48` hours, `31` columns (`Time`, `V1`–`V28`, `Amount`, `Class`), `492` fraud cases (`0.1727%`).
- **Stratified Demo Sample (`data/raw/creditcard_demo.csv`):** `10%` stratified sample (`seed=42`) sorted chronologically by `Time`: **`28,481` rows**, **`49` fraud cases (`0.1720%`)**, `7.60 MB`.
- **Privacy Note:** `V1`–`V28` are anonymised Principal Component Analysis (PCA) transformations; no real card numbers, customer names, or merchant IDs exist in the dataset.

---

## 11. Methodology

1. **Dataset Preparation (`prepare_dataset.py`):** Download authentic ULB dataset and extract a `10%` stratified chronological sample.
2. **Data Cleaning (`data_cleaning.py`):** Validate columns, coerce numerics, drop invalid labels/timestamps/negative amounts, retain `$0.00` verification checks, median-impute missing PCA cells, drop exact duplicates, and audit Amount IQR outliers.
3. **Feature Engineering (`feature_engineering.py`):** Compute `tx_day`, `tx_hour`, `tx_minute`, `time_bucket`, `is_midnight`, `is_midnight_boundary`, `amount_tier`, and `velocity_group_key`.
4. **Fraud Rule Scoring (`fraud_rules.py`):** Evaluate all 5 rules, compute `risk_score`, assign `risk_level` and `fraud_flag`, and build human-readable explanations.
5. **Evaluation & Warehousing (`evaluation.py`, `database.py`):** Compute confusion matrix metrics, load star-schema tables, and generate CSV/JSON/Power BI outputs.

---

## 12. Data Preprocessing

Running the cleaning pipeline on `creditcard_demo.csv` (`28,481` raw rows) produced:
- **Exact Duplicates Removed:** `10` rows (`28,481 -> 28,471` clean rows)
- **Missing Values / Invalid Numerics / Invalid Timestamps / Invalid Amounts / Invalid Labels:** `0`
- **Zero-Amount Transactions Retained:** `181` (`$0.00` card-verification events)
- **Amount IQR Outliers Audited & Retained:** `3,260` (`Amount > $182.45` fence; preserved so high-value fraud signals are scored rather than discarded)
- **Data Quality Status:** `WARNING` (due to the `10` exact duplicate rows detected and removed)

---

## 13. Fraud Detection Algorithms

All thresholds and weights are configurable in `config/dataset_config.json`:

1. **Rule 1 — High-Value Transaction (`Weight: 20`):** Flags `Amount >= max(95th percentile, Q3 + 3.0 * IQR)`.
2. **Rule 2 — Velocity Anomaly (`Weight: 25`):** Flags `>= 4` transactions within a rolling `300`-second window grouped by `velocity_group_key` (quantized amount band + 6-bit sign signature of `V1`–`V6`, documented proxy for anonymized PANs).
3. **Rule 3 — Midnight / Unusual Time (`Weight: 15`):** Flags transactions occurring between `00:00` and `05:59` using exact integer modular arithmetic on `Time`, accurately separating `23:59` (boundary, not midnight) from `00:00`–`05:59`.
4. **Rule 4 — Duplicate / Suspicious Near-Duplicate (`Weight: 20`):** Distinguishes exact duplicates (dropped in cleaning) from near-duplicate transactions sharing identical 2-decimal `Amount` and `velocity_group_key` within `120` seconds.
5. **Rule 5 — Statistical Outlier (`Weight: 40`):** Flags multivariate anomalies across `V1`–`V28` with `>= 4` components outside `1.5 * IQR` fences AND root-mean-square robust MAD Z-score `>= 4.2`.

**Composite Risk Bands & Flagging:**
- `Low`: `0–24.99` | `Medium`: `25–44.99` | `High`: `45–74.99` | `Critical`: `75+`
- `fraud_flag = 1` whenever `risk_score >= 40`.

---

## 14. SQL Database Design

Implemented across `database/01_create_tables.sql` through `06_validation.sql` for Oracle 19c+:
- **Tables:** `FACT_TRANSACTIONS`, `DIM_TIME`, `DIM_RISK_PROFILE`, `DIM_INGESTION_BATCH`.
- **Constraints & Indexes:** Primary keys, foreign keys, `CHECK` constraints (`tx_hour BETWEEN 0 AND 23`, `fraud_label IN (0,1)`, `risk_level`), and composite analytical indexes (`IDX_FACT_TX_VEL_GROUP`, `IDX_FACT_TX_LABEL_FLAG`, `IDX_FACT_TX_RISK_SCORE`).
- **Window Functions (`04_analysis_queries.sql`):** `COUNT(*) OVER (PARTITION BY velocity_group_key ORDER BY tx_time_seconds RANGE BETWEEN 300 PRECEDING AND CURRENT ROW)`, `LAG()`, `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`.
- **Views (`05_views.sql`):** `VW_FRAUD_SUMMARY`, `VW_RISK_DISTRIBUTION`, `VW_RULE_PERFORMANCE`, `VW_HOURLY_FRAUD_ANALYSIS`, `VW_DAILY_FRAUD_ANALYSIS`, `VW_AMOUNT_ANALYSIS`, `VW_FLAGGED_TRANSACTIONS`.

---

## 15. ER Diagram

![Star Schema ER Diagram](../schema/er_diagram.png)

Full Mermaid schema and cardinality rules are documented in [schema/er_diagram.md](../schema/er_diagram.md).

---

## 16. Power BI Deliverables and Status

Prepared via `powerbi/powerbi_export.csv` (`28,471` rows, `29` columns), [powerbi/DAX_Measures.md](../powerbi/DAX_Measures.md), and [powerbi/README_POWERBI.md](../powerbi/README_POWERBI.md) covering six interactive pages:
1. **Executive Overview** (KPI cards, fraud trend, class balance, risk distribution)
2. **Fraud Analysis** (confusion matrix, actual vs. predicted, fraudulent amount exposure)
3. **Risk Analysis** (Low/Medium/High/Critical breakdown, risk score histogram, high-risk table)
4. **Fraud Rule Performance** (triggers, TP, precision per rule via `Rule_Performance_Summary`)
5. **Time Analysis** (fraud by hour, day, midnight window, time-bucket drill-down)
6. **Transaction Details** (searchable transaction audit table with triggered rules and explanations)

The `.pbix` file has not been created or verified, and no Power BI screenshots are included. The root file `powerbi/powerbi_export.csv` is authoritative; `powerbi/datasets/powerbi_export.csv` is its generated byte-for-byte copy. Global slicers in the specification: Date/Time, Risk Level, Fraud Label, Transaction Amount, and Fraud Rule.

---

## 17. KPI Definitions

Complete mathematical formulas and interpretations are documented in [reports/KPI_definitions.md](KPI_definitions.md), including Precision, Recall, F1-score, Specificity, False Positive Rate, Fraud Rate, and per-rule Precision.

---

## 18. Results and Analysis

Observed results on `creditcard_demo.csv` (`28,471` cleaned transactions, `49` frauds):

| Metric | Observed Value |
| --- | ---: |
| **True Positives (TP)** | 31 |
| **False Positives (FP)** | 1,195 |
| **False Negatives (FN)** | 18 |
| **True Negatives (TN)** | 27,227 |
| **Precision** | 2.53% |
| **Recall (Fraud Detection Rate)** | 63.27% |
| **F1-Score** | 4.86% |
| **Specificity** | 95.80% |
| **Accuracy** | 95.74% |
| **False Positive Rate** | 4.2045% |

**Per-Rule Breakdown (`VW_RULE_PERFORMANCE`):**

| Rule | Triggers | True Positives | False Positives | Precision |
| --- | ---: | ---: | ---: | ---: |
| **Statistical Outlier** | 623 | 31 | 592 | 4.98% |
| **Duplicate / Suspicious** | 782 | 5 | 777 | 0.64% |
| **Midnight / Unusual Time** | 2,374 | 12 | 2,362 | 0.51% |
| **High Value Transaction** | 1,424 | 3 | 1,421 | 0.21% |
| **Velocity Anomaly** | 3,644 | 2 | 3,642 | 0.05% |

See [reports/insights_summary.md](insights_summary.md) for detailed operational findings.

---

## 19. Testing

All **22 automated unit, API, and SQL reconciliation tests** in `backend/tests/` executed via `python -m pytest backend tests -v` passed in the current Windows environment. Full results and limitations are documented in [reports/documentation/TESTING_REPORT.md](documentation/TESTING_REPORT.md).

---

## 20. Limitations

1. **Anonymised Identity Columns:** Lack of real card PANs or merchant IDs requires a derived behavioral proxy (`velocity_group_key`) for velocity checks, increasing velocity false positives.
2. **Rule-Based Precision Ceiling:** On `0.1721%` prevalence data, unweighted or static rule alerts generate `1,195` false positives (`2.53%` precision), requiring analyst triage.
3. **External tool verification:** Automated SQL checks ran against SQLite via SQLAlchemy; Oracle execution and Power BI Desktop PBIX generation remain pending because those tools were unavailable.

---

## 21. Future Scope

1. Add a supervised ML scoring layer (class-weighted Logistic Regression, Random Forest, or XGBoost) calibrated alongside explainable rule reason codes.
2. Connect `backend/app/database.py` directly to Oracle Autonomous Database using `oracledb` thin mode with SQL*Loader bulk ingestion.
3. Add streaming event ingestion (Kafka / WebSockets) for sub-second fraud scoring.

---

## 22. Conclusion

The **Credit Card Transaction and Fraud Pattern Analysis System** implements and verifies its Python pipeline, five explainable fraud rules, SQL analysis on SQLite, FastAPI service, notebook, and automated tests. Its current sample results are `63.27%` Recall, `2.53%` Precision, and `4.86%` F1. The Oracle SQL files are not executed on Oracle, and the editable Power BI PBIX and final demonstration video remain incomplete; these items are identified in the traceability matrix.

---

## 23. References

1. Andrea Dal Pozzolo, Olivier Caelen, Reid A. Johnson, Gianluca Bontempi. *Calibrating Probability with Undersampling for Unbalanced Classification.* IEEE SSCI, 2015. (ULB Credit Card Fraud Detection Dataset: `https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud`).
2. Oracle Database 19c SQL Language Reference (Analytic Window Functions & Star Schema Constraints).
3. FastAPI & Pydantic v2 Official Documentation (`https://fastapi.tiangolo.com/`).
4. SQLAlchemy 2.0 Documentation (`https://docs.sqlalchemy.org/`).
5. Microsoft Power BI DAX Reference (`https://learn.microsoft.com/en-us/dax/`).
