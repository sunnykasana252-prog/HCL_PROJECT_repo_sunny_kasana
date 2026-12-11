# Entity-Relationship Diagram — Oracle Star Schema

The analytical warehouse uses a **Star Schema** centered on `FACT_TRANSACTIONS` joined to three dimension tables (`DIM_TIME`, `DIM_RISK_PROFILE`, and `DIM_INGESTION_BATCH`).

![Star Schema ER Diagram](er_diagram.png)

## Logical Schema Overview

```mermaid
erDiagram
    DIM_TIME ||--o{ FACT_TRANSACTIONS : "time_id (1:N)"
    DIM_RISK_PROFILE ||--o{ FACT_TRANSACTIONS : "risk_profile_id (1:N)"
    DIM_INGESTION_BATCH ||--o{ FACT_TRANSACTIONS : "batch_id (1:N)"

    DIM_TIME {
        NUMBER_10 time_id PK
        NUMBER_5 tx_day
        NUMBER_2 tx_hour
        NUMBER_2 tx_minute
        VARCHAR2_30 time_bucket
        NUMBER_1 is_midnight
        NUMBER_1 is_midnight_boundary
    }

    DIM_RISK_PROFILE {
        NUMBER_4 risk_profile_id PK
        VARCHAR2_20 risk_level
        NUMBER_6_2 min_score
        NUMBER_6_2 max_score
        VARCHAR2_120 recommended_action
    }

    DIM_INGESTION_BATCH {
        VARCHAR2_64 batch_id PK
        VARCHAR2_150 dataset_name
        TIMESTAMP ingested_at
        NUMBER_12 total_raw_rows
        NUMBER_12 clean_rows
        NUMBER_12 duplicate_rows
        NUMBER_12 missing_values_count
        NUMBER_12 invalid_amounts_count
        NUMBER_12 invalid_labels_count
        VARCHAR2_20 quality_status
    }

    FACT_TRANSACTIONS {
        NUMBER_12 transaction_id PK
        VARCHAR2_64 batch_id FK
        NUMBER_10 time_id FK
        NUMBER_4 risk_profile_id FK
        NUMBER_14_2 tx_time_seconds
        VARCHAR2_32 tx_timestamp_iso
        NUMBER_14_2 amount
        NUMBER_1 fraud_label
        NUMBER_1 fraud_flag
        NUMBER_6_2 risk_score
        VARCHAR2_20 risk_level
        NUMBER_1 rule_high_amount
        NUMBER_1 rule_velocity
        NUMBER_1 rule_midnight
        NUMBER_1 rule_duplicate
        NUMBER_1 rule_outlier
        NUMBER_8 velocity_tx_count
        NUMBER_10_4 outlier_score
        NUMBER_1 is_duplicate_suspect
        VARCHAR2_64 velocity_group_key
        VARCHAR2_500 triggered_rules_text
        VARCHAR2_1000 explanation_summary
    }
```

## Cardinality & Integrity Rules

1. **`DIM_TIME` (1) -> `FACT_TRANSACTIONS` (N):** Every transaction maps to an exact minute-level `time_id` (`tx_day * 1440 + tx_hour * 60 + tx_minute`), capturing midnight (`00:00–05:59`) and midnight-boundary (`23:55–00:05`) flags.
2. **`DIM_RISK_PROFILE` (1) -> `FACT_TRANSACTIONS` (N):** Maps composite risk scores into four deterministic risk bands (`Low: 0–24.99`, `Medium: 25–44.99`, `High: 45–74.99`, `Critical: 75–200`).
3. **`DIM_INGESTION_BATCH` (1) -> `FACT_TRANSACTIONS` (N):** Links every scored transaction back to its ingestion audit batch and data-quality status (`PASS`, `WARNING`, `FAIL`).
