# Data Quality Audit Report

**Source Dataset:** `data/raw/creditcard_demo.csv` (10% stratified sample of ULB Credit Card Fraud Detection dataset, `random_state=42`)
**Batch ID:** `batch-2fc1274d79`
**Audit Status:** `WARNING` (10 exact duplicate rows detected and removed during cleaning)
**Generated Artifacts:**
- `data/processed/cleaned_transactions.csv`
- `data/processed/data_quality_report.csv`
- `data/processed/data_quality_summary.json`

---

## 1. Validation & Cleaning Summary

| Check | Result | Detail |
| --- | ---: | --- |
| **Total Raw Rows** | 28,481 | Input CSV record count prior to cleaning |
| **Exact Duplicate Rows** | 10 | 100% identical rows removed during deduplication |
| **Missing Values** | 0 | Null/empty cells detected in raw input |
| **Invalid Numeric Values** | 0 | Non-numeric or `+/-Inf` values coerced |
| **Invalid Timestamps** | 0 | Missing or negative `Time` values removed |
| **Invalid Amounts** | 0 | Negative or non-numeric transaction amounts removed |
| **Invalid Labels** | 0 | Rows with `Class` outside `{0, 1}` removed |
| **Zero-Amount Rows ($0.00)** | 181 | Retained as valid card-verification events |
| **Amount IQR Outliers** | 3,260 | Audited tail anomalies (`Amount > $182.45`) retained for fraud scoring |
| **Clean Rows** | 28,471 | Validated rows passed to feature engineering |
| **Fraud Rows (Class = 1)** | 49 | `0.1721%` of cleaned dataset |
| **Legitimate Rows (Class = 0)** | 28,422 | `99.8279%` of cleaned dataset |

---

## 2. Dataset Characteristics After Cleaning

- **Column Count:** `31` raw columns (`Time`, `V1`–`V28` anonymised PCA components, `Amount`, `Class`)
- **Time Range:** `0.0s - 172,768.0s (48.0 hrs)`
- **Average Transaction Amount:** `$86.76`
- **Maximum Transaction Amount:** `$8,360.00`

---

## 3. Cleaning Operations Log

1. Validated schema presence and data types for `Time`, `Amount`, `Class`, and `V1`–`V28`.
2. Validated all fraud labels against allowed binary classes `{0, 1}` (`0` invalid).
3. Validated all transaction timestamps (`0` invalid).
4. Retained `181` zero-amount (`$0.00`) transactions as valid card-verification events.
5. Removed `10` exact duplicate rows while preserving near-duplicate sequences for Rule 4 detection.
6. Audited `3,260` Amount IQR outliers (`fence > $182.45`) and preserved them so extreme-value fraud signals are not lost before rule scoring.
7. Sorted records chronologically by `Time` and assigned sequential `transaction_id` (`1..28,471`).
