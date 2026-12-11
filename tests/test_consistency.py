"""Cross-layer consistency tests: JSON config vs SQL scripts vs generated outputs."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
CFG = json.loads((ROOT / "config" / "dataset_config.json").read_text())


def test_sql_risk_bands_match_config():
    sql = (ROOT / "database" / "03_insert_sample_data.sql").read_text()
    t = CFG["risk_thresholds"]
    assert f"{t['medium']:.2f}, 44.99" in sql and f"{t['high']:.2f}, 74.99" in sql and f"{t['critical']:.2f}, 200.00" in sql


def test_sql_velocity_window_matches_config():
    sql = (ROOT / "database" / "04_analysis_queries.sql").read_text()
    assert f"RANGE BETWEEN {CFG['rules']['velocity']['window_seconds']} PRECEDING" in sql


def test_sql_script_header_weights_match_config():
    hdr = (ROOT / "database" / "03_insert_sample_data.sql").read_text()[:600]
    r = CFG["rules"]
    for label, key in [("High Value", "high_value"), ("Velocity", "velocity"), ("Midnight", "midnight"), ("Duplicate", "duplicate"), ("Outlier", "outlier")]:
        assert f"{label} ({r[key]['weight']})" in hdr


def test_f1_uses_unrounded_precision_recall():
    import pandas as pd
    from app.services.evaluation import evaluate_predictions
    # TP=31 FP=1195 FN=18 TN=27227 -> exact F1 = 62/1275 = 4.86%
    y = [1] * 31 + [0] * 1195 + [1] * 18 + [0] * 27227
    f = [1] * 31 + [1] * 1195 + [0] * 18 + [0] * 27227
    m = evaluate_predictions(pd.DataFrame({"fraud_label": y, "fraud_flag": f}))
    assert m.f1_score == 4.86


def test_midnight_boundary_23_59_59_to_00_00_00():
    import pandas as pd
    from app.services.feature_engineering import engineer_features
    df = pd.DataFrame({"Time": [86399.0, 86400.0, 21599.0, 21600.0], "Amount": [10.0, 20.0, 30.0, 40.0], "Class": [0, 0, 0, 0]})
    out = engineer_features(df, CFG)
    assert out["tx_hour"].tolist() == [23, 0, 5, 6]
    assert out["is_midnight"].tolist() == [0, 1, 1, 0]


def test_generated_outputs_reconcile_if_present():
    p = ROOT / "reports" / "outputs" / "kpi_summary.json"
    if not p.exists():
        return
    k = json.loads(p.read_text())
    assert k["TP"] + k["FP"] + k["FN"] + k["TN"] == k["total_transactions"]
    assert k["TP"] + k["FN"] == k["labelled_fraud"]
    assert k["TP"] + k["FP"] == k["flagged_transactions"]
