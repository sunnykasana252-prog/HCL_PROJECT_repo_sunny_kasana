# KPI Definitions — Credit Card Transaction & Fraud Pattern Analysis

All metrics below are computed dynamically from cleaned transaction records (`FACT_TRANSACTIONS` / `powerbi_export.csv`) without hardcoded constants.

---

## 1. Volume & Financial Exposure KPIs

| KPI Name | Formula / Definition | Business Interpretation |
| --- | --- | --- |
| **Total Transactions** | $\text{COUNT}(\text{transaction\_id})$ | Total validated transactions processed after deduplication and cleaning. |
| **Actual Fraud Transactions** | $\sum \mathbb{I}(\text{fraud\_label} = 1)$ | Confirmed fraudulent transactions in ground-truth labels. |
| **Legitimate Transactions** | $\sum \mathbb{I}(\text{fraud\_label} = 0)$ | Confirmed non-fraudulent transactions. |
| **Fraud Rate (%)** | $\frac{\text{Actual Fraud}}{\text{Total Transactions}} \times 100$ | Base prevalence of fraud (`0.1721%` on cleaned ULB demo dataset). |
| **Flagged Transactions** | $\sum \mathbb{I}(\text{fraud\_flag} = 1)$ | Transactions whose composite `risk_score >= flag_threshold_score` (`40`). |
| **Flagged Rate (%)** | $\frac{\text{Flagged Transactions}}{\text{Total Transactions}} \times 100$ | Percentage of transaction volume escalated to analyst review (`4.31%`). |
| **Total Transaction Amount** | $\sum \text{Amount}$ | Gross dollar volume across all cleaned transactions. |
| **Fraudulent Transaction Amount** | $\sum \text{Amount}_{\text{fraud\_label}=1}$ | Gross dollar exposure of confirmed fraud cases. |

---

## 2. Confusion Matrix & Imbalance-Aware Evaluation KPIs

| Metric | Formula | Observed (Demo) | Purpose |
| --- | --- | --- | --- |
| **True Positives (TP)** | $\sum \mathbb{I}(\hat{y}=1 \land y=1)$ | `31` | Actual fraud cases successfully flagged by the rule engine. |
| **False Positives (FP)** | $\sum \mathbb{I}(\hat{y}=1 \land y=0)$ | `1,195` | Legitimate transactions flagged for review (alert fatigue). |
| **False Negatives (FN)** | $\sum \mathbb{I}(\hat{y}=0 \land y=1)$ | `18` | Actual fraud cases missed by the rule threshold. |
| **True Negatives (TN)** | $\sum \mathbb{I}(\hat{y}=0 \land y=0)$ | `27,227` | Legitimate transactions correctly cleared. |
| **Precision (%)** | $\frac{\text{TP}}{\text{TP} + \text{FP}} \times 100$ | `2.53%` | Share of flagged alerts that are true fraud (~14.7x lift over `0.1721%` base rate). |
| **Recall / Fraud Detection Rate (%)** | $\frac{\text{TP}}{\text{TP} + \text{FN}} \times 100$ | `63.27%` | Share of all actual fraud successfully captured. |
| **F1-Score (%)** | $2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$ | `4.87%` | Harmonic balance between Precision and Recall. |
| **Specificity (%)** | $\frac{\text{TN}}{\text{TN} + \text{FP}} \times 100$ | `95.80%` | Share of legitimate transactions not falsely flagged. |
| **False Positive Rate (%)** | $\frac{\text{FP}}{\text{FP} + \text{TN}} \times 100$ | `4.2045%` | Rate of legitimate transactions generating alerts. |
| **Accuracy (%)** | $\frac{\text{TP} + \text{TN}}{\text{Total}} \times 100$ | `95.74%` | Overall classification correctness (secondary metric due to class imbalance). |

---

## 3. Risk Scoring & Per-Rule KPIs

| KPI / Field | Definition |
| --- | --- |
| **Composite Risk Score** | $20(\text{High Value}) + 25(\text{Velocity}) + 15(\text{Midnight}) + 20(\text{Duplicate}) + 40(\text{Outlier})$ |
| **Risk Level Bands** | `Low` (`0–24.99`), `Medium` (`25–44.99`), `High` (`45–74.99`), `Critical` (`75+`) |
| **Rule Trigger Count** | $\sum \mathbb{I}(\text{rule\_k} = 1)$ for each of the 5 fraud rules |
| **Rule True Positives** | $\sum \mathbb{I}(\text{rule\_k} = 1 \land \text{fraud\_label} = 1)$ |
| **Rule Precision (%)** | $\frac{\text{Rule True Positives}}{\text{Rule Trigger Count}} \times 100$ |
| **Midnight Fraud Rate (%)** | Fraud rate specifically during `00:00–05:59` (`is_midnight = 1`) |
