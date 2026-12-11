# Testing Report
Environment: Python 3.12.3, Linux, fresh virtual environment, pandas 3.1.2, numpy 2.5.5, FastAPI 0.166, pytest 9.2.0.

## Commands executed and results
| Command | Actual result |
|---|---|
| `python -m pytest backend tests -v` | **21 passed, 1 warning in 5.02s** |
| `python notebooks/fraud_analysis_pipeline.py` | Completed; 28,481 raw -> 28,471 clean rows |
| `python tools/generate_outputs.py` | Completed; SQL view vs Python reconciliation 5/5 rules match |
| `python database/run_sql_on_sqlite.py` | 9/9 analytical queries from `04_analysis_queries.sql` executed on SQLite (FETCH FIRST translated to LIMIT) |
| `jupyter nbconvert --execute notebooks/fraud_analysis.ipynb` | Executed end-to-end without error |
| `uvicorn app.main:app` + curl | /api/health, summary, metrics, data-quality, rule-performance, transactions, sql-analytics returned 200; unknown transaction id returned 404 |

## Test inventory (21 tests)
- Original 15: API (3), cleaning (5), evaluation (2), fraud rules (5).
- Added 6 (`tests/test_consistency.py`): SQL risk bands, velocity window and weights match JSON config; F1 uses unrounded precision/recall; 23:59:59 -> 00:00:00 midnight boundary; generated outputs reconcile (TP+FP+FN+TN = total).

## Not executed
- Oracle SQL scripts 01-03, 05, 06 and SQL*Loader (no Oracle instance). Script 04 only on SQLite.
- Power BI Desktop (no .pbix created).

## Defects found during testing
See PROJECT_DOCUMENTATION.md section "Changes made".
