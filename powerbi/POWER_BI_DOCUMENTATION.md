# Power BI Documentation

## Delivery status

**The editable Power BI `.pbix` dashboard has not been created or verified.** Power BI Desktop was unavailable in the review environment. This folder contains the real export data, DAX definitions, and a six-page build specification; it does not contain a working dashboard or screenshots of one. Do not present the specification or the Matplotlib report charts as a Power BI dashboard.

## Dataset and authoritative file

- Authoritative export: `powerbi/powerbi_export.csv`.
- Compatibility copy for the dashboard specification: `powerbi/datasets/powerbi_export.csv`.
- Both contain 28,471 rows and 29 columns. `python tools/generate_outputs.py` copies the authoritative file byte-for-byte to the compatibility path.
- The export is generated from the cleaned and scored demo transactions by the project pipeline. It contains actual labels, rule flags, risk scores, time fields, and human-readable explanations.

Use the root export as the source when importing data. If the two files differ after a manual edit, regenerate the pipeline outputs and use the root export.

## Data model

Import the CSV as one table named `powerbi_export`. The file is a pre-enriched, flat transaction fact table. It does not define Power BI dimension tables or model relationships. The four-table Oracle star schema in `database/` is a separate SQL deliverable and has not been executed on Oracle in this environment.

Key fields include:

- Transaction and time: `transaction_id`, `tx_time_seconds`, `tx_timestamp_iso`, `tx_day`, `tx_hour`, `tx_minute`, `time_bucket`.
- Amount: `Amount`, `amount_tier`.
- Ground truth and alert result: `fraud_label`, `fraud_flag`, `actual_status`, `predicted_status`, `confusion_outcome`.
- Risk: `risk_score`, `risk_level`.
- Rules: `rule_high_amount`, `rule_velocity`, `rule_midnight`, `rule_duplicate`, `rule_outlier`.
- Explanations and supporting features: `velocity_tx_count`, `outlier_score`, `is_duplicate_suspect`, `velocity_group_key`, `triggered_rules_text`, `explanation_summary`.

Set timestamps to Date/Time, `Amount` and score fields to Decimal Number, and ID, label, flag, day, hour, minute, and rule fields to Whole Number. Keep `transaction_id` as an identifier rather than summing it.

## Dashboard pages to build

Follow `DASHBOARD_BUILD_SPEC.md` and `DAX_Measures.md` for the full visual and measure specifications.

1. **Executive Overview:** transaction count, labelled fraud, flagged alerts, fraud rate, precision, recall, and hourly or daily trends.
2. **Fraud Analysis:** actual labels compared with rule flags, confusion outcomes, and fraud amount patterns.
3. **Risk Analysis:** transaction distribution by risk band, score distribution, and high-risk transaction details.
4. **Rule Performance:** trigger counts, true positives, false positives, and precision by each of the five existing rules.
5. **Time Analysis:** transactions and labelled fraud by hour/day, midnight window, and boundary rows. The clock starts at a documented assumed 00:00; it is not verified local time.
6. **Transaction Details:** filterable transaction rows with the label, flag, score, risk band, triggered rules, and explanation.

Use synchronized slicers for time, risk level, actual fraud label, amount/tier, and rule. Add drill-through to the transaction details page and verify cross-filter behavior after the PBIX exists.

## DAX and expected values

Use the existing measures in `DAX_Measures.md` as the starting point. Validate totals against the regenerated pipeline outputs before adding any measures. Current verified values are:

| Measure | Value |
|---|---:|
| Cleaned transactions | 28,471 |
| Labelled fraud | 49 |
| Rule-flagged transactions | 1,226 |
| True positives | 31 |
| False positives | 1,195 |
| False negatives | 18 |
| True negatives | 27,227 |
| Precision | 2.53% |
| Recall | 63.27% |
| F1 score | 4.86% |

These metrics compare rule-based alerts with the dataset's `Class` labels. A flagged transaction is not automatically confirmed fraud.

## Refresh and use

1. From the repository root, create/activate the project environment and run `python notebooks/fraud_analysis_pipeline.py`.
2. Run `python tools/generate_outputs.py` to rebuild reports and charts and synchronize the compatibility CSV.
3. In Power BI Desktop, import `powerbi/powerbi_export.csv` with **Get Data → Text/CSV**. Confirm the data types listed above and select **Close & Apply**.
4. Add the measures from `DAX_Measures.md`, then build the six pages according to `DASHBOARD_BUILD_SPEC.md`.
5. Verify all totals against `reports/outputs/kpi_summary.json`, test slicers, drill-through, tooltips, and cross-filtering, and save as `powerbi/Credit_Card_Fraud_Dashboard.pbix`.
6. Capture genuine screenshots from the saved PBIX and store them under `powerbi/dashboard/screenshots/` only after the dashboard has been built and checked.

## Remaining acceptance work

- Build and open the actual PBIX in Power BI Desktop.
- Verify all six pages, measures, filter interactions, and drill-through against the project outputs.
- Save the PBIX and capture genuine screenshots. No PBIX or dashboard screenshots are included yet.
