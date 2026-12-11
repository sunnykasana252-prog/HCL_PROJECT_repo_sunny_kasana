# Problem Statement — Credit Card Transaction & Fraud Pattern Analysis System

## 1. Business Context
Electronic payment networks process high volumes of card transactions continuously across merchants, time zones, and spending tiers. Only a tiny fraction of those transactions—typically less than **0.20%**—are fraudulent, yet undetected fraud causes direct financial chargebacks, operational investigation overhead, and loss of cardholder trust.

## 2. Core Analytical Challenges
1. **Extreme Class Imbalance:** In the authentic ULB Credit Card Fraud Detection dataset (`284,807` transactions, `492` frauds = `0.1727%`; stratified 10% demo sample: `28,481` raw rows, `49` frauds = `0.1720%`), standard classification accuracy is misleading. A naive classifier predicting every transaction as legitimate achieves `99.83%` accuracy while catching `0%` of actual fraud.
2. **Lack of Explainability in Black-Box Alerts:** Banking and compliance teams require auditable, human-readable reasons explaining *why* a transaction was flagged (e.g., high value, rapid cohort velocity, late-night timing, near-duplicate signature, or multivariate PCA deviation).
3. **Privacy-Preserving Data Constraints:** Public benchmarks anonymize cardholder PANs and merchant IDs into PCA components (`V1`–`V28`). Any analytical solution must avoid inventing fake customer or merchant identities and instead document proxy cohorts transparently.
4. **Cross-Tool Reconciliation:** Enterprises rely on Python pipelines for scoring, Oracle SQL warehouses for analytical querying, and Power BI dashboards for executive monitoring. Results must reconcile consistently across all three layers.

## 3. Target Solution
Build an end-to-end **Credit Card Transaction & Fraud Pattern Analysis System** (HCL Career Training Project No. 7) that:
- Ingests and cleans raw credit card transactions with an auditable data-quality log.
- Evaluates five configurable, explainable fraud detection rules and computes composite risk scores (`Low`, `Medium`, `High`, `Critical`).
- Measures Precision, Recall, F1-score, Specificity, and False Positive Rate against ground-truth `Class` labels.
- Persists results in an Oracle 19c+ compatible star schema (with a local SQLite analytical mirror via SQLAlchemy) supporting window-function velocity queries and analytical views.
- Exposes a documented FastAPI REST service (`/docs`) and exports a curated dataset + DAX model for a 6-page Power BI Desktop dashboard.
