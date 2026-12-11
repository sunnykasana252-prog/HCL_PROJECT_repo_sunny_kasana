-- SQL*Loader control file for FACT_TRANSACTIONS (Oracle 19c+).  NOT EXECUTED in this submission (no Oracle instance available).
-- Usage:  sqlldr userid=USER/PASS@DSN control=transactions.ctl log=transactions.log
-- Prerequisites: run 01_create_tables.sql, 02_constraints.sql and 03_insert_sample_data.sql first,
--                then python database/prepare_oracle_load.py  (creates oracle_load_fact.csv, dim_time.csv, batch row).
OPTIONS (SKIP=1, ERRORS=100)
LOAD DATA
INFILE '../../data/processed/oracle_load_fact.csv'
APPEND INTO TABLE FACT_TRANSACTIONS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  transaction_id, batch_id, time_id, risk_profile_id, tx_time_seconds, tx_timestamp_iso,
  amount, fraud_label, fraud_flag, risk_score, risk_level,
  rule_high_amount, rule_velocity, rule_midnight, rule_duplicate, rule_outlier,
  velocity_tx_count, outlier_score, is_duplicate_suspect, velocity_group_key,
  triggered_rules_text CHAR(500), explanation_summary CHAR(1000)
)
