"""Tests for data cleaning, schema validation, and data-quality reporting."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.config import load_dataset_config
from app.services.data_cleaning import DataValidationError, clean_and_validate_dataframe


def _make_base_df(n: int = 10) -> pd.DataFrame:
    data: dict[str, list[float] | np.ndarray] = {
        "Time": np.arange(0, n * 60, 60, dtype=float),
        "Amount": [10.0 + i * 5.0 for i in range(n)],
        "Class": [0] * (n - 1) + [1],
    }
    for i in range(1, 29):
        data[f"V{i}"] = np.zeros(n, dtype=float)
    return pd.DataFrame(data)


def test_handles_missing_values_and_invalid_numeric() -> None:
    cfg = load_dataset_config()
    df = _make_base_df(6)
    df.loc[1, "V1"] = np.nan
    df["V2"] = df["V2"].astype(object)
    df.loc[2, "V2"] = "invalid_str"

    out = clean_and_validate_dataframe(df, "missing_test.csv", cfg)
    assert out.quality_report.missing_values >= 1
    assert out.quality_report.invalid_numeric_values >= 1
    assert out.cleaned_df["V1"].isna().sum() == 0
    assert out.cleaned_df["V2"].isna().sum() == 0
    assert out.quality_report.status == "WARNING"


def test_drops_exact_duplicate_rows() -> None:
    cfg = load_dataset_config()
    df = _make_base_df(5)
    dup_df = pd.concat([df, df.iloc[[0, 1]]], ignore_index=True)

    out = clean_and_validate_dataframe(dup_df, "dup_test.csv", cfg)
    assert out.quality_report.rows_before_cleaning == 7
    assert out.quality_report.duplicate_rows == 2
    assert out.quality_report.rows_after_cleaning == 5


def test_removes_negative_amounts_and_retains_zero_amount() -> None:
    cfg = load_dataset_config()
    df = _make_base_df(6)
    df.loc[0, "Amount"] = -25.50
    df.loc[1, "Amount"] = 0.0

    out = clean_and_validate_dataframe(df, "amount_test.csv", cfg)
    assert out.quality_report.invalid_amounts == 1
    assert out.quality_report.zero_amount_rows == 1
    assert out.quality_report.rows_after_cleaning == 5
    assert (out.cleaned_df["Amount"] >= 0).all()


def test_removes_invalid_fraud_labels_and_invalid_timestamps() -> None:
    cfg = load_dataset_config()
    df = _make_base_df(6)
    df.loc[0, "Class"] = 2
    df.loc[1, "Time"] = -10.0

    out = clean_and_validate_dataframe(df, "labels_time_test.csv", cfg)
    assert out.quality_report.invalid_labels == 1
    assert out.quality_report.invalid_timestamps == 1
    assert out.quality_report.rows_after_cleaning == 4
    assert set(out.cleaned_df["Class"].unique()).issubset({0, 1})


def test_rejects_missing_required_columns() -> None:
    cfg = load_dataset_config()
    bad_df = pd.DataFrame({"foo": [1, 2], "bar": [3, 4]})
    with pytest.raises(DataValidationError):
        clean_and_validate_dataframe(bad_df, "bad_schema.csv", cfg)
