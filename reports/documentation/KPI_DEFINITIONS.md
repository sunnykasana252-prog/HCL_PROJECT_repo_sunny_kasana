# KPI Definitions
All values below are the actual outputs of `python tools/generate_outputs.py` (file `reports/outputs/kpi_summary.json`).

| KPI | Formula | Actual value | Interpretation / business relevance |
|---|---|---|---|
| Total transactions | COUNT(transaction_id) | 28,471 | Volume after cleaning (28,481 raw minus 10 exact duplicates). |
| Labelled fraud | SUM(fraud_label=1) | 49 | Ground truth from the `Class` column. |
| Fraud rate | fraud / total x 100 | 0.1721% | Extreme class imbalance. |
| Flagged transactions | SUM(risk_score >= 40) | 1,226 (4.31%) | Alerts an analyst team must review. |
| True positives | flagged AND fraud | 31 | Fraud caught. |
| False positives | flagged AND legitimate | 1,195 | Alert fatigue / customer friction. |
| False negatives | not flagged AND fraud | 18 | Missed fraud. |
| True negatives | not flagged AND legitimate | 27,227 | Correctly cleared. |
| Precision | TP/(TP+FP) | 2.53% | Share of alerts that are real fraud (14.7x lift over base rate). |
| Recall | TP/(TP+FN) | 63.27% | Share of fraud caught. |
| F1-score | 2TP/(2TP+FP+FN) | 4.86% | Harmonic mean (computed from raw counts, not rounded P/R). |
| Specificity | TN/(TN+FP) | 95.8% | Legitimate transactions left alone. |
| False-positive rate | FP/(FP+TN) | 4.2045% | Legitimate transactions wrongly flagged. |
| Accuracy | (TP+TN)/Total | 95.74% | Misleading here: an all-legitimate model scores 99.83%. |
| Fraud value caught | SUM(Amount | TP) | $3,266.56 of $4,735.76 | Monetary exposure covered. |

## Risk score and categories
Risk score = 20 x HighValue + 25 x Velocity + 15 x Midnight + 20 x Duplicate + 40 x Outlier (weights from `config/dataset_config.json`).
Low < 25, Medium 25-44.99, High 45-74.99, Critical >= 75. Flag when score >= 40.
