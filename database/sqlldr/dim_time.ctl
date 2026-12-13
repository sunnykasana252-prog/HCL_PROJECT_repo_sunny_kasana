-- Run from repository root after generating the Oracle CSVs.
OPTIONS (SKIP=1, ERRORS=100)
LOAD DATA
INFILE 'data/processed/oracle_load_dim_time.csv'
APPEND INTO TABLE DIM_TIME
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(time_id, tx_day, tx_hour, tx_minute, time_bucket, is_midnight, is_midnight_boundary)
