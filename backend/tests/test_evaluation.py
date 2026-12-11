"""Tests for confusion matrix evaluation, precision/recall/F1, and insights."""

from __future__ import annotations

import pandas as pd
import pytest

from app.schemas.fraud import DataQualityReport
from app.services.evaluation import evaluate_predictions, generate_insights_summary


def test_confusion_matrix_and_metrics_formulas() -> None:
    # TP=3, FP=2, FN=1, TN=4 -> total=10
    # Precision = 3/5 = 60.00%, Recall = 3/4 = 75.00%, F1 = 2*60*75/(60+75) = 66.67%
    df = pd.DataFrame(
        {
            "fraud_label": [1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
            "fraud_flag":  [1, 1, 1, 0, 1, 1, 0, 0, 0, 0],
        }
    )
    m = evaluate_predictions(df)
    assert m.true_positives == 3
    assert m.false_negatives == 1
    assert m.false_positives == 2
    assert m.true_negatives == 4
    assert m.precision == pytest.approx(60.0, abs=0.01)
    assert m.recall == pytest.approx(75.0, abs=0.01)
    assert m.f1_score == pytest.approx(66.67, abs=0.01)
    assert m.accuracy == pytest.approx(70.0, abs=0.01)
    assert m.specificity == pytest.approx(66.67, abs=0.01)
    assert m.has_fraud_labels is True


def test_handles_zero_fraud_dataset_gracefully() -> None:
    df = pd.DataFrame(
        {
            "transaction_id": [1, 2, 3, 4],
            "tx_hour": [10, 11, 12, 13],
            "Amount": [10.0, 20.0, 30.0, 40.0],
            "fraud_label": [0, 0, 0, 0],
            "fraud_flag": [0, 1, 0, 0],
            "rule_high_amount": [0, 1, 0, 0],
            "rule_velocity": [0, 0, 0, 0],
            "rule_midnight": [0, 0, 0, 0],
            "rule_duplicate": [0, 0, 0, 0],
            "rule_outlier": [0, 0, 0, 0],
        }
    )
    m = evaluate_predictions(df)
    assert m.has_fraud_labels is False
    assert m.precision == 0.0
    assert m.recall == 0.0
    assert m.f1_score == 0.0

    quality = DataQualityReport(
        batch_id="test-zero",
        dataset_name="zero.csv",
        status="WARNING",
        rows_before_cleaning=4,
        rows_after_cleaning=4,
        duplicate_rows=0,
        missing_values=0,
        invalid_numeric_values=0,
        invalid_timestamps=0,
        invalid_amounts=0,
        invalid_labels=0,
        zero_amount_rows=0,
        outlier_count=0,
        fraud_rows=0,
        legitimate_rows=4,
        fraud_percentage=0.0,
        column_count=4,
        time_range_seconds="0s - 180s",
        avg_amount=25.0,
        max_amount=40.0,
        checks=[],
        cleaning_operations=[],
        warnings=[],
    )
    insights = generate_insights_summary(df, m, quality)
    assert "0 actual fraud cases" in insights.transaction_volume_insight
