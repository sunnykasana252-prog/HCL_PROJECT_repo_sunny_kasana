# Business & Analytical Insights Summary

**Evaluated Dataset:** `creditcard_demo.csv` (`28,471` cleaned transactions over 48 hours)

---

## 1. Key Quantitative Findings

1. **Severe Class Imbalance & Lift:**
   - Only **49 of 28,471** cleaned transactions (`0.1721%`) are labelled fraud (`Class = 1`).
   - At a composite risk threshold of `40`, the 5-rule engine flagged **1,226** transactions (`4.31%`), capturing **31 True Positives** (`63.27%` Recall) with **1,195 False Positives** and **18 False Negatives** (`2.53%` Precision, `4.87%` F1-score, `95.80%` Specificity).
   - Although `2.53%` precision reflects high false-positive volume in heavily imbalanced rule-based screening, it represents a **14.7x precision lift** over the `0.1721%` base fraud rate.

2. **Individual Fraud Rule Effectiveness (`VW_RULE_PERFORMANCE`):**
   - **Statistical Outlier (Weight 40):** Triggered **623** times and captured **31 True Positives** (`4.98%` standalone precision)—the strongest individual fraud signal in the engine.
   - **Duplicate / Suspicious Near-Duplicate (Weight 20):** Triggered **782** times with **5 True Positives** (`0.64%` precision).
   - **Midnight / Unusual Time `00:00–05:59` (Weight 15):** Triggered **2,374** times with **12 True Positives** (`0.51%` precision).
   - **High Value Transaction (Weight 20):** Triggered **1,424** times with **3 True Positives** (`0.21%` precision).
   - **Velocity Anomaly (Weight 25):** Triggered **3,644** times with **2 True Positives** (`0.05%` precision), largely because derived PCA-quadrant cohorts group unrelated cardholders when real PANs are absent.

3. **Risk-Tier Stratification (`VW_RISK_DISTRIBUTION`):**
   - **Low (`0–24.99`):** `24,087` transactions | `17` frauds (`0.071%` fraud rate)
   - **Medium (`25–44.99`):** `3,677` transactions | `21` frauds (`0.571%` fraud rate)
   - **High (`45–74.99`):** `699` transactions | `10` frauds (`1.431%` fraud rate)
   - **Critical (`75+`):** `8` transactions | `1` fraud (`12.500%` fraud rate)
   - Fraud density rises monotonically from `0.071%` in Low risk to `12.500%` in Critical risk (~**176x** higher fraud concentration).

4. **Temporal & Monetary Patterns:**
   - Flagged alerts peaked at **00:00** (`118` alerts), whereas actual fraud rate peaked at **02:00** (`1.66%` hourly fraud rate), confirming elevated late-night risk.
   - Fraudulent transactions averaged **`$96.65`** (max `$426.40`) compared to **`$86.74`** for legitimate transactions—showing that many fraud cases use moderate amounts that evade naive high-value thresholds, making multivariate PCA outlier checks essential.

---

## 2. Actionable Recommendations for Fraud Operations

1. **Tiered Analyst Queueing:** Route `Critical` (`75+`) and `High` (`45–74.99`) alerts directly to real-time analyst queues or step-up OTP verification while logging `Medium` alerts for batch monitoring.
2. **Replace Proxy Velocity Key in Production:** Once real tokenized card PANs and merchant IDs are available in production banking streams, bind the 300-second SQL `COUNT OVER` velocity rule to `card_token` rather than `velocity_group_key` to sharply reduce velocity false positives.
3. **Combine Explainable Rules with Supervised Scoring:** Retain the 5 explainable rules as audit-friendly reason codes alongside a class-weighted supervised classifier to improve precision without losing recall.
