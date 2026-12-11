"""Tests for all 5 explainable fraud rules, boundary edge cases, and scoring."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.config import load_dataset_config
from app.services.data_cleaning import clean_and_validate_dataframe
from app.services.feature_engineering import engineer_features
from app.services.fraud_rules import apply_fraud_rules


def _build_df(rows: list[dict]) -> pd.DataFrame:
    base_rows = []
    for r in rows:
        item = {"Time": 43200.0, "Amount": 25.0, "Class": 0}
        for i in range(1, 29):
            item[f"V{i}"] = 0.1
        item.update(r)
        base_rows.append(item)
    return pd.DataFrame(base_rows)


def _run_rules(df: pd.DataFrame, **kwargs):
    cfg = load_dataset_config()
    cleaned = clean_and_validate_dataframe(df, "unit_test.csv", cfg).cleaned_df
    feat = engineer_features(cleaned, cfg)
    return apply_fraud_rules(feat, cfg, **kwargs)


def test_midnight_boundary_edge_cases() -> None:
    # 86340 = 23:59:00 (Day 0), 86400 = 00:00:00 (Day 1), 86460 = 00:01:00 (Day 1), 21600 = 06:00:00 (Day 0)
    df = _build_df([
        {"Time": 21600.0, "Amount": 20.0},
        {"Time": 86340.0, "Amount": 21.0},
        {"Time": 86400.0, "Amount": 22.0},
        {"Time": 86460.0, "Amount": 23.0},
    ])
    scored, _ = _run_rules(df)
    by_time = scored.set_index("tx_time_seconds")

    assert by_time.loc[21600.0, "tx_hour"] == 6
    assert by_time.loc[21600.0, "rule_midnight"] == 0

    assert by_time.loc[86340.0, "tx_hour"] == 23
    assert by_time.loc[86340.0, "tx_minute"] == 59
    assert by_time.loc[86340.0, "is_midnight_boundary"] == 1
    assert by_time.loc[86340.0, "rule_midnight"] == 0

    assert by_time.loc[86400.0, "tx_hour"] == 0
    assert by_time.loc[86400.0, "is_midnight_boundary"] == 1
    assert by_time.loc[86400.0, "rule_midnight"] == 1

    assert by_time.loc[86460.0, "tx_hour"] == 0
    assert by_time.loc[86460.0, "tx_minute"] == 1
    assert by_time.loc[86460.0, "rule_midnight"] == 1


def test_near_duplicate_detection_distinguished_from_exact_duplicates() -> None:
    # Same amount & cohort within 60 seconds, distinct timestamps -> retained by cleaning, flagged by Rule 4
    df = _build_df([
        {"Time": 50000.0, "Amount": 79.99},
        {"Time": 50045.0, "Amount": 79.99},
        {"Time": 50500.0, "Amount": 79.99},
    ])
    scored, _ = _run_rules(df)
    assert len(scored) == 3
    assert list(scored["rule_duplicate"]) == [0, 1, 0]


def test_high_value_transaction_rule() -> None:
    rows = [{"Time": 40000.0 + i * 100, "Amount": 15.0 + i} for i in range(25)]
    rows.append({"Time": 43000.0, "Amount": 4500.0})
    df = _build_df(rows)
    scored, meta = _run_rules(df)

    assert meta["high_amount_threshold"] < 4500.0
    assert int(scored.iloc[-1]["rule_high_amount"]) == 1
    assert int(scored.iloc[0]["rule_high_amount"]) == 0


def test_velocity_anomaly_rolling_window() -> None:
    # 5 transactions in the same cohort within 200 seconds (<300s window)
    rows = [{"Time": 43200.0 + i * 40, "Amount": 30.0 + i} for i in range(5)]
    df = _build_df(rows)
    scored, _ = _run_rules(df)

    assert list(scored["velocity_tx_count"]) == [1, 2, 3, 4, 5]
    assert list(scored["rule_velocity"]) == [0, 0, 0, 1, 1]


def test_statistical_outlier_rule_on_pca_features() -> None:
    rows = []
    rng = np.random.default_rng(42)
    for i in range(30):
        row = {"Time": 40000.0 + i * 60, "Amount": 25.0}
        for c in range(1, 29):
            row[f"V{c}"] = float(rng.normal(0.0, 0.3))
        rows.append(row)

    extreme = {"Time": 45000.0, "Amount": 25.0, "Class": 1}
    for c in range(1, 29):
        extreme[f"V{c}"] = 12.0 if c <= 8 else 0.1
    rows.append(extreme)

    df = _build_df(rows)
    scored, _ = _run_rules(df)
    last = scored.iloc[-1]
    assert int(last["rule_outlier"]) == 1
    assert int(last["fraud_flag"]) == 1
    assert float(last["risk_score"]) >= 40.0
