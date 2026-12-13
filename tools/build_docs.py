"""Build all Markdown documentation from the real generated outputs (reports/outputs)."""
import json, re, platform
from importlib.metadata import version
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
O = ROOT / "reports" / "outputs"; D = ROOT / "reports" / "documentation"; D.mkdir(parents=True, exist_ok=True)
k = json.loads((O / "kpi_summary.json").read_text()); q = json.loads((O / "data_quality_summary.json").read_text())
rp = pd.read_csv(O / "fraud_rule_performance.csv"); rd = pd.read_csv(O / "risk_distribution.csv")
hr = pd.read_csv(O / "hourly_fraud_analysis.csv"); mid = pd.read_csv(O / "midnight_analysis.csv"); am = pd.read_csv(O / "amount_outlier_analysis.csv")
tests = (O / "pytest_results.txt").read_text().strip().splitlines()[-1].strip("= ")
n_pass = int(re.search(r"(\d+) passed", tests).group(1))
environment = (f"Python {platform.python_version()} on {platform.system()}, pandas {version('pandas')}, "
               f"NumPy {version('numpy')}, FastAPI {version('fastapi')}, pytest {version('pytest')}")
def tbl(df): return "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n" + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in df.values)
top_hr = hr.sort_values("fraud", ascending=False).head(3)
NOTE = ("> **Time-axis caveat:** the ULB dataset only provides `Time` = seconds since the first transaction. The project assumes the first "
        "transaction occurred at 00:00 on a reference date (2023-09-01), so 'midnight' means 'hours 00-05 of the dataset clock', not verified real-world local time.")
LIMS = [
 "Only the 10% stratified demo sample (28,481 rows, 49 frauds) is analysed; very few positives make precision/recall estimates statistically fragile.",
 "Results are in-sample: rule parameters (e.g. outlier z-threshold 4.2, weights, flag threshold 40) were not validated on a held-out set.",
 "The dataset has no cardholder or merchant ID. Velocity and duplicate rules use a derived 'behavioural cohort' (amount band + PCA sign pattern) as a proxy for a card.",
 "Time is relative to the first transaction; the 23:59 to 00:00 'midnight' logic is correct arithmetically but the calendar anchor is an assumption.",
 f"Rule quality is uneven: only the Statistical Outlier rule (precision {rp.loc[rp.rule=='Statistical Outlier','precision_pct'].iloc[0]}%) is clearly informative; Velocity ({rp.loc[rp.rule=='Velocity Anomaly','precision_pct'].iloc[0]}%) is below the {k['fraud_rate_pct']}% base rate, so it adds alert noise.",
 "Overall precision is low (%.2f%%): about %d false alerts per true fraud caught." % (k['precision_pct'], round(k['FP']/k['TP'])),
 "Oracle scripts were not executed (no Oracle instance); they were verified only by static review, a mechanical SQLite translation of the analytical queries, and tests of config/SQL consistency.",
 "No .pbix file was created (Power BI Desktop unavailable); only the dataset, DAX measures and build specification are delivered.",
 "The outlier rule relies on PCA components V1-V28 that are precomputed in Python; it cannot be recomputed in pure SQL, so SQL stores the Python-derived flag.",
]
def w(name, text): (D / name).write_text(text, encoding="utf-8")

