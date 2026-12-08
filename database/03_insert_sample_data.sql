-- ============================================================================
-- 03_insert_sample_data.sql
-- Oracle Seed & Sample Loading Script
-- Weights: High Value (20), Velocity (25), Midnight (15), Duplicate (20), Outlier (40)
-- Flag threshold: 40 | Risk bands: Low (0-24.99), Medium (25-44.99), High (45-74.99), Critical (75+)
-- For bulk loading cleaned_transactions.csv, use SQL*Loader or Python oracledb.
-- ============================================================================

-- 1. Populate Risk Profile Dimension
INSERT INTO DIM_RISK_PROFILE (risk_profile_id, risk_level, min_score, max_score, recommended_action)
VALUES (1, 'Low', 0.00, 24.99, 'Auto-approve and log for baseline monitoring');

INSERT INTO DIM_RISK_PROFILE (risk_profile_id, risk_level, min_score, max_score, recommended_action)
VALUES (2, 'Medium', 25.00, 44.99, 'Passive step-up verification or batch review');

INSERT INTO DIM_RISK_PROFILE (risk_profile_id, risk_level, min_score, max_score, recommended_action)
VALUES (3, 'High', 45.00, 74.99, 'Trigger analyst queue alert and cardholder SMS check');

INSERT INTO DIM_RISK_PROFILE (risk_profile_id, risk_level, min_score, max_score, recommended_action)
VALUES (4, 'Critical', 75.00, 200.00, 'Immediate hold pending fraud operations verification');

-- 2. Populate Sample Ingestion Batch
INSERT INTO DIM_INGESTION_BATCH (
    batch_id, dataset_name, total_raw_rows, clean_rows, duplicate_rows,
    missing_values_count, invalid_amounts_count, invalid_labels_count, quality_status
) VALUES (
    'sample-batch-001', 'ULB Credit Card Sample', 6, 5, 1, 0, 0, 0, 'WARNING'
);

-- 3. Populate Sample Time Dimension Records (including 23:59 -> 00:00 -> 00:01 midnight boundary)
INSERT INTO DIM_TIME (time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
VALUES (1439, 0, 23, 59, 'Evening (18-23)', 0, 1);

INSERT INTO DIM_TIME (time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
VALUES (1440, 1, 0, 0, 'Late Night (00-05)', 1, 1);

INSERT INTO DIM_TIME (time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
VALUES (1441, 1, 0, 1, 'Late Night (00-05)', 1, 1);

INSERT INTO DIM_TIME (time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
VALUES (1560, 1, 2, 0, 'Late Night (00-05)', 1, 0);

INSERT INTO DIM_TIME (time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
VALUES (2160, 1, 12, 0, 'Afternoon (12-17)', 0, 0);

-- 4. Populate Sample Fact Transactions
INSERT INTO FACT_TRANSACTIONS (
    transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
    amount, fraud_label, fraud_flag, risk_score, risk_level,
    rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
    velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
    triggered_rules_text, explanation_summary
) VALUES (
    1, 'sample-batch-001', 1439, 1, 86340, '2023-09-01T23:59:00',
    42.50, 0, 0, 0, 'Low',
    0, 0, 0, 0, 0,
    1, 0.4200, 0, 'A1|PCA_010101',
    'None', 'No fraud rules triggered; transaction aligns with baseline distribution.'
);

INSERT INTO FACT_TRANSACTIONS (
    transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
    amount, fraud_label, fraud_flag, risk_score, risk_level,
    rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
    velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
    triggered_rules_text, explanation_summary
) VALUES (
    2, 'sample-batch-001', 1440, 4, 86400, '2023-09-02T00:00:00',
    1290.00, 1, 1, 75, 'Critical',
    1, 0, 1, 0, 1,
    1, 5.1800, 0, 'A5|PCA_101010',
    'High Value Transaction, Midnight / Unusual Time, Statistical Outlier',
    'Flagged (score 75): high value above threshold, midnight hour (00:00), and multi-component PCA outlier.'
);

INSERT INTO FACT_TRANSACTIONS (
    transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
    amount, fraud_label, fraud_flag, risk_score, risk_level,
    rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
    velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
    triggered_rules_text, explanation_summary
) VALUES (
    3, 'sample-batch-001', 1441, 2, 86460, '2023-09-02T00:01:00',
    19.99, 0, 0, 35, 'Medium',
    0, 0, 1, 1, 0,
    2, 0.8500, 1, 'A1|PCA_110011',
    'Midnight / Unusual Time, Duplicate / Suspicious',
    'Elevated risk (score 35): midnight window (00:01) with near-duplicate amount/cohort signature.'
);

INSERT INTO FACT_TRANSACTIONS (
    transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
    amount, fraud_label, fraud_flag, risk_score, risk_level,
    rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
    velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
    triggered_rules_text, explanation_summary
) VALUES (
    4, 'sample-batch-001', 1560, 4, 93600, '2023-09-02T02:00:00',
    2125.87, 1, 1, 100, 'Critical',
    1, 1, 1, 0, 1,
    5, 7.6400, 0, 'A5|PCA_001100',
    'High Value Transaction, Velocity Anomaly, Midnight / Unusual Time, Statistical Outlier',
    'Flagged (score 100): high amount, 5 cohort transactions in 300s window, 02:00 AM window, and strong PCA outlier.'
);

INSERT INTO FACT_TRANSACTIONS (
    transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
    amount, fraud_label, fraud_flag, risk_score, risk_level,
    rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
    velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
    triggered_rules_text, explanation_summary
) VALUES (
    5, 'sample-batch-001', 2160, 1, 129600, '2023-09-02T12:00:00',
    68.40, 0, 0, 0, 'Low',
    0, 0, 0, 0, 0,
    1, 0.5100, 0, 'A2|PCA_010101',
    'None', 'No fraud rules triggered; transaction aligns with baseline distribution.'
);

COMMIT;
