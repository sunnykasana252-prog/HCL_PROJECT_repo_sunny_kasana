# Power BI DAX Measures — Credit Card Transaction & Fraud Pattern Analysis

All measures below target the imported table `powerbi_export` (from `powerbi/powerbi_export.csv`).

---

## 1. Core Transaction & Fraud KPIs

```dax
Total Transactions = COUNTROWS(powerbi_export)

Total Transaction Amount = SUM(powerbi_export[Amount])

Average Transaction Amount = AVERAGE(powerbi_export[Amount])

Total Fraud Transactions =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_label] = 1
)

Total Legitimate Transactions =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_label] = 0
)

Fraud Rate (%) =
DIVIDE([Total Fraud Transactions], [Total Transactions], 0)

Flagged Transactions =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_flag] = 1
)

Flagged Rate (%) =
DIVIDE([Flagged Transactions], [Total Transactions], 0)

Fraudulent Transaction Amount =
CALCULATE(
    SUM(powerbi_export[Amount]),
    powerbi_export[fraud_label] = 1
)

Flagged Transaction Amount =
CALCULATE(
    SUM(powerbi_export[Amount]),
    powerbi_export[fraud_flag] = 1
)
```

---

## 2. Confusion Matrix & Detection Evaluation Measures

```dax
True Positives (TP) =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_flag] = 1,
    powerbi_export[fraud_label] = 1
)

False Positives (FP) =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_flag] = 1,
    powerbi_export[fraud_label] = 0
)

False Negatives (FN) =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_flag] = 0,
    powerbi_export[fraud_label] = 1
)

True Negatives (TN) =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[fraud_flag] = 0,
    powerbi_export[fraud_label] = 0
)

Precision (%) =
DIVIDE([True Positives (TP)], [True Positives (TP)] + [False Positives (FP)], 0)

Recall / Detection Rate (%) =
DIVIDE([True Positives (TP)], [True Positives (TP)] + [False Negatives (FN)], 0)

F1 Score (%) =
VAR P = [Precision (%)]
VAR R = [Recall / Detection Rate (%)]
RETURN
IF(P + R > 0, DIVIDE(2 * P * R, P + R), 0)

Specificity (%) =
DIVIDE([True Negatives (TN)], [True Negatives (TN)] + [False Positives (FP)], 0)

False Positive Rate (%) =
DIVIDE([False Positives (FP)], [False Positives (FP)] + [True Negatives (TN)], 0)
```

---

## 3. Risk Scoring & Tier Measures

```dax
Average Risk Score = AVERAGE(powerbi_export[risk_score])

Low Risk Count =
CALCULATE(COUNTROWS(powerbi_export), powerbi_export[risk_level] = "Low")

Medium Risk Count =
CALCULATE(COUNTROWS(powerbi_export), powerbi_export[risk_level] = "Medium")

High Risk Count =
CALCULATE(COUNTROWS(powerbi_export), powerbi_export[risk_level] = "High")

Critical Risk Count =
CALCULATE(COUNTROWS(powerbi_export), powerbi_export[risk_level] = "Critical")

High & Critical Risk Count =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[risk_level] IN {"High", "Critical"}
)
```

---

## 4. Per-Rule Performance Measures

```dax
High Value Triggers = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_high_amount] = 1)
High Value TP = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_high_amount] = 1, powerbi_export[fraud_label] = 1)
High Value Precision = DIVIDE([High Value TP], [High Value Triggers], 0)

Velocity Triggers = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_velocity] = 1)
Velocity TP = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_velocity] = 1, powerbi_export[fraud_label] = 1)
Velocity Precision = DIVIDE([Velocity TP], [Velocity Triggers], 0)

Midnight Triggers = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_midnight] = 1)
Midnight TP = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_midnight] = 1, powerbi_export[fraud_label] = 1)
Midnight Precision = DIVIDE([Midnight TP], [Midnight Triggers], 0)

Duplicate Triggers = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_duplicate] = 1)
Duplicate TP = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_duplicate] = 1, powerbi_export[fraud_label] = 1)
Duplicate Precision = DIVIDE([Duplicate TP], [Duplicate Triggers], 0)

Outlier Triggers = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_outlier] = 1)
Outlier TP = CALCULATE(COUNTROWS(powerbi_export), powerbi_export[rule_outlier] = 1, powerbi_export[fraud_label] = 1)
Outlier Precision = DIVIDE([Outlier TP], [Outlier Triggers], 0)
```

---

## 5. Time & Midnight Analysis Measures

```dax
Midnight Transactions =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[is_midnight] = 1
)

Midnight Fraud Count =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[is_midnight] = 1,
    powerbi_export[fraud_label] = 1
)

Midnight Fraud Rate (%) =
DIVIDE([Midnight Fraud Count], [Midnight Transactions], 0)

Midnight Boundary Transactions =
CALCULATE(
    COUNTROWS(powerbi_export),
    powerbi_export[is_midnight_boundary] = 1
)
```

---

## 6. Calculated Table for Rule Comparison Visuals (Page 4)

Create a new calculated table in Power BI (`Modeling -> New Table`) so Page 4 can plot all five rules side by side cleanly:

```dax
Rule_Performance_Summary =
UNION(
    ROW("Rule Name", "High Value Transaction", "Triggers", [High Value Triggers], "True Positives", [High Value TP], "Precision", [High Value Precision]),
    ROW("Rule Name", "Velocity Anomaly", "Triggers", [Velocity Triggers], "True Positives", [Velocity TP], "Precision", [Velocity Precision]),
    ROW("Rule Name", "Midnight / Unusual Time", "Triggers", [Midnight Triggers], "True Positives", [Midnight TP], "Precision", [Midnight Precision]),
    ROW("Rule Name", "Duplicate / Suspicious", "Triggers", [Duplicate Triggers], "True Positives", [Duplicate TP], "Precision", [Duplicate Precision]),
    ROW("Rule Name", "Statistical Outlier", "Triggers", [Outlier Triggers], "True Positives", [Outlier TP], "Precision", [Outlier Precision])
)
```