w("KPI_DEFINITIONS.md", f"""# KPI Definitions
All values below are the actual outputs of `python tools/generate_outputs.py` (file `reports/outputs/kpi_summary.json`).

| KPI | Formula | Actual value | Interpretation / business relevance |
|---|---|---|---|
| Total transactions | COUNT(transaction_id) | {k['total_transactions']:,} | Volume after cleaning (28,481 raw minus {q['duplicate_rows']} exact duplicates). |
| Labelled fraud | SUM(fraud_label=1) | {k['labelled_fraud']} | Ground truth from the `Class` column. |
| Fraud rate | fraud / total x 100 | {k['fraud_rate_pct']}% | Extreme class imbalance. |
| Flagged transactions | SUM(risk_score >= {k['flag_threshold_score']:.0f}) | {k['flagged_transactions']:,} ({k['flagged_rate_pct']}%) | Alerts an analyst team must review. |
| True positives | flagged AND fraud | {k['TP']} | Fraud caught. |
| False positives | flagged AND legitimate | {k['FP']:,} | Alert fatigue / customer friction. |
| False negatives | not flagged AND fraud | {k['FN']} | Missed fraud. |
| True negatives | not flagged AND legitimate | {k['TN']:,} | Correctly cleared. |
| Precision | TP/(TP+FP) | {k['precision_pct']}% | Share of alerts that are real fraud ({k['precision_lift_vs_base_rate_x']}x lift over base rate). |
| Recall | TP/(TP+FN) | {k['recall_pct']}% | Share of fraud caught. |
| F1-score | 2TP/(2TP+FP+FN) | {k['f1_pct']}% | Harmonic mean (computed from raw counts, not rounded P/R). |
| Specificity | TN/(TN+FP) | {k['specificity_pct']}% | Legitimate transactions left alone. |
| False-positive rate | FP/(FP+TN) | {k['false_positive_rate_pct']}% | Legitimate transactions wrongly flagged. |
| Accuracy | (TP+TN)/Total | {k['accuracy_pct']}% | Misleading here: an all-legitimate model scores {k['naive_all_legitimate_accuracy_pct']}%. |
| Fraud value caught | SUM(Amount | TP) | ${k['fraud_amount_caught']:,.2f} of ${k['fraud_amount']:,.2f} | Monetary exposure covered. |

## Risk score and categories
Risk score = 20 x HighValue + 25 x Velocity + 15 x Midnight + 20 x Duplicate + 40 x Outlier (weights from `config/dataset_config.json`).
Low < 25, Medium 25-44.99, High 45-74.99, Critical >= 75. Flag when score >= 40.
""")

w("DATA_QUALITY_REPORT.md", f"""# Data-Quality Report
Source: `data/raw/creditcard_demo.csv` (10% stratified chronological sample of the ULB Credit Card Fraud dataset). Status: **{q['status']}**.

| Check | Actual result | Interpretation |
|---|---|---|
""" + "\n".join(f"| {c['check']} | {c['result']} | {c['detail']} |" for c in q["checks"]) + f"""

## Interpretation
- 10 exact duplicate rows were removed (28,481 to 28,471). Status WARNING reflects this removal, not data corruption.
- No missing values, invalid amounts, timestamps or labels were found.
- {q['zero_amount_rows']} zero-amount rows are kept as card-verification events.
- {q['outlier_count']:,} amount outliers (IQR) are retained: legitimate high spend is not an error, and excluding them would remove fraud signal.
- Imbalance: {q['fraud_rows']} fraud vs {q['legitimate_rows']:,} legitimate ({q['fraud_percentage']}%). Handled by evaluating precision/recall/F1 rather than accuracy.
- Time range: {q['time_range_seconds']}.

{NOTE}
""")

w("INSIGHTS_SUMMARY.md", f"""# Insights Summary (all figures from executed outputs)
1. **Imbalance:** {k['labelled_fraud']} frauds in {k['total_transactions']:,} rows ({k['fraud_rate_pct']}%). A do-nothing model is {k['naive_all_legitimate_accuracy_pct']}% 'accurate', so accuracy is not used for judging the rules.
2. **Overall performance at threshold {k['flag_threshold_score']:.0f}:** {k['flagged_transactions']:,} flagged; TP={k['TP']}, FP={k['FP']:,}, FN={k['FN']}; precision {k['precision_pct']}%, recall {k['recall_pct']}%, F1 {k['f1_pct']}%.
3. **Best rule:** Statistical Outlier catches all {int(rp.loc[rp.rule=='Statistical Outlier','true_positives'].iloc[0])} true positives of the system and has {rp.loc[rp.rule=='Statistical Outlier','precision_pct'].iloc[0]}% precision. The score threshold of 40 means the outlier rule alone is enough to raise a flag, so overall results are essentially the outlier rule's results.
4. **Weak rules:** Velocity ({rp.loc[rp.rule=='Velocity Anomaly','precision_pct'].iloc[0]}%) and High Value ({rp.loc[rp.rule=='High Value Transaction','precision_pct'].iloc[0]}%) have precision at or below the {k['fraud_rate_pct']}% base rate; in this dataset fraud is not concentrated in high amounts (the $500+ tier has {int(am.loc[am.amount_tier=='High ($500+)','fraud'].iloc[0])} frauds).
5. **Midnight:** fraud rate is {mid.loc[mid.is_midnight==1,'fraud_rate_pct'].iloc[0]}% in hours 00-05 vs {mid.loc[mid.is_midnight==0,'fraud_rate_pct'].iloc[0]}% otherwise (about {mid.loc[mid.is_midnight==1,'fraud_rate_pct'].iloc[0]/mid.loc[mid.is_midnight==0,'fraud_rate_pct'].iloc[0]:.1f}x higher, but only {int(mid.loc[mid.is_midnight==1,'fraud'].iloc[0])} frauds, so treat as indicative).
6. **Risk bands:** fraud rate rises with band: """ + ", ".join(f"{r.risk_level} {r.fraud_rate_pct}%" for r in rd.itertuples()) + f""". The Critical band has only {int(rd.transactions.iloc[3])} rows.
7. **Hours with most fraud:** """ + ", ".join(f"hour {int(r.tx_hour)} ({int(r.fraud)})" for r in top_hr.itertuples()) + f""".
8. **Recommendation:** use the outlier score as the primary signal, review the velocity cohort definition (needs a real card ID), and tune the flag threshold using a held-out set.

{NOTE}
""")

