"""Data ingestion, schema validation, cleaning, and data-quality reporting."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from app.schemas.fraud import DataQualityCheckItem, DataQualityReport


class DataValidationError(ValueError):
    """Raised when an uploaded CSV fails structural or safety validation."""


@dataclass
class CleaningOutput:
    cleaned_df: pd.DataFrame
    quality_report: DataQualityReport
    column_mapping: dict[str, str]


def _resolve_column(df: pd.DataFrame, configured_name: str, fallbacks: list[str]) -> str | None:
    lower_map = {col.strip().lower(): col for col in df.columns}
    for cand in [configured_name] + fallbacks:
        if cand in df.columns:
            return cand
        key = cand.strip().lower()
        if key in lower_map:
            return lower_map[key]
    return None


def clean_and_validate_dataframe(
    raw_df: pd.DataFrame,
    dataset_name: str,
    config: dict[str, Any],
    batch_id: str | None = None,
) -> CleaningOutput:
    """Validate schema, clean anomalies, preserve outliers, and emit audit report.

    Handles:
    1. Missing values (dropped on core fields, median-imputed on PCA features)
    2. Exact duplicate rows (dropped and audited; near-duplicates retained for Rule 4)
    3. Invalid numeric values (non-numeric strings and +/-Inf coerced)
    4. Negative transaction amounts (dropped and audited)
    5. Invalid timestamps (NaN or negative Time dropped and audited)
    6. Invalid fraud labels (Class outside allowed {0, 1} dropped and audited)
    7. Zero-value transactions (retained as card-verification events when configured)
    8. Amount IQR outliers (detected and audited without dropping real fraud signals)
    """
    if raw_df is None or raw_df.empty:
        raise DataValidationError(
            "The uploaded CSV is empty (0 rows). Please provide transaction records."
        )

    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    rows_before = int(len(df))
    col_count = int(len(df.columns))

    time_col = _resolve_column(
        df, config.get("time_column", "Time"), ["time", "tx_time", "timestamp", "seconds"]
    )
    amount_col = _resolve_column(
        df, config.get("amount_column", "Amount"), ["amount", "tx_amount", "transaction_amount"]
    )
    label_col = _resolve_column(
        df, config.get("label_column", "Class"), ["class", "is_fraud", "fraud", "label"]
    )

    missing_required = [
        name
        for name, resolved in [
            (config.get("time_column", "Time"), time_col),
            (config.get("amount_column", "Amount"), amount_col),
            (config.get("label_column", "Class"), label_col),
        ]
        if not resolved
    ]
    if missing_required:
        raise DataValidationError(
            f"Schema mismatch: missing required column(s) {missing_required}. "
            f"Found columns: {list(df.columns)[:12]}"
        )

    assert time_col and amount_col and label_col
    column_mapping = {"time": time_col, "amount": amount_col, "label": label_col}

    rename_map = {
        src: dst
        for src, dst in [(time_col, "Time"), (amount_col, "Amount"), (label_col, "Class")]
        if src != dst
    }
    if rename_map:
        df = df.rename(columns=rename_map)

    pca_prefix = config.get("pca_feature_prefix", "V")
    pca_cols = [c for c in df.columns if c.startswith(pca_prefix) and c[len(pca_prefix):].isdigit()]
    numeric_cols = ["Time", "Amount"] + pca_cols
    cleaning_cfg = config.get("cleaning", {})

    cleaning_ops: list[str] = []
    warnings: list[str] = []

    # 1. Detect initial missing values before coercion
    initial_missing = int(df.isna().sum().sum())

    # 2. Coerce numeric columns and count invalid non-numeric or infinite values
    invalid_numeric_count = 0
    for col in numeric_cols:
        before_na = int(df[col].isna().sum())
        coerced = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        after_na = int(coerced.isna().sum())
        invalid_numeric_count += max(0, after_na - before_na)
        df[col] = coerced

    if invalid_numeric_count > 0:
        cleaning_ops.append(
            f"Detected and coerced {invalid_numeric_count} non-numeric or infinite value(s) to NaN."
        )

    # 3. Validate fraud labels
    label_numeric = pd.to_numeric(df["Class"], errors="coerce")
    valid_labels = set(cleaning_cfg.get("valid_labels", [0, 1]))
    valid_label_mask = (
        label_numeric.notna()
        & label_numeric.isin(valid_labels)
        & (label_numeric == label_numeric.round())
    )
    invalid_labels_count = int((~valid_label_mask).sum())
    if invalid_labels_count > 0:
        df = df.loc[valid_label_mask].copy()
        cleaning_ops.append(
            f"Removed {invalid_labels_count} row(s) with missing or invalid fraud labels "
            f"(valid values: {sorted(valid_labels)})."
        )
    else:
        cleaning_ops.append("Validated all fraud labels against allowed binary classes {0, 1} (0 invalid).")
    df["Class"] = label_numeric.loc[df.index].astype(int)

    # 4. Validate timestamps
    invalid_time_mask = df["Time"].isna() | (df["Time"] < 0)
    invalid_timestamps_count = int(invalid_time_mask.sum())
    if invalid_timestamps_count > 0:
        df = df.loc[~invalid_time_mask].copy()
        cleaning_ops.append(
            f"Removed {invalid_timestamps_count} row(s) with missing or negative timestamps."
        )
    else:
        cleaning_ops.append("Validated all transaction timestamps (0 invalid).")

    # 5. Validate transaction amounts & handle zero-value transactions
    invalid_amount_mask = df["Amount"].isna() | (df["Amount"] < 0)
    invalid_amounts_count = int(invalid_amount_mask.sum())
    if invalid_amounts_count > 0:
        df = df.loc[~invalid_amount_mask].copy()
        cleaning_ops.append(
            f"Removed {invalid_amounts_count} row(s) with missing or negative transaction amounts."
        )

    zero_amount_rows = int((df["Amount"] == 0).sum())
    allow_zero = bool(cleaning_cfg.get("allow_zero_amount", True))
    if zero_amount_rows > 0:
        if allow_zero:
            cleaning_ops.append(
                f"Retained {zero_amount_rows} zero-amount ($0.00) transaction(s) as valid card-verification events."
            )
        else:
            df = df.loc[df["Amount"] > 0].copy()
            cleaning_ops.append(f"Removed {zero_amount_rows} zero-amount ($0.00) transaction(s) per config.")

    # 6. Impute missing PCA feature values with column median
    pca_missing_imputed = 0
    for col in pca_cols:
        col_na = int(df[col].isna().sum())
        if col_na > 0:
            median_val = float(df[col].median()) if df[col].notna().any() else 0.0
            df[col] = df[col].fillna(median_val)
            pca_missing_imputed += col_na
    if pca_missing_imputed > 0:
        cleaning_ops.append(
            f"Imputed {pca_missing_imputed} missing PCA feature value(s) using column medians."
        )

    if df.empty:
        raise DataValidationError(
            "No valid rows remained after data validation and cleaning. Check numeric columns and fraud labels."
        )

    # 7. Detect and remove exact duplicate rows (preserving near-duplicates for Rule 4)
    exact_dup_mask = df.duplicated(keep="first")
    duplicate_rows_count = int(exact_dup_mask.sum())
    if duplicate_rows_count > 0 and cleaning_cfg.get("drop_exact_duplicates", True):
        df = df.loc[~exact_dup_mask].copy()
        cleaning_ops.append(
            f"Removed {duplicate_rows_count} exact duplicate row(s) while preserving near-duplicate sequences for Rule 4."
        )
    else:
        cleaning_ops.append("Checked exact row duplicates (0 exact duplicate rows dropped).")

    # 8. Audit univariate Amount outliers using IQR (retained because fraud cases often sit in the tail)
    q1_amt = float(df["Amount"].quantile(0.25))
    q3_amt = float(df["Amount"].quantile(0.75))
    iqr_amt = q3_amt - q1_amt
    upper_amt_fence = q3_amt + 1.5 * iqr_amt
    lower_amt_fence = q1_amt - 1.5 * iqr_amt
    amount_outlier_count = int(((df["Amount"] > upper_amt_fence) | (df["Amount"] < lower_amt_fence)).sum())
    cleaning_ops.append(
        f"Audited {amount_outlier_count:,} Amount IQR outlier(s) (fence > ${upper_amt_fence:,.2f}); "
        "retained in cleaned data for fraud-rule scoring."
    )

    # Sort chronologically for deterministic SQL window & velocity calculation
    df = df.sort_values("Time", kind="mergesort").reset_index(drop=True)
    df.insert(0, "transaction_id", np.arange(1, len(df) + 1, dtype=np.int64))

    rows_after = int(len(df))
    fraud_rows = int((df["Class"] == 1).sum())
    legit_rows = int((df["Class"] == 0).sum())
    fraud_pct = round((fraud_rows / rows_after) * 100.0, 4) if rows_after else 0.0

    if fraud_rows == 0:
        warnings.append(
            "Dataset contains 0 labelled fraud transactions (Class=1). Precision/Recall cannot identify true positives."
        )
    if (
        duplicate_rows_count > 0
        or initial_missing > 0
        or invalid_amounts_count > 0
        or invalid_timestamps_count > 0
        or invalid_labels_count > 0
    ):
        warnings.append(
            "Anomalies were detected and cleaned during ingestion; review the cleaning audit log."
        )

    if rows_after == 0:
        status = "FAIL"
    elif warnings:
        status = "WARNING"
    else:
        status = "PASS"

    min_t = float(df["Time"].min())
    max_t = float(df["Time"].max())
    time_range_str = f"{min_t:,.1f}s - {max_t:,.1f}s ({(max_t - min_t) / 3600.0:.1f} hrs)"
    avg_amt = round(float(df["Amount"].mean()), 2)
    max_amt = round(float(df["Amount"].max()), 2)

    checks = [
        DataQualityCheckItem(check="Total Raw Rows", result=rows_before, detail="Input CSV record count prior to cleaning"),
        DataQualityCheckItem(check="Exact Duplicate Rows", result=duplicate_rows_count, detail="100% identical rows removed during deduplication"),
        DataQualityCheckItem(check="Missing Values", result=initial_missing, detail="Null/empty cells detected in raw input"),
        DataQualityCheckItem(check="Invalid Numeric Values", result=invalid_numeric_count, detail="Non-numeric or +/-Inf values coerced"),
        DataQualityCheckItem(check="Invalid Timestamps", result=invalid_timestamps_count, detail="Missing or negative Time values removed"),
        DataQualityCheckItem(check="Invalid Amounts", result=invalid_amounts_count, detail="Negative or non-numeric transaction amounts removed"),
        DataQualityCheckItem(check="Invalid Labels", result=invalid_labels_count, detail="Rows with Class outside {0, 1} removed"),
        DataQualityCheckItem(check="Zero-Amount Rows ($0.00)", result=zero_amount_rows, detail="Card verification events retained" if allow_zero else "Removed per configuration"),
        DataQualityCheckItem(check="Amount IQR Outliers", result=amount_outlier_count, detail="Retained tail anomalies flagged during audit"),
        DataQualityCheckItem(check="Clean Rows", result=rows_after, detail="Validated rows passed to feature engineering"),
        DataQualityCheckItem(check="Fraud Rows (Class = 1)", result=fraud_rows, detail=f"{fraud_pct:.4f}% of cleaned dataset"),
        DataQualityCheckItem(check="Legitimate Rows (Class = 0)", result=legit_rows, detail=f"{100.0 - fraud_pct:.4f}% of cleaned dataset"),
    ]

    resolved_batch_id = batch_id or f"batch-{uuid.uuid4().hex[:10]}"

    report = DataQualityReport(
        batch_id=resolved_batch_id,
        dataset_name=dataset_name,
        status=status,
        rows_before_cleaning=rows_before,
        rows_after_cleaning=rows_after,
        duplicate_rows=duplicate_rows_count,
        missing_values=initial_missing,
        invalid_numeric_values=invalid_numeric_count,
        invalid_timestamps=invalid_timestamps_count,
        invalid_amounts=invalid_amounts_count,
        invalid_labels=invalid_labels_count,
        zero_amount_rows=zero_amount_rows,
        outlier_count=amount_outlier_count,
        fraud_rows=fraud_rows,
        legitimate_rows=legit_rows,
        fraud_percentage=fraud_pct,
        column_count=col_count,
        time_range_seconds=time_range_str,
        avg_amount=avg_amt,
        max_amount=max_amt,
        checks=checks,
        cleaning_operations=cleaning_ops,
        warnings=warnings,
    )

    return CleaningOutput(cleaned_df=df, quality_report=report, column_mapping=column_mapping)
