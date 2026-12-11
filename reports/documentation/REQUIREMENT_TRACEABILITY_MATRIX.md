# Requirement Traceability Matrix

| HCL Requirement | Implementation File | Actual Output | Verification Status | Remaining Work |
|---|---|---|---|---|
| Python outlier detection and rule-based flags | backend/app/services/fraud_rules.py | 5 rules; 1,226 flagged; outlier rule 623 triggers | PASS | Rules not validated on held-out data |
| At least 3 fraud rules | fraud_rules.py, config/dataset_config.json | 5 rules implemented, per-rule table in fraud_rule_performance.csv | PASS | - |
| SQL window functions for velocity checks | database/04_analysis_queries.sql; backend/app/services/analytics.py | COUNT OVER RANGE 300 / LAG executed; 782 near-duplicate rows; 5/5 rule reconciliation with Python | PARTIAL | Executed on SQLite only; Oracle not available |
| Power BI flagged-transaction view (SQL) | database/05_views.sql (VW_FLAGGED_TRANSACTIONS) | Equivalent SQLite view queried by API | PARTIAL | Oracle script not executed |
| Power BI dashboard with slicers/drill-down (.pbix) | powerbi/DAX_Measures.md, powerbi/dashboard/DASHBOARD_BUILD_SPEC.md, powerbi/datasets/powerbi_export.csv | Dataset + DAX + spec only; no .pbix | FAIL | Build .pbix in Power BI Desktop |
| Credit-card fraud dataset | data/raw/creditcard_demo.csv | 28,481 rows, 31 columns | PASS | 10% sample of ULB data |
| Compare flagged counts against labelled fraud | backend/app/services/evaluation.py; reports/outputs/confusion_matrix.csv | Flagged 1,226 vs labelled 49; TP 31 | PASS | - |
| Precision and recall | evaluation.py; kpi_summary.json | Precision 2.53%, recall 63.27%, F1 4.86% (independently recomputed) | PASS | - |
| Imbalanced classes | evaluation.py (imbalance note), data_quality_report | Fraud rate 0.1721%; metrics beyond accuracy | PASS | No resampling used (rules are unsupervised) |
| Duplicate transaction handling | data_cleaning.py; fraud_rules.py rule 4 | 10 exact duplicates removed; 782 near-duplicates flagged | PASS | - |
| Midnight edge cases | feature_engineering.py; tests | 23:59:59 to 00:00:00 test passes; 159 boundary rows | PASS | Time anchor is an assumption (relative time) |
| Problem statement and KPI definitions | reports/problem_statement.md; reports/documentation/KPI_DEFINITIONS.md | Documented | PASS | - |
| ER / star-schema diagram | schema/er_diagram.png, tools/draw_er_diagram.py | Generated from DDL | PASS | - |
| Python cleaning script/notebook | data_cleaning.py; notebooks/fraud_analysis.ipynb | Notebook executed end-to-end | PASS | - |
| Oracle SQL scripts (DDL, load, queries, views) | database/*.sql, sqlldr/transactions.ctl | Written; not run on Oracle | PARTIAL | Execute on Oracle 19c+ |
| Data-quality report | reports/documentation/DATA_QUALITY_REPORT.md; data/processed/data_quality_report.csv | Status WARNING (10 duplicates) | PASS | - |
| Insights summary | reports/documentation/INSIGHTS_SUMMARY.md | Generated from outputs | PASS | - |
| GitHub repository | git history in original upload | Not pushed by this process | NOT TESTED | Push final archive |