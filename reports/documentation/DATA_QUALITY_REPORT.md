# Data-Quality Report
Source: `data/raw/creditcard_demo.csv` (10% stratified chronological sample of the ULB Credit Card Fraud dataset). Status: **WARNING**.

| Check | Actual result | Interpretation |
|---|---|---|
| Total Raw Rows | 28481 | Input CSV record count prior to cleaning |
| Exact Duplicate Rows | 10 | 100% identical rows removed during deduplication |
| Missing Values | 0 | Null/empty cells detected in raw input |
| Invalid Numeric Values | 0 | Non-numeric or +/-Inf values coerced |
| Invalid Timestamps | 0 | Missing or negative Time values removed |
| Invalid Amounts | 0 | Negative or non-numeric transaction amounts removed |
| Invalid Labels | 0 | Rows with Class outside {0, 1} removed |
| Zero-Amount Rows ($0.00) | 181 | Card verification events retained |
| Amount IQR Outliers | 3260 | Retained tail anomalies flagged during audit |
| Clean Rows | 28471 | Validated rows passed to feature engineering |
| Fraud Rows (Class = 1) | 49 | 0.1721% of cleaned dataset |
| Legitimate Rows (Class = 0) | 28422 | 99.8279% of cleaned dataset |

## Interpretation
- 10 exact duplicate rows were removed (28,481 to 28,471). Status WARNING reflects this removal, not data corruption.
- No missing values, invalid amounts, timestamps or labels were found.
- 181 zero-amount rows are kept as card-verification events.
- 3,260 amount outliers (IQR) are retained: legitimate high spend is not an error, and excluding them would remove fraud signal.
- Imbalance: 49 fraud vs 28,422 legitimate (0.1721%). Handled by evaluating precision/recall/F1 rather than accuracy.
- Time range: 0.0s - 172,768.0s (48.0 hrs).

> **Time-axis caveat:** the ULB dataset only provides `Time` = seconds since the first transaction. The project assumes the first transaction occurred at 00:00 on a reference date (2023-09-01), so 'midnight' means 'hours 00-05 of the dataset clock', not verified real-world local time.
