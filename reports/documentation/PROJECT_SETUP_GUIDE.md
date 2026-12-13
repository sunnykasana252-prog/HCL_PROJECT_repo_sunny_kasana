# Project Setup Guide (Windows + VS Code)
```powershell
# Run these commands from the cloned repository root.
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python notebooks\fraud_analysis_pipeline.py          # cleaning + rules + SQL + exports
python tools\generate_outputs.py                     # all reports and charts
python database\run_sql_on_sqlite.py                 # window-function queries on SQLite
python -m pytest backend tests -v                    # 22 tests
python -m uvicorn app.main:app --app-dir backend --reload --port 8000  # API at http://localhost:8000/docs
```
Notebook: open `notebooks/fraud_analysis.ipynb` in VS Code, select the `.venv` kernel, Run All.
Oracle (optional, not tested here): run `database/01..03`, then `python database/prepare_oracle_load.py` and `sqlldr` with `database/sqlldr/transactions.ctl`.
Power BI: follow `powerbi/README_POWERBI.md` and `powerbi/dashboard/DASHBOARD_BUILD_SPEC.md`.
To rebuild the raw sample from the full ULB file: `python prepare_dataset.py` (needs internet or `data/raw/creditcard.csv`).
