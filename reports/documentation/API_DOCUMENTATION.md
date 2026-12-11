# API Documentation — Credit Card Transaction & Fraud Pattern Analysis

Base URL (Local): `http://localhost:8000`
Interactive Swagger UI: `http://localhost:8000/docs`
ReDoc Documentation: `http://localhost:8000/redoc`

---

## 1. Health Check

### `GET /api/health`
Returns service availability, active dataset name, and database engine mode.

**Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "Credit Card Transaction & Fraud Pattern Analysis",
  "dataset_loaded": true,
  "active_dataset": "creditcard_demo.csv",
  "db_mode": "SQLite Analytical Engine via SQLAlchemy (Oracle 19c+ Compatible Star Schema)"
}
```

---

## 2. Dataset Ingestion & Reprocessing

### `POST /api/upload`
Uploads a `.csv` transaction dataset (`multipart/form-data`, field `file`), validates required columns (`Time`, `Amount`, `Class`), runs data cleaning, feature engineering, all 5 fraud rules, SQLite warehouse load, and export generation.

**Validation Rules:**
- Rejects non-`.csv` files with `400 Bad Request`.
- Rejects empty files or CSVs missing required columns (`Time`, `Amount`, `Class`) with `400 Bad Request`.

### `POST /api/process`
Re-runs the pipeline on either `"demo"` or `"uploaded"` source with custom rule weights or thresholds.

**Request Body:**
```json
{
  "source": "demo",
  "weights": {
    "high_amount": 20,
    "velocity": 25,
    "midnight": 15,
    "duplicate": 20,
    "outlier": 40
  },
  "flag_threshold_score": 40.0,
  "midnight_start_hour": 0,
  "midnight_end_hour": 5,
  "velocity_window_seconds": 300,
  "velocity_min_count": 4
}
```

---

## 3. Transactions & Explainability

### `GET /api/transactions`
Returns paginated, filterable, sortable transaction records.

**Query Parameters:**
- `fraud_label` (`0` or `1`)
- `fraud_flag` (`0` or `1`)
- `risk_level` (`Low`, `Medium`, `High`, `Critical`, `All`)
- `min_amount`, `max_amount` (`float >= 0`)
- `hour` (`0`–`23`)
- `rule` (`high_amount`, `velocity`, `midnight`, `duplicate`, `outlier`)
- `search` (transaction ID, risk level, time bucket, or rule name substring)
- `sort_by` (`transaction_id`, `tx_time_seconds`, `amount`, `risk_score`, `fraud_label`, `fraud_flag`)
- `sort_dir` (`asc`, `desc`)
- `page` (default `1`), `page_size` (default `25`, max `100`)

### `GET /api/transactions/{transaction_id}`
Returns complete metadata, rule breakdown (`rule_breakdown` array of 5 rules), and human-readable `explanation_summary`. Returns `404` if not found.

---

## 4. Metrics & Data Quality

### `GET /api/metrics`
Returns the confusion matrix (`true_positives`, `true_negatives`, `false_positives`, `false_negatives`) and imbalanced metrics (`precision`, `recall`, `f1_score`, `accuracy`, `specificity`, `fraud_detection_rate`, `false_positive_rate`, `imbalance_note`).

### `GET /api/summary`
Returns executive KPIs, confusion matrix metrics, active rule thresholds, and 6 dynamically generated analytical insights.

### `GET /api/data-quality`
Returns the latest `DataQualityReport` including `status` (`PASS` / `WARNING` / `FAIL`), raw vs. clean row counts, duplicate count, missing values, invalid timestamps/amounts/labels, zero-amount rows, Amount IQR outlier count, and cleaning operations log.

---

## 5. Fraud Pattern Analysis, Rules & Exports

### `GET /api/analysis`
Returns combined executive summary, filtered pattern distributions (`fraud_by_hour`, `fraud_by_amount_range`, `fraud_by_time_bucket`, `risk_distribution`, `rule_frequency`, `duplicate_analysis`, `outlier_analysis`), and live SQL analytics bundle (`VW_FRAUD_SUMMARY`, `VW_RISK_DISTRIBUTION`, `VW_AMOUNT_ANALYSIS`, `VW_HOURLY_FRAUD_ANALYSIS`, `VW_RULE_PERFORMANCE`, and 300s rolling window velocity queries).

**Optional Query Parameters:** `risk_level`, `time_bucket`, `only_flagged`.

### `GET /api/rules`
Returns per-rule trigger counts, true positives, false positives, standalone rule precision (`VW_RULE_PERFORMANCE`), active weights/thresholds, and overall evaluation metrics.

### `GET /api/fraud-patterns` & `GET /api/sql-analytics` & `GET /api/rule-performance`
Granular endpoints returning the pattern distributions, SQL views/window-function bundle, and rule metrics respectively.

### `GET /api/export?format={cleaned|powerbi|quality}`
Streams downloadable CSV files (`cleaned_transactions.csv`, `powerbi_export.csv`, or `data_quality_report.csv`).


---
## Verification (this submission)
Run with uvicorn on port 8765: `/api/health`, `/api/summary`, `/api/metrics`, `/api/data-quality`, `/api/rule-performance`, `/api/transactions`, `/api/sql-analytics` returned HTTP 200; `/api/transactions/999999999` returned 404 with a JSON error. Note: the transactions endpoint paginates with `page`/`page_size` (a `limit` query parameter is ignored).