w("TESTING_REPORT.md", f"""# Testing Report
Environment: {environment}.

## Commands executed and results
| Command | Actual result |
|---|---|
| `python -m pytest backend tests -v` | **{tests}** |
| `python notebooks/fraud_analysis_pipeline.py` | Completed; 28,481 raw -> 28,471 clean rows |
| `python tools/generate_outputs.py` | Completed; SQL view vs Python reconciliation 5/5 rules match |
| `python database/run_sql_on_sqlite.py` | 9/9 analytical queries from `04_analysis_queries.sql` executed on SQLite (FETCH FIRST translated to LIMIT) |
| `jupyter nbconvert --execute notebooks/fraud_analysis.ipynb` | Executed end-to-end without error; output saved in the system temporary folder |
| FastAPI `TestClient` | `/docs` and `/openapi.json` returned 200; unknown transaction returned 404; invalid pagination returned 422 |

## Test inventory ({n_pass} tests)
- Core tests: API (4), cleaning (5), evaluation (2), fraud rules (5).
- Added 6 (`tests/test_consistency.py`): SQL risk bands, velocity window and weights match JSON config; F1 uses unrounded precision/recall; 23:59:59 -> 00:00:00 midnight boundary; generated outputs reconcile (TP+FP+FN+TN = total).

## Not executed
- Oracle SQL scripts 01-03, 05, 06 and SQL*Loader (no Oracle instance). Script 04 only on SQLite.
- Power BI Desktop (no .pbix created).
- Docker build and final demonstration video.

## Defects found during testing
See PROJECT_DOCUMENTATION.md section "Changes made".
""")

w("DATABASE_DOCUMENTATION.md", f"""# Database Documentation
Star schema (see `schema/er_diagram.png`, generated from `database/01_create_tables.sql`).

| Table | Type | PK | Description |
|---|---|---|---|
| FACT_TRANSACTIONS | Fact | transaction_id | One row per cleaned transaction: amount, labels, 5 rule flags, risk score/level, velocity count, outlier score, explanation. |
| DIM_TIME | Dimension | time_id | Minute-level bucket (day, hour, minute, time bucket, midnight flags). |
| DIM_RISK_PROFILE | Dimension | risk_profile_id | Low/Medium/High/Critical bands with recommended action. |
| DIM_INGESTION_BATCH | Dimension | batch_id | Per-run audit: raw/clean rows, duplicates, quality status. |

Foreign keys on FACT_TRANSACTIONS: time_id, risk_profile_id, batch_id (1 dimension row : N fact rows).

| Script | Purpose | Execution status |
|---|---|---|
| 01_create_tables.sql | Oracle DDL (drops + 4 tables) | Not executed (no Oracle) |
| 02_constraints.sql | PK/FK/CHECK constraints | Not executed (no Oracle) |
| 03_insert_sample_data.sql | Risk bands + 5 sample facts incl. 23:59/00:00 boundary | Not executed (no Oracle) |
| sqlldr/transactions.ctl + prepare_oracle_load.py | Bulk load of all {k['total_transactions']:,} rows | CSV prep executed; sqlldr not executed |
| 04_analysis_queries.sql | Window-function queries (COUNT OVER RANGE, LAG, ROW_NUMBER, RANK, DENSE_RANK) | **9/9 executed on SQLite**, Oracle not executed |
| 05_views.sql | 7 analytical views | Equivalent SQLite views created by `backend/app/database.py` and queried live; Oracle file not executed |
| 06_validation.sql | Integrity checks | Not executed on Oracle; equivalent API test passes |

Velocity check (window function): `COUNT(*) OVER (PARTITION BY velocity_group_key ORDER BY tx_time_seconds RANGE BETWEEN 300 PRECEDING AND CURRENT ROW)`; >= 4 triggers the rule. Python and SQL reconciliation: rules matched 5/5 (`reports/outputs/sql_python_reconciliation.csv`).

Sample outputs: `reports/outputs/sql_query_outputs/`.
""")

