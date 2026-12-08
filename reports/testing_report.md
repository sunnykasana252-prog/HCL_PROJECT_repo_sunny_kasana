# Testing & Validation Report

**Test Runner:** `pytest 9.2.0` (Python `3.14.3`)
**Command Executed:** `cd backend && ..\.venv\Scripts\python.exe -m pytest -v`
**Execution Date:** `2026-12-08`
**Summary:** **15 passed, 0 failed** in `12.28s`

---

## 1. Automated Test Cases Matrix (Pytest)

| ID | Requirement Area | Test Case (`backend/tests/...`) | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Missing Values & Invalid Numerics | `test_cleaning.py::test_handles_missing_values_and_invalid_numeric` | Non-numeric string coerced to NaN, missing PCA cells median-imputed, status `WARNING` | `missing_values >= 1`, `invalid_numeric_values >= 1`, 0 remaining NaNs | **PASS** |
| TC-02 | Duplicate Rows | `test_cleaning.py::test_drops_exact_duplicate_rows` | 2 exact duplicate rows removed (`7 -> 5`) and audited | `duplicate_rows == 2`, `rows_after_cleaning == 5` | **PASS** |
| TC-03 | Negative & Zero Amounts | `test_cleaning.py::test_removes_negative_amounts_and_retains_zero_amount` | Negative amount dropped; `$0.00` card check retained | `invalid_amounts == 1`, `zero_amount_rows == 1`, all amounts `>= 0` | **PASS** |
| TC-04 | Invalid Labels & Timestamps | `test_cleaning.py::test_removes_invalid_fraud_labels_and_invalid_timestamps` | `Class=2` and `Time=-10` dropped; only `{0, 1}` kept | `invalid_labels == 1`, `invalid_timestamps == 1`, `rows_after_cleaning == 4` | **PASS** |
| TC-05 | Schema Validation | `test_cleaning.py::test_rejects_missing_required_columns` | Missing `Time`/`Amount`/`Class` raises `DataValidationError` | `DataValidationError` raised cleanly | **PASS** |
| TC-06 | Midnight Boundaries | `test_fraud_rules.py::test_midnight_boundary_edge_cases` | `23:59` (`rule_midnight=0`, boundary=1), `00:00` & `00:01` (`rule_midnight=1`), `06:00` (`rule_midnight=0`) | Exact boundary mapping verified for all 4 timestamps | **PASS** |
| TC-07 | Near-Duplicate Transactions | `test_fraud_rules.py::test_near_duplicate_detection_distinguished_from_exact_duplicates` | Matching amount+cohort within 120s retained in cleaning and flagged by Rule 4 | 3 rows kept; `rule_duplicate == [0, 1, 0]` | **PASS** |
| TC-08 | High-Value Transactions | `test_fraud_rules.py::test_high_value_transaction_rule` | `$4,500` outlier exceeds percentile/IQR fence and triggers Rule 1 | `rule_high_amount == 1` on `$4,500`, `0` on baseline | **PASS** |
| TC-09 | Velocity Anomaly | `test_fraud_rules.py::test_velocity_anomaly_rolling_window` | 5 cohort tx within 200s produce rolling counts `[1,2,3,4,5]` and trigger at `>= 4` | `velocity_tx_count == [1,2,3,4,5]`, `rule_velocity == [0,0,0,1,1]` | **PASS** |
| TC-10 | Statistical Outliers | `test_fraud_rules.py::test_statistical_outlier_rule_on_pca_features` | Extreme multi-component PCA row triggers Rule 5 and sets `fraud_flag=1` | `rule_outlier == 1`, `fraud_flag == 1`, `risk_score >= 40` | **PASS** |
| TC-11 | Confusion Matrix & Precision/Recall | `test_evaluation.py::test_confusion_matrix_and_metrics_formulas` | `TP=3, FP=2, FN=1, TN=4` yields `Precision=60.0%`, `Recall=75.0%`, `F1=66.67%` | Exact match within `0.01%` | **PASS** |
| TC-12 | Zero-Fraud Edge Case | `test_evaluation.py::test_handles_zero_fraud_dataset_gracefully` | Zero `Class=1` rows returns `0.0%` metrics without division-by-zero | `has_fraud_labels is False`, metrics `0.0%`, valid insight text | **PASS** |
| TC-13 | API Endpoints & Response Schema | `test_api.py::test_health_and_core_endpoints` | `GET /api/health`, `/api/metrics`, `/api/transactions`, `/api/analysis`, `/api/rules`, `/api/data-quality` return `200` | All endpoints returned HTTP `200` with expected keys | **PASS** |
| TC-14 | CSV Upload & Validation | `test_api.py::test_csv_upload_and_invalid_upload_handling` | Non-CSV rejected (`400`); 42-row CSV cleaned to 40 rows (`1` dup, `1` negative amt) | HTTP `400` on `.txt`; HTTP `200` on CSV with exact audit counts | **PASS** |
| TC-15 | SQL Integrity & View Reconciliation | `test_api.py::test_sql_integrity_and_view_reconciliation` | 0 orphan FKs, 0 risk-band mismatches, `VW_FRAUD_SUMMARY` equals API summary | All SQL constraints and all 7 analytical views reconciled exactly | **PASS** |

---

## 2. Pipeline & Database Verification Checks

- **Dataset Preparation (`python prepare_dataset.py`):** Verified download of authentic ULB dataset (`284,807` rows, `31` columns, `492` frauds) and generation of `data/raw/creditcard_demo.csv` (`28,481` rows, `49` frauds, `seed=42`, `7.60 MB`).
- **Pipeline CLI (`python notebooks/fraud_analysis_pipeline.py`):** Verified end-to-end execution producing `cleaned_transactions.csv`, `data_quality_report.csv`, `data_quality_summary.json`, `fraud_analytics.db`, and `powerbi/powerbi_export.csv`.
- **Jupyter Notebook (`notebooks/fraud_analysis.ipynb`):** Executed cleanly via `jupyter nbconvert --execute` with all EDA plots and SQL summaries rendered.
- **SQLite Window & View Check:** Verified `VW_FLAGGED_TRANSACTIONS` (`1,226` rows) and `RANK() / DENSE_RANK()` over `FACT_TRANSACTIONS` (`28,471` rows).
- **Note on External Desktop/Enterprise Tools:** Oracle Database 19c+ server execution, Power BI Desktop GUI `.pbix` rendering, and Docker container builds were not executed in this local Windows sandbox environment; Oracle SQL syntax was authored for 19c+ compatibility and mirrored locally in SQLite.
