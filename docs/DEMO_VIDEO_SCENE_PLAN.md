# Project Demonstration Video: Script and Recording Plan

## Delivery status

The final demonstration video has **not** been recorded or edited. This file is the factual narration and capture plan prepared because a suitable Indian-English male voice generator and video editor were unavailable in the review environment. No voice track or fake Power BI screenshots are presented as a finished video.

The script is written for a 6–8 minute, 1920×1080, 16:9 screen recording at a calm, medium pace. Use a consistent Indian English male neural voice or a real student recording. Preview the voice and pronounce technical terms clearly. Keep music very low under speech. Do not use the earlier US English female system-voice track.

## Scene plan and narration

### Scene 1 — Introduction (0:00–0:35)

**Capture:** Project title, then repository README.

**Narration:**

“Hi everyone! This is my HCL project, titled Credit Card Transaction and Fraud Pattern Analysis System. In this video, I'll show you how my project works, how it identifies suspicious credit card transactions, and how it analyzes fraud patterns using Python, SQL, and data analysis. So, let's get started!”

### Scene 2 — Problem statement (0:35–1:10)

**Capture:** README problem statement and the summary of class balance.

**Narration:**

“Credit card fraud analysis is challenging because genuine transactions greatly outnumber fraudulent ones. In this project’s demo sample, only 49 of 28,471 cleaned transactions are labelled as fraud. That is about 0.17 percent. A system can appear accurate simply by calling every transaction legitimate, while missing every fraud case. So I compare the rule-based alerts with the dataset labels and report precision and recall, along with the confusion counts.”

### Scene 3 — Project architecture (1:10–1:45)

**Capture:** `schema/er_diagram.png`, then the Python, database, API, and Power BI folders.

**Narration:**

“The workflow starts with the transaction CSV. Python validates and cleans the records, creates time and risk features, applies five explainable rules, and calculates evaluation metrics. The project also has a SQLite-backed analysis layer and a FastAPI service. Oracle SQL scripts and a star-schema diagram are included as database deliverables. The Power BI export and DAX definitions are prepared from the same transaction results. I’ll show which parts were executed and which still need their target desktop or database environment.”

### Scene 4 — Dataset and cleaning (1:45–2:30)

**Capture:** `data/raw/creditcard_demo.csv`, the generated data-quality summary, and the cleaning code. Avoid scrolling so quickly that columns are unreadable.

**Narration:**

“The source is the ULB credit-card fraud dataset, which contains anonymized PCA features, transaction time, amount, and the Class label. The project uses a reproducible ten-percent sample with 28,481 input rows and 49 labelled fraud cases. Cleaning removes ten exact duplicate rows, leaving 28,471. The data-quality report records this as a warning and shows the checks that ran. The dataset has no real cardholder or merchant identifiers, so the project does not invent them.”

### Scene 5 — Five fraud rules (2:30–3:30)

**Capture:** `backend/app/services/fraud_rules.py`, `config/dataset_config.json`, and `reports/outputs/fraud_rule_performance.csv`.

**Narration:**

“The rule engine combines five checks into a risk score. A high-value transaction adds 20 points. A velocity anomaly adds 25 points when a behavioural cohort has at least four transactions in a rolling five-minute window. A transaction between midnight and 5:59 adds 15 points. A near-duplicate amount and cohort within 120 seconds adds 20 points. A statistical outlier adds 40 points. A score of 40 or more becomes a suspicious flag. These are screening alerts, not confirmed fraud labels. Because there is no card identifier, the velocity and duplicate rules use a documented behavioural proxy and have limitations.”

### Scene 6 — Python output and results (3:30–4:30)

**Capture:** Run `python notebooks/fraud_analysis_pipeline.py` from the repository root. Show the output and then the confusion-matrix/report charts.

**Narration:**

“Here the pipeline reports 28,471 cleaned transactions, 49 labelled fraud cases, and 1,226 rule-flagged transactions. The confusion counts are 31 true positives, 1,195 false positives, 18 false negatives, and 27,227 true negatives. Precision is 2.53 percent, recall is 63.27 percent, and the F1 score is 4.86 percent. The rules catch some labelled fraud, but they also create many false alerts. This is why accuracy alone would be misleading for this highly imbalanced dataset. The measures are evaluated on this sample and have not been validated on a separate holdout set.”

### Scene 7 — SQL and database (4:30–5:15)

**Capture:** `database/` scripts, then run `python database/run_sql_on_sqlite.py` and show its nine query results.

**Narration:**

“The repository includes Oracle DDL, constraints, loading scripts, analytical queries, views, and validations. In this environment, I ran all nine analytical statements through the project’s SQLite verification runner, and the five rule totals reconcile with Python. Oracle itself was not available, so I cannot claim that the scripts were executed on Oracle 19c. The execution report documents this limitation and the steps for a real Oracle run.”

### Scene 8 — FastAPI (5:15–5:55)

**Capture:** Start the API from the repository root with `python -m uvicorn app.main:app --app-dir backend --reload --port 8000`, open `http://localhost:8000/docs`, and demonstrate health, metrics, transactions, and one missing ID response.

**Narration:**

“The FastAPI service exposes the analysis through documented endpoints. Swagger UI is available at slash docs, and the OpenAPI document is available from the service. The tests verify the main health, metrics, transaction, analysis, and data-quality routes. They also check that an unknown transaction returns 404 and invalid pagination returns 422. The API serves the project’s analysis; it is not a real-time card authorization system.”

### Scene 9 — Power BI deliverables (5:55–6:35)

**Capture:** Show the export CSV, DAX measures, and dashboard specification. Do not show a mockup or call it a working PBIX dashboard.

**Narration:**

“For Power BI, the project prepares a 28,471-row transaction export, DAX measure definitions, and a six-page dashboard specification. The design covers an executive overview, fraud analysis, risk analysis, rule performance, time analysis, and transaction details, with slicers and drill-through guidance. The editable PBIX has not yet been created or verified, so I’m showing the actual preparation files rather than presenting a mock dashboard as complete.”

### Scene 10 — Conclusion (6:35–7:00)

**Capture:** Return to project summary, then show the final screen. The final screen alone displays the student details below.

**Narration:**

“This project brings together data cleaning, explainable fraud rules, SQL analysis, API access, and measurable results. It also makes the limits clear: many false alerts, a proxy for transaction velocity, unverified Oracle execution, and a Power BI dashboard that still needs to be built. So, that's a quick overview of my project. Thank you for watching!”

**Final screen only:**

Sunny Kasana

Roll Number: 2500320101200

ABES Engineering College

## Recording and editing checklist

- Capture the real application output and project files; never fabricate a chart, database result, dashboard, or test result.
- Use 1920×1080, 16:9; keep text large enough to read and leave time to inspect each output.
- Record one narration segment per scene so pauses and timing can be adjusted without changing the technical meaning.
- Use a natural Indian English male voice, medium pace, consistent speaker, short pauses between sections, and gentle emphasis on Python, SQL, FastAPI, and fraud detection.
- Keep narration clearly above any music; use no music if it competes with speech.
- Include the student's name, roll number, and college only on the final screen, not in the spoken introduction.
- Before export, replace the Power BI preparation-only scene with the actual verified PBIX walkthrough if the dashboard is completed, and add genuine Oracle evidence only after an Oracle run.
- Export an MP4 at 1920×1080 and 16:9, then watch the complete file once to check audio clarity, timing, and factual accuracy.
