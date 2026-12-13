-- Run from repository root after generating the Oracle CSVs.
OPTIONS (SKIP=1, ERRORS=100)
LOAD DATA
INFILE 'data/processed/oracle_load_dim_risk_profile.csv'
APPEND INTO TABLE DIM_RISK_PROFILE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(risk_profile_id, risk_level, min_score, max_score, recommended_action CHAR(120))
