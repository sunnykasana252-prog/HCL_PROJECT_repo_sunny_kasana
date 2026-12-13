# Testing and Validation Report

## Test run

- **Command:** `python -m pytest backend tests -v`
- **Environment:** Python 3.14.3, Windows; pandas 3.1.2; NumPy 2.5.5; FastAPI 0.168.0; pytest 9.2.0.
- **Result:** 22 passed, 0 failed, 1 dependency deprecation warning.
- **Warning:** Starlette reports that `httpx` through `TestClient` is deprecated and suggests `httpx2`. The test run still completed successfully.

Test inventory: API (4), data cleaning (5), evaluation (2), fraud rules (5), and cross-layer consistency (6).

## Additional verification

| Check | Result |
|---|---|
| `python notebooks/fraud_analysis_pipeline.py` | Completed: 28,481 source rows, 28,471 cleaned rows, 49 labelled frauds, 1,226 flags; F1 4.86%. |
| `python tools/generate_outputs.py` | Completed; independent metrics recomputed and all five SQL/Python rule totals matched. |
| `python database/run_sql_on_sqlite.py` | 9/9 analytical query statements executed on SQLite. |
| Jupyter notebook execution | `fraud_analysis.ipynb` executed end-to-end with `nbconvert`; executed copy was kept in a temporary validation folder. |
| FastAPI documentation and error handling | In-process `TestClient`: `/docs` 200, `/openapi.json` 200, unknown transaction 404, invalid pagination 422. |

## Not verified in this environment

- Oracle 19c execution and SQL*Loader; see `database/ORACLE_SQL_EXECUTION_REPORT.md`.
- Editable Power BI `.pbix`, dashboard interactions, and genuine dashboard screenshots; see `powerbi/POWER_BI_DOCUMENTATION.md`.
- Docker image/container execution.
- Final 6–8 minute demonstration video; the script and capture plan are in `docs/DEMO_VIDEO_SCENE_PLAN.md`.
