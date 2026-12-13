# Oracle SQL Execution Report

## Status

**PARTIAL — Oracle execution is unverified.** The review machine has no Oracle SQL*Plus command or Oracle database instance. No Oracle connection was made and no Oracle execution evidence or screenshots were produced. Do not interpret SQLite execution as Oracle verification.

## Project SQL files

| File | Purpose | Current evidence |
|---|---|---|
| `01_create_tables.sql` | Create the fact and dimension tables | File present; Oracle execution unavailable |
| `02_constraints.sql` | Add keys, checks, and relational constraints | File present; Oracle execution unavailable |
| `03_insert_sample_data.sql` | Seed a small sample, including time-boundary examples | File present; Oracle execution unavailable |
| `prepare_oracle_load.py` and `sqlldr/*.ctl` | Prepare dimensions and bulk-load the full cleaned transaction data | CSV preparation can be verified locally; SQL*Loader not run |
| `04_analysis_queries.sql` | Run analytical queries, including window functions | All nine statements were run by `run_sql_on_sqlite.py`; this is SQLite evidence only |
| `05_views.sql` | Define seven analytical views | File present; Oracle execution unavailable |
| `06_validation.sql` | Validate Oracle data and relationships | File present; Oracle execution unavailable |

The separate SQLite-backed SQLAlchemy implementation is exercised by the API tests and generated pipeline outputs. The SQLite runner mechanically changes Oracle `FETCH FIRST` row limits to SQLite `LIMIT`; it does not prove that Oracle DDL, SQL*Loader, views, constraints, or every Oracle query executes successfully.

## Local verification performed

- `python database/run_sql_on_sqlite.py`: **9/9 analytical statements completed on SQLite**.
- `python tools/generate_outputs.py`: SQL/Python rule reconciliation **5/5 rules matched**.
- `python -m pytest backend tests -v`: the project test suite passed in the current environment.
- Oracle-specific execution: **not run**.

## Run on Oracle 19c or later

1. Create a clean Oracle schema and connect with SQL Developer or SQL*Plus.
2. Review the destructive drop/recreate operations in `01_create_tables.sql` before running it against any schema with data.
3. Run `01_create_tables.sql`, then `02_constraints.sql`.
4. Choose one loading path. For a small sample, run `03_insert_sample_data.sql`. For the full data, do **not** run that sample script: it inserts sample transaction IDs and a sample batch. Instead, from the repository root run `python database/prepare_oracle_load.py`, then load dimensions in this order using `database/sqlldr/dim_time.ctl`, `risk_profile.ctl`, and `batch.ctl`, followed by `transactions.ctl`. Each control file reads its generated CSV relative to the repository root.
5. Run `05_views.sql`, then `04_analysis_queries.sql` and `06_validation.sql`.
6. Save the genuine Oracle version, execution transcript, row counts, validation outputs, and any corrected script versions. Update this report only after that run succeeds.

## Remaining work

- Execute the DDL, constraints, loader, views, queries, and validations on Oracle 19c+.
- Resolve any Oracle-specific errors found and record actual results.
- Add screenshots or transcripts produced by the real Oracle environment. None are included in this report.
