# Database Documentation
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
| sqlldr/transactions.ctl + prepare_oracle_load.py | Bulk load of all 28,471 rows | CSV prep executed; sqlldr not executed |
| 04_analysis_queries.sql | Window-function queries (COUNT OVER RANGE, LAG, ROW_NUMBER, RANK, DENSE_RANK) | **9/9 executed on SQLite**, Oracle not executed |
| 05_views.sql | 7 analytical views | Equivalent SQLite views created by `backend/app/database.py` and queried live; Oracle file not executed |
| 06_validation.sql | Integrity checks | Not executed on Oracle; equivalent API test passes |

Velocity check (window function): `COUNT(*) OVER (PARTITION BY velocity_group_key ORDER BY tx_time_seconds RANGE BETWEEN 300 PRECEDING AND CURRENT ROW)`; >= 4 triggers the rule. Python and SQL reconciliation: rules matched 5/5 (`reports/outputs/sql_python_reconciliation.csv`).

Sample outputs: `reports/outputs/sql_query_outputs/`.
