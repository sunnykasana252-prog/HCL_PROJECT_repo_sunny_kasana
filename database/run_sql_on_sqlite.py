"""Execute the Oracle-style analytical queries (04_analysis_queries.sql) against the local SQLite mirror.

Only mechanical translation is applied: 'FETCH FIRST n ROWS ONLY' -> 'LIMIT n'. Oracle itself is NOT executed.
    python database/run_sql_on_sqlite.py
"""
import re, sys, sqlite3, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
db = ROOT / "data" / "processed" / "fraud_analytics.db"
if not db.exists():
    sys.exit("Run the pipeline first (python notebooks/fraud_analysis_pipeline.py)")
text = (ROOT / "database" / "04_analysis_queries.sql").read_text()
text = re.sub(r"FETCH FIRST (\d+) ROWS ONLY", r"LIMIT \1", text, flags=re.I)
stmts = [s.strip() for s in re.sub(r"--[^\n]*", "", text).split(";") if s.strip()]
out = ROOT / "reports" / "outputs" / "sql_query_outputs" / "oracle_script_04"
out.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(db); ok = 0
for i, s in enumerate(stmts, 1):
    try:
        cur = con.execute(s); rows = cur.fetchall(); hdr = [d[0] for d in cur.description]
        with (out / f"query_{i:02d}.csv").open("w", newline="") as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
        print(f"query {i:02d}: OK  rows={len(rows)}"); ok += 1
    except Exception as e:
        print(f"query {i:02d}: FAILED  {e}")
print(f"{ok}/{len(stmts)} statements executed on SQLite")
