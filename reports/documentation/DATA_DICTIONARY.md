# Data Dictionary
| Column | Type | Description |
|---|---|---|
| Time | float | Seconds since the first transaction (original ULB field). |
| V1-V28 | float | PCA-anonymised features (original ULB). |
| Amount | float | Transaction amount (USD). |
| Class | int | 1 = labelled fraud, 0 = legitimate (ground truth). |
| transaction_id | int | Row identifier assigned during cleaning. |
| tx_time_seconds / tx_timestamp_iso | float / text | Offset and derived timestamp (reference start 2023-09-01 00:00:00, assumption). |
| tx_day, tx_hour, tx_minute | int | Integer-derived calendar parts. |
| time_bucket | text | Late Night / Morning / Afternoon / Evening. |
| is_midnight, is_midnight_boundary | 0/1 | Hours 00-05 flag; boundary near 23:59 to 00:00. |
| amount_tier | text | Micro, Small, Medium, Elevated, High. |
| velocity_group_key | text | Behavioural-cohort proxy for a card (no card ID in dataset). |
| rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier | 0/1 | Rule triggers. |
| velocity_tx_count, outlier_score | int / float | Rolling 300 s cohort count; robust PCA outlier score. |
| risk_score, risk_level, risk_profile_id | float / text / int | Weighted score and band. |
| fraud_flag, fraud_label | 0/1 | Predicted vs actual. |
| triggered_rules_text, explanation_summary | text | Human-readable explanation. |
| actual_status, predicted_status, confusion_outcome | text | Power BI helper columns (TP/FP/FN/TN). |