w("DATA_DICTIONARY.md", """# Data Dictionary
| Column | Type | Description |
|---|---|---|
| Time | float | Seconds since the first transaction (original ULB field). |
| V1-V28 | float | PCA-anonymised features (original ULB). |
| Amount | float | Transaction amount (USD). |
| Class | int | 1 = labelled fraud, 0 = legitimate (ground truth). |
| transaction_id | int | Row identifier assigned during cleaning. |
| tx_time_seconds / tx_timestamp_iso | float / text | Offset and derived timestamp (reference start 2023-09-01 00:00:00, assumption). |
| tx_day, tx_hour, tx_minute | int | Integer-derived calendar parts. |
| time_bucket | text | Late Night / Morning / Afternoon / Evening. |
| is_midnight, is_midnight_boundary | 0/1 | Hours 00-05 flag; boundary near 23:59 to 00:00. |
| amount_tier | text | Micro, Small, Medium, Elevated, High. |
| velocity_group_key | text | Behavioural-cohort proxy for a card (no card ID in dataset). |
| rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier | 0/1 | Rule triggers. |
| velocity_tx_count, outlier_score | int / float | Rolling 300 s cohort count; robust PCA outlier score. |
| risk_score, risk_level, risk_profile_id | float / text / int | Weighted score and band. |
| fraud_flag, fraud_label | 0/1 | Predicted vs actual. |
| triggered_rules_text, explanation_summary | text | Human-readable explanation. |
| actual_status, predicted_status, confusion_outcome | text | Power BI helper columns (TP/FP/FN/TN). |
""")

w("API_DOCUMENTATION.md", (ROOT / "docs" / "API_DOCUMENTATION.md").read_text(encoding="utf-8") + """

---
## Verification (this submission)
Run with uvicorn on port 8765: `/api/health`, `/api/summary`, `/api/metrics`, `/api/data-quality`, `/api/rule-performance`, `/api/transactions`, `/api/sql-analytics` returned HTTP 200; `/api/transactions/999999999` returned 404 with a JSON error. Note: the transactions endpoint paginates with `page`/`page_size` (a `limit` query parameter is ignored).
""")

w("PROJECT_SETUP_GUIDE.md", """# Project Setup Guide (Windows + VS Code)
```powershell
# Run these commands from the cloned repository root.
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python notebooks\\fraud_analysis_pipeline.py          # cleaning + rules + SQL + exports
python tools\\generate_outputs.py                     # all reports and charts
python database\\run_sql_on_sqlite.py                 # window-function queries on SQLite
python -m pytest backend tests -v                    # 22 tests
python -m uvicorn app.main:app --app-dir backend --reload --port 8000  # API at http://localhost:8000/docs
```
Notebook: open `notebooks/fraud_analysis.ipynb` in VS Code, select the `.venv` kernel, Run All.
Oracle (optional, not tested here): run `database/01..03`, then `python database/prepare_oracle_load.py` and `sqlldr` with `database/sqlldr/transactions.ctl`.
Power BI: follow `powerbi/README_POWERBI.md` and `powerbi/dashboard/DASHBOARD_BUILD_SPEC.md`.
To rebuild the raw sample from the full ULB file: `python prepare_dataset.py` (needs internet or `data/raw/creditcard.csv`).
""")

