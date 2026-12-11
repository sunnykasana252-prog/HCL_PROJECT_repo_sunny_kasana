"""Prepare Oracle bulk-load CSVs from the executed pipeline output (Oracle itself is NOT required to run this).

    python database/prepare_oracle_load.py
Creates data/processed/oracle_load_fact.csv, oracle_load_dim_time.csv and oracle_load_batch.csv.
"""
import sys, uuid
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from app.services.pipeline import pipeline_state

summary, q = pipeline_state.load_demo_dataset()
df = pipeline_state.processed_df
out = ROOT / "data" / "processed"
cols = ["transaction_id","batch_id","time_id","risk_profile_id","tx_time_seconds","tx_timestamp_iso","Amount","fraud_label","fraud_flag",
        "risk_score","risk_level","rule_high_amount","rule_velocity","rule_midnight","rule_duplicate","rule_outlier","velocity_tx_count",
        "outlier_score","is_duplicate_suspect","velocity_group_key","triggered_rules_text","explanation_summary"]
d = df.copy(); d["batch_id"] = q.batch_id
if "time_id" not in d.columns:
    d["time_id"] = d["tx_day"] * 1440 + d["tx_hour"] * 60 + d["tx_minute"]
d[cols].to_csv(out / "oracle_load_fact.csv", index=False)
d[["time_id","tx_day","tx_hour","tx_minute","time_bucket","is_midnight","is_midnight_boundary"]].drop_duplicates("time_id").to_csv(out / "oracle_load_dim_time.csv", index=False)
print("rows:", len(d), "-> data/processed/oracle_load_*.csv")
