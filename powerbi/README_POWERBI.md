# Power BI Desktop Dashboard Guide

> **Note on `.pbix` Creation:** Power BI Desktop is a Windows GUI application whose binary `.pbix` format cannot be reliably authored headlessly without Power BI Desktop itself. Rather than shipping an empty or fake `.pbix` file, this directory provides the complete, ready-to-load `powerbi_export.csv` dataset, every DAX measure in [DAX_Measures.md](DAX_Measures.md), and exact step-by-step instructions to build and save the 6-page `.pbix` dashboard in Power BI Desktop.

For the current delivery status, data model, refresh steps, and remaining acceptance work, see [POWER_BI_DOCUMENTATION.md](POWER_BI_DOCUMENTATION.md). The authoritative dataset is `powerbi_export.csv` in this directory; `datasets/powerbi_export.csv` is a generated copy synchronized by `python tools/generate_outputs.py`.

---

## 1. Data Source & Export Columns

Run `python notebooks/fraud_analysis_pipeline.py` (or start the FastAPI server) to generate `powerbi/powerbi_export.csv`.

Key columns included in `powerbi_export.csv`:
- **Identifiers & Time:** `transaction_id`, `tx_time_seconds`, `tx_timestamp_iso`, `tx_day`, `tx_hour`, `tx_minute`, `time_bucket`, `is_midnight`, `is_midnight_boundary`
- **Amount & Tiers:** `Amount`, `amount_tier`
- **Labels & Flags:** `fraud_label` (0/1), `fraud_flag` (0/1), `actual_status` (`Legitimate`/`Fraud`), `predicted_status` (`Not Flagged`/`Flagged`), `confusion_outcome` (`True Positive`, `False Positive`, `False Negative`, `True Negative`)
- **Risk Scoring:** `risk_score`, `risk_level` (`Low`, `Medium`, `High`, `Critical`)
- **Rule Indicators:** `rule_high_amount`, `rule_velocity`, `rule_midnight`, `rule_duplicate`, `rule_outlier`, `velocity_tx_count`, `outlier_score`, `is_duplicate_suspect`, `velocity_group_key`, `triggered_rules_text`, `explanation_summary`

---

## 2. Visual Theme & Banking Typography

- **Color Palette (Banking & Risk Analytics):**
  - Primary Navy: `#0F172A` / `#1E3A5F` (headers, primary bars)
  - Fraud / Critical Red: `#DC2626`
  - High Risk Orange: `#EA580C`
  - Medium / Warning Amber: `#D97706`
  - Legitimate / Safe Emerald: `#059669`
  - Neutral Slate Background: `#F8FAFC`, Card White `#FFFFFF`
- **Typography:** `Segoe UI` (KPI Values: 24–28pt Bold; Card Titles: 11pt SemiBold uppercase; Axis Labels: 10pt).
- **Formatting:** Format `Precision (%)`, `Recall / Detection Rate (%)`, `F1 Score (%)`, and `Fraud Rate (%)` as Percentage (`0.00%`); format `Total Transaction Amount`, `Fraudulent Transaction Amount`, and `Amount` as Currency (`$#,##0.00`).

---

## 3. Step-by-Step Setup in Power BI Desktop

1. Open **Power BI Desktop** (`Get Data -> Text/CSV`).
2. Select `powerbi/powerbi_export.csv` and click **Transform Data** (Power Query Editor):
   - Change `tx_timestamp_iso` data type to **Date/Time**.
   - Confirm `Amount`, `risk_score`, `outlier_score` are **Decimal Number**.
   - Confirm `transaction_id`, `tx_day`, `tx_hour`, `tx_minute`, `fraud_label`, `fraud_flag`, and `rule_*` columns are **Whole Number**.
   - Click **Close & Apply**.
3. Create all DAX measures from [DAX_Measures.md](DAX_Measures.md) (`Modeling -> New Measure`).
4. Create the `Rule_Performance_Summary` calculated table from Section 6 of [DAX_Measures.md](DAX_Measures.md).
5. Create a Date/Time hierarchy on `tx_day -> time_bucket -> tx_hour` for drill-down charts (`tx_day` to `tx_hour`).

---

## 4. Global Slicers (Sync Across Pages)

Place these 5 slicers in a left sidebar or top filter bar and enable **Sync Slicers** (`View -> Sync slicers`):
1. **Date / Time:** `tx_timestamp_iso` (Between range slicer) or `time_bucket` dropdown.
2. **Risk Level:** `risk_level` (`Low`, `Medium`, `High`, `Critical`).
3. **Fraud Label:** `actual_status` (`Legitimate`, `Fraud`).
4. **Transaction Amount:** `amount_tier` or `Amount` numeric range slicer.
5. **Fraud Rule:** `triggered_rules_text` (or individual rule toggle slicers / search slicer).

---

