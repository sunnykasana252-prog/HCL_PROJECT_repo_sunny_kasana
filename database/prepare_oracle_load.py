"""Prepare consistent Oracle dimension and fact CSVs from pipeline output.

Run from any directory with the repository's Python environment:
    python database/prepare_oracle_load.py

This creates five CSVs under data/processed. It does not connect to Oracle.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.services.pipeline import pipeline_state  # noqa: E402


def main() -> None:
    summary, quality = pipeline_state.load_demo_dataset()
    df = pipeline_state.processed_df.copy()
    out = ROOT / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)

    df["batch_id"] = summary.batch_id
    if "time_id" not in df.columns:
        df["time_id"] = df["tx_day"] * 1440 + df["tx_hour"] * 60 + df["tx_minute"]
    df["risk_profile_id"] = df["risk_level"].map(
        {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}
    )
    fact_cols = [
        "transaction_id", "batch_id", "time_id", "risk_profile_id", "tx_time_seconds",
        "tx_timestamp_iso", "Amount", "fraud_label", "fraud_flag", "risk_score", "risk_level",
        "rule_high_amount", "rule_velocity", "rule_midnight", "rule_duplicate", "rule_outlier",
        "velocity_tx_count", "outlier_score", "is_duplicate_suspect", "velocity_group_key",
        "triggered_rules_text", "explanation_summary",
    ]
    df[fact_cols].to_csv(out / "oracle_load_fact.csv", index=False)

    (df[["time_id", "tx_day", "tx_hour", "tx_minute", "time_bucket", "is_midnight",
         "is_midnight_boundary"]]
     .drop_duplicates("time_id").sort_values("time_id")
     .to_csv(out / "oracle_load_dim_time.csv", index=False))

    (out / "oracle_load_dim_risk_profile.csv").write_text(
        "risk_profile_id,risk_level,min_score,max_score,recommended_action\n"
        "1,Low,0,24.99,Auto-approve and log for baseline monitoring\n"
        "2,Medium,25,44.99,Passive step-up verification or batch review\n"
        "3,High,45,74.99,Trigger analyst queue alert and cardholder SMS check\n"
        "4,Critical,75,200,Immediate hold pending fraud operations verification\n",
        encoding="utf-8",
    )

    batch = [summary.batch_id, summary.dataset_name, quality.rows_before_cleaning,
             quality.rows_after_cleaning, quality.duplicate_rows, quality.missing_values,
             quality.invalid_amounts, quality.invalid_labels, quality.status]
    import csv
    with (out / "oracle_load_batch.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            "batch_id", "dataset_name", "total_raw_rows", "clean_rows", "duplicate_rows",
            "missing_values_count", "invalid_amounts_count", "invalid_labels_count", "quality_status",
        ])
        csv.writer(f).writerow(batch)

    print(f"Prepared {len(df):,} fact rows and {df.time_id.nunique():,} time rows.")
    print("Also prepared 4 risk profiles and 1 ingestion-batch row.")
    print("Files: data/processed/oracle_load_*.csv (Oracle itself was not run).")


if __name__ == "__main__":
    main()