# Trace the student-supplied HCL Project 7 criteria to current repository evidence.
rows = [
 ("Problem statement and KPI definitions", "reports/problem_statement.md; reports/documentation/KPI_DEFINITIONS.md", "Definitions and formulas are documented", "Read-through; values reconcile to kpi_summary.json", "COMPLETE", "None"),
 ("ER or star-schema diagram", "schema/er_diagram.md; schema/er_diagram.png; database/01_create_tables.sql", "Diagram describes the four-table star schema", "Diagram generated from schema DDL; SQL model tests passed", "COMPLETE", "Oracle execution remains separate"),
 ("Python cleaning script and notebook", "backend/app/services/data_cleaning.py; notebooks/fraud_analysis.ipynb; notebooks/fraud_analysis_pipeline.py", f"Pipeline processed {q['rows_before_cleaning']:,} raw to {q['rows_after_cleaning']:,} cleaned rows", "Pipeline and notebook execution completed; pytest passed", "COMPLETE", "None"),
 ("At least three rule-based fraud checks", "backend/app/services/fraud_rules.py; config/dataset_config.json", "Five configured rules; 1,226 combined alerts", "Automated tests and generated per-rule output", "COMPLETE", "Results are in-sample"),
 ("Compare rule flags with labelled fraud; report precision and recall", "backend/app/services/evaluation.py; reports/outputs/confusion_matrix.csv; reports/outputs/kpi_summary.json", "49 labelled frauds, 1,226 flags, TP 31; precision 2.53%, recall 63.27%", "Independent metric recomputation and tests", "COMPLETE", "High false-positive count remains"),
 ("Imbalanced classes, duplicates, and midnight edge cases", "backend/app/services/data_cleaning.py; backend/app/services/feature_engineering.py; tests/", "0.1721% fraud prevalence; 10 exact duplicates removed; boundary logic retained", "Pipeline quality report and 23:59:59 to 00:00:00 automated test", "COMPLETE", "Dataset clock anchor is assumed"),
 ("Oracle SQL DDL, data load, analytical queries, and views", "database/*.sql; database/sqlldr/; database/ORACLE_SQL_EXECUTION_REPORT.md", "Oracle scripts are present; 9 analytical queries ran on the SQLite mirror", "Static file review and SQLite runner; Oracle client/server unavailable", "PARTIAL", "Execute scripts on Oracle 19c+ and add genuine execution evidence"),
 ("Power BI dashboard (.pbix) with slicers and drill-through", "powerbi/POWER_BI_DOCUMENTATION.md; powerbi/README_POWERBI.md; powerbi/dashboard/; powerbi/DAX_Measures.md", "Dataset, DAX, six-page specification and refresh guide; no PBIX or dashboard screenshots", "File inventory; Power BI Desktop unavailable", "PENDING", "Build, open, and verify the editable PBIX in Power BI Desktop"),
 ("Data-quality report", "reports/documentation/DATA_QUALITY_REPORT.md; data/processed/; reports/outputs/data_quality_summary.json", "WARNING: 10 exact duplicates removed; 28,471 valid rows", "Regenerated from pipeline outputs", "COMPLETE", "None"),
 ("Insights summary", "reports/documentation/INSIGHTS_SUMMARY.md; reports/insights_summary.md", "Current metrics and rule-level findings generated", "Regenerated from actual pipeline outputs", "COMPLETE", "None"),
 ("README and run instructions", "README.md; reports/documentation/PROJECT_SETUP_GUIDE.md", "Repository-root commands and current limitations documented", "Command paths reviewed against repository layout", "COMPLETE", "None"),
 ("GitHub repository", "https://github.com/sunnykasana252-prog/HCL_PROJECT_repo_sunny_kasana", "Public repository; final project changes pushed after validation", "Remote branch checked after push", "COMPLETE", "None"),
 ("Project demonstration video", "docs/DEMO_VIDEO_SCENE_PLAN.md", "6–8 minute factual script and capture plan prepared; no finished video file", "Repository file inventory; no video-editing or suitable narration tool available", "PARTIAL", "Record/edit/export the final video and add genuine screen captures"),
 ("FastAPI backend, API docs, and error handling", "backend/app/; docs/API_DOCUMENTATION.md", "Swagger/OpenAPI return 200; unknown transaction returns 404; invalid pagination returns 422", "Pytest plus in-process TestClient checks", "COMPLETE", "None"),
 ("Data and SQL exports reconcile", "reports/outputs/sql_python_reconciliation.csv; powerbi/powerbi_export.csv; powerbi/datasets/powerbi_export.csv", "Five rule counts match; main CSV is authoritative and copy is synchronized", "Output generation and content/hash comparison", "COMPLETE", "None"),
]
w("REQUIREMENT_TRACEABILITY_MATRIX.md", "# Requirement Traceability Matrix\n\n| Requirement | Implementation location | Evidence | Verification method | Status | Remaining work |\n|---|---|---|---|---|---|\n" + "\n".join("| " + " | ".join(r) + " |" for r in rows))
json.dump(rows, open(O / "_trace_rows.json", "w"))

