# Power BI Dashboard Build Specification

> **STATUS: THE .PBIX FILE HAS NOT BEEN CREATED.** Power BI Desktop (Windows GUI) was not available. This folder delivers the import dataset, DAX measures and page-by-page specification so the dashboard can be built and saved as `Credit_Card_Fraud_Dashboard.pbix` in about 30-45 minutes. A CSV is not a dashboard.

**Authoritative dataset:** `powerbi/powerbi_export.csv` (28,471 rows). The copy at `powerbi/datasets/powerbi_export.csv` is synchronized byte-for-byte by `python tools/generate_outputs.py`; import the root export as table `powerbi_export`. **Measures:** `powerbi/DAX_Measures.md`.
**Model:** single flat table (star-schema equivalent for Power BI); optional relationships to a Date/Hour table on `tx_hour`.
Set `tx_hour`, `tx_day` as whole numbers; `Amount` as decimal; `risk_level` sort order Low < Medium < High < Critical (create a sort column).

| Page | Visuals | Slicers | Drill-down |
|---|---|---|---|
| 1 Executive Overview | KPI cards (Total transactions, Labelled fraud, Flagged, Fraud rate, Precision, Recall); line chart fraud by tx_day/tx_hour; donut risk_level | risk_level, actual_status | tx_day -> tx_hour |
| 2 Fraud Analysis | Clustered bar Actual vs Flagged; confusion matrix (matrix visual: actual_status x predicted_status); flagged vs unflagged | confusion_outcome, time_bucket | matrix -> transaction table |
| 3 Risk Analysis | Column chart by risk_level; histogram of risk_score (bins of 10); top-N table by risk_score | risk_level, amount_tier | risk_level -> transaction |
| 4 Rule Performance | Table/bar: triggers, TP, FP, precision per rule (use unpivoted rule flags or measures) | confusion_outcome | rule -> transactions |
| 5 Time Analysis | Hourly fraud column + fraud-rate line; midnight vs other hours; boundary rows (is_midnight_boundary=1) | tx_hour range, is_midnight, tx_day | tx_day -> tx_hour -> tx_minute |
| 6 Transaction Details | Table: transaction_id, Amount, tx_timestamp_iso, actual_status, predicted_status, risk_score, triggered_rules_text | all slicers synced | drill-through from any page |

Expected values to verify after building (from the executed Python run): Total 28,471; Fraud 49; Flagged 1,226; TP 31; FP 1,195; FN 18; TN 27,227; Precision 2.53%; Recall 63.27%.
Add the caveat text on page 5: hours are relative to dataset start (assumed 00:00).

No Power BI screenshots are included because the editable PBIX has not yet been created or verified.