## 5. Six Dashboard Pages Specification

### Page 1: Executive Overview
- **KPI Cards (Top Row):**
  - `Total Transactions`
  - `Total Fraud Transactions`
  - `Fraud Rate (%)`
  - `Flagged Transactions`
  - `Precision (%)`
  - `Recall / Detection Rate (%)`
  - `Total Transaction Amount`
- **Visuals:**
  - **Line Chart (Fraud Trend):** Axis = `tx_hour` (drill-down from `tx_day`), Values = `Total Fraud Transactions` & `Flagged Transactions`.
  - **Donut Chart:** Legend = `actual_status`, Values = `Total Transactions`.
  - **Clustered Bar Chart:** Axis = `risk_level`, Values = `Total Transactions`.

### Page 2: Fraud Analysis
- **KPI Cards:** `Total Fraud Transactions`, `Flagged Transactions`, `Fraudulent Transaction Amount`, `F1 Score (%)`, `False Positive Rate (%)`.
- **Visuals:**
  - **Confusion Matrix (Matrix Visual):** Rows = `predicted_status`, Columns = `actual_status`, Values = `Total Transactions`.
  - **Clustered Column Chart:** Actual Fraud vs Predicted Flagged by `amount_tier`.
  - **Donut Chart:** `confusion_outcome` breakdown (`TP`, `FP`, `FN`, `TN`).
  - **Bar Chart:** `Fraudulent Transaction Amount` by `time_bucket`.

### Page 3: Risk Analysis
- **KPI Cards:** `Low Risk Count`, `Medium Risk Count`, `High Risk Count`, `Critical Risk Count`, `Average Risk Score`.
- **Visuals:**
  - **Clustered Bar Chart:** `risk_level` vs `Total Transactions` and `Total Fraud Transactions` (sorted Low -> Medium -> High -> Critical).
  - **Histogram / Column Chart:** `risk_score` (binned by 10 points) vs `Total Transactions`.
  - **Table (High-Risk Details):** Filter `risk_level IN {"High", "Critical"}`; show `transaction_id`, `tx_timestamp_iso`, `Amount`, `risk_score`, `risk_level`, `actual_status`, `triggered_rules_text`.

### Page 4: Fraud Rule Performance
- **Visuals (using `Rule_Performance_Summary` table):**
  - **Clustered Bar Chart:** Axis = `Rule Name`, Values = `Triggers` and `True Positives`.
  - **Clustered Column Chart:** Axis = `Rule Name`, Values = `Precision` (`%`).
  - **Summary Table:** `Rule Name`, `Triggers`, `True Positives`, `Precision`.
  - **Decomposition / Drill-down:** Cross-filter main `powerbi_export` table by clicking a rule slice or selecting via the Fraud Rule slicer.

### Page 5: Time Analysis
- **KPI Cards:** `Midnight Transactions`, `Midnight Fraud Count`, `Midnight Fraud Rate (%)`, `Midnight Boundary Transactions`.
- **Visuals:**
  - **Line & Clustered Column Chart (Fraud by Hour):** X-axis = `tx_hour` (0–23), Column = `Total Transactions`, Line = `Fraud Rate (%)` & `Total Fraud Transactions`.
  - **Column Chart (Fraud by Day):** X-axis = `tx_day`, Values = `Total Fraud Transactions`, `Flagged Transactions` (with drill-down from `tx_day` -> `time_bucket` -> `tx_hour`).
  - **Donut / Bar Chart (Midnight vs Daytime):** Axis = `is_midnight` (or `time_bucket`), Values = `Total Fraud Transactions` and `Fraud Rate (%)`.

### Page 6: Transaction Details
- **KPI Cards:** `Total Transactions` (filtered), `Flagged Transactions`, `Total Transaction Amount`.
- **Main Interactive Table:**
  - Columns: `transaction_id`, `Amount`, `tx_timestamp_iso`, `actual_status` (`fraud_label`), `predicted_status` (`fraud_flag`), `risk_score`, `risk_level`, `triggered_rules_text`, `explanation_summary`.
  - Conditional formatting on `risk_level` (Red for Critical, Orange for High, Amber for Medium, Green for Low) and `actual_status` (Red highlight for Fraud).
  - Enable **Drill-through** from Pages 2, 3, and 5 to Page 6 on `risk_level`, `time_bucket`, or `confusion_outcome`.

---

## 6. Saving the Deliverable

1. Verify cross-filtering and drill-down (`tx_day` -> `tx_hour`) across all 6 pages.
2. Check that KPI totals reconcile with `python notebooks/fraud_analysis_pipeline.py` and SQL view `VW_FRAUD_SUMMARY`.
3. Click **File -> Save As** and save as `powerbi/Credit_Card_Fraud_Dashboard.pbix`.
4. Capture screenshots of all 6 pages for your HCL submission report.
