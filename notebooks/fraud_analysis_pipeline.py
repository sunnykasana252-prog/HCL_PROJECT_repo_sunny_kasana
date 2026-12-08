"""Standalone Reproducible Fraud Analytics Pipeline Script.

Run from project root:
    python notebooks/fraud_analysis_pipeline.py
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.analytics import get_sql_analytics_bundle  # noqa: E402
from app.services.pipeline import pipeline_state  # noqa: E402


def main() -> None:
    print("=" * 72)
    print("CREDIT CARD TRANSACTION & FRAUD PATTERN ANALYSIS PIPELINE")
    print("=" * 72)

    summary, quality = pipeline_state.load_demo_dataset()
    sql_bundle = get_sql_analytics_bundle()

    print(f"\n[1] DATASET OVERVIEW: {summary.dataset_name}")
    print(f"    Raw Rows          : {quality.rows_before_cleaning:,}")
    print(f"    Clean Rows        : {quality.rows_after_cleaning:,}")
    print(f"    Quality Status    : {quality.status}")
    print(f"    Fraud Cases (1)   : {summary.fraud_transactions:,} ({summary.fraud_rate_pct:.4f}%)")
    print(f"    Flagged Alerts    : {summary.flagged_transactions:,} ({summary.flagged_rate_pct:.2f}%)")
    print(f"    Avg / Max Amount  : ${summary.avg_amount:,.2f} / ${summary.max_amount:,.2f}")

    m = summary.metrics
    print("\n[2] CONFUSION MATRIX & RULE EVALUATION")
    print(
        f"    TP = {m.true_positives:,} | FP = {m.false_positives:,} "
        f"| FN = {m.false_negatives:,} | TN = {m.true_negatives:,}"
    )
    print(f"    Precision         : {m.precision:.2f}%")
    print(f"    Recall            : {m.recall:.2f}%")
    print(f"    F1-Score          : {m.f1_score:.2f}%")
    print(f"    Specificity       : {m.specificity:.2f}%")
    print(f"    Accuracy          : {m.accuracy:.2f}%")
    print(f"    False Positive Rt : {m.false_positive_rate:.4f}%")

    print("\n[3] INDIVIDUAL RULE TRIGGERS (SQL VW_RULE_PERFORMANCE)")
    for row in sql_bundle["rule_trigger_counts"]:
        print(
            f"    - {row['rule_name']:<26} | Triggers: {row['total_triggers']:>6,} "
            f"| TP: {row['true_positives']:>4,} | FP: {row['false_positives']:>5,} "
            f"| Precision: {row['precision_pct']:.2f}%"
        )

    print("\n[4] RISK LEVEL DISTRIBUTION (SQL VW_RISK_DISTRIBUTION)")
    for row in sql_bundle["risk_distribution_view"]:
        print(
            f"    - {row['risk_level']:<10} | Total: {row['total_transactions']:>6,} "
            f"| Fraud: {row['actual_fraud_count']:>3,} | Flagged: {row['flagged_count']:>5,} "
            f"| Fraud Rate: {row['fraud_rate_pct']:.3f}%"
        )

    print("\n[5] AUTOMATED INSIGHTS SUMMARY")
    for field, val in summary.insights.model_dump().items():
        print(f"    * {field}: {val}")

    print("\n[6] EXPORTS GENERATED")
    print("    - data/processed/cleaned_transactions.csv")
    print("    - data/processed/data_quality_report.csv")
    print("    - data/processed/data_quality_summary.json")
    print("    - data/processed/fraud_analytics.db")
    print("    - powerbi/powerbi_export.csv")


if __name__ == "__main__":
    main()
