-- Run from repository root after generating the Oracle CSVs.
OPTIONS (SKIP=1, ERRORS=100)
LOAD DATA
INFILE 'data/processed/oracle_load_batch.csv'
APPEND INTO TABLE DIM_INGESTION_BATCH
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(batch_id, dataset_name, total_raw_rows, clean_rows, duplicate_rows,
 missing_values_count, invalid_amounts_count, invalid_labels_count, quality_status)