chg = [
 ("F1-score computed from rounded precision/recall (gave 4.87%; exact value 4.86%)", "backend/app/services/evaluation.py", "Compute F1 from unrounded precision/recall", "Rounding before combining inflated F1; also corrected README, KPI and report text"),
 ("requirements.txt was a Windows-only pip freeze (pywinpty etc.) that fails to install on Linux/macOS", "requirements.txt", "Replaced with a minimal, portable dependency list", "Reproducible install"),
 ("Submission contained 748 MB .venv, caches and a 7.7 MB regenerable .db", ".gitignore / package", "Excluded from final archive", "Clean submission"),
 ("No Oracle bulk-load path for the full dataset", "database/sqlldr/transactions.ctl, database/prepare_oracle_load.py", "Added SQL*Loader control file and CSV preparation script", "Requirement: Oracle load scripts"),
 ("SQL window-function queries never executed outside the API", "database/run_sql_on_sqlite.py", "Added runner (9/9 executed)", "Evidence for SQL requirement"),
 ("ER diagram not guaranteed to match DDL", "tools/draw_er_diagram.py, schema/er_diagram.png", "Regenerated by parsing DDL", "Diagram/DDL consistency"),
 ("No cross-layer consistency tests", "tests/test_consistency.py", "Added 6 tests", "Config vs SQL vs outputs"),
 ("No real output reports/charts in the repo", "tools/generate_outputs.py, reports/outputs, reports/charts", "Added generator with independent metric recomputation", "Evidence-backed reports"),
]
json.dump({"changes": chg, "limits": LIMS, "tests": tests, "n_pass": n_pass}, open(O / "_doc_meta.json", "w"))
w("PROJECT_DOCUMENTATION.md", f"""# Project Documentation
**Credit Card Transaction and Fraud Pattern Analysis System** - Sunny Kasana (Roll No. 2500320101200), B.Tech CSE, CSE-36, ABES Engineering College, Ghaziabad - HCL Career Training Program, Project 7 (Banking and Finance).

## Pipeline
raw CSV -> cleaning (8 checks) -> feature engineering (time, midnight boundary, amount tier, cohort key) -> 5 rules -> weighted risk score -> evaluation -> SQLite star schema + views -> exports (CSV/JSON/Power BI) -> API.

## Rules
| Rule | Weight | Definition |
|---|---|---|
| High Value | 20 | Amount >= max(P95, Q3 + 3 x IQR) = ${k['high_amount_threshold']} |
| Velocity | 25 | >= 4 cohort transactions within 300 s |
| Midnight | 15 | hour 00:00-05:59 (integer arithmetic at 23:59 -> 00:00) |
| Duplicate | 20 | same amount + cohort within 120 s |
| Outlier | 40 | >= 4 PCA components outside IQR fences and robust MAD z >= 4.2 |

## Actual results
Precision {k['precision_pct']}%, recall {k['recall_pct']}%, F1 {k['f1_pct']}%, TP/FP/FN/TN = {k['TP']}/{k['FP']}/{k['FN']}/{k['TN']}. See INSIGHTS_SUMMARY.md and `reports/outputs/`.

## Changes made
| Original problem | File | Correction | Reason |
|---|---|---|---|
""" + "\n".join("| " + " | ".join(c) + " |" for c in chg) + "\n\n## Limitations\n" + "\n".join(f"- {l}" for l in LIMS) + f"\n\n{NOTE}\n")
print("docs written")
