"""Integration tests for FastAPI endpoints, CSV upload, and SQL validation checks."""

from __future__ import annotations

import io

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from app.database import query_dicts
from app.main import app


def _sample_csv_bytes() -> bytes:
    rows = []
    rng = np.random.default_rng(123)
    for i in range(40):
        row = {
            "Time": float(i * 45),
            "Amount": round(float(15 + (i % 7) * 12), 2),
            "Class": 1 if i in (2, 35) else 0,
        }
        for c in range(1, 29):
            row[f"V{c}"] = round(float(rng.normal(0.0, 0.4) + (8.0 if i in (2, 35) and c <= 6 else 0.0)), 6)
        rows.append(row)
    # Add an exact duplicate row and a negative amount row to test cleaning via upload
    rows.append(dict(rows[0]))
    rows.append({**rows[1], "Amount": -5.0})

    buf = io.StringIO()
    pd.DataFrame(rows).to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


def test_health_and_core_endpoints() -> None:
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        metrics_res = client.get("/api/metrics")
        assert metrics_res.status_code == 200
        m = metrics_res.json()
        assert {"true_positives", "false_positives", "false_negatives", "true_negatives", "precision", "recall", "f1_score"} <= set(m)

        tx_res = client.get("/api/transactions?page=1&page_size=10")
        assert tx_res.status_code == 200
        tx_payload = tx_res.json()
        assert len(tx_payload["items"]) <= 10
        assert tx_payload["total"] > 0

        first_id = tx_payload["items"][0]["transaction_id"]
        detail_res = client.get(f"/api/transactions/{first_id}")
        assert detail_res.status_code == 200
        assert len(detail_res.json()["rule_breakdown"]) == 5

        analysis_res = client.get("/api/analysis")
        assert analysis_res.status_code == 200
        assert "sql_analytics" in analysis_res.json()

        rules_res = client.get("/api/rules")
        assert rules_res.status_code == 200
        assert len(rules_res.json()["rules"]) == 5

        dq_res = client.get("/api/data-quality")
        assert dq_res.status_code == 200
        assert dq_res.json()["rows_after_cleaning"] > 0


def test_swagger_unknown_transaction_and_invalid_pagination() -> None:
    with TestClient(app) as client:
        assert client.get("/docs").status_code == 200
        assert client.get("/openapi.json").status_code == 200

        unknown = client.get("/api/transactions/999999999")
        assert unknown.status_code == 404
        assert "was not found" in unknown.json()["detail"]

        invalid_pagination = client.get("/api/transactions?page=0&page_size=9999")
        assert invalid_pagination.status_code == 422


def test_csv_upload_and_invalid_upload_handling() -> None:
    with TestClient(app) as client:
        bad_res = client.post(
            "/api/upload",
            files={"file": ("not_csv.txt", b"hello", "text/plain")},
        )
        assert bad_res.status_code == 400

        csv_bytes = _sample_csv_bytes()
        up_res = client.post(
            "/api/upload",
            files={"file": ("synthetic_upload.csv", csv_bytes, "text/csv")},
        )
        assert up_res.status_code == 200
        body = up_res.json()
        assert body["schema_valid"] is True
        assert body["data_quality"]["rows_before_cleaning"] == 42
        assert body["data_quality"]["duplicate_rows"] == 1
        assert body["data_quality"]["invalid_amounts"] == 1
        assert body["data_quality"]["rows_after_cleaning"] == 40

        # Restore demo dataset so persisted exports stay on the authentic ULB demo sample
        restore = client.post("/api/process", json={"source": "demo"})
        assert restore.status_code == 200


def test_sql_integrity_and_view_reconciliation() -> None:
    with TestClient(app) as client:
        summary_res = client.get("/api/summary")
        assert summary_res.status_code == 200
        summary = summary_res.json()

        # 1. No orphaned keys (mirrors 06_validation.sql)
        orphan_time = query_dicts(
            "SELECT COUNT(*) AS c FROM FACT_TRANSACTIONS ft LEFT JOIN DIM_TIME dt ON ft.time_id = dt.time_id WHERE dt.time_id IS NULL"
        )
        orphan_risk = query_dicts(
            "SELECT COUNT(*) AS c FROM FACT_TRANSACTIONS ft LEFT JOIN DIM_RISK_PROFILE dr ON ft.risk_profile_id = dr.risk_profile_id WHERE dr.risk_profile_id IS NULL"
        )
        assert orphan_time[0]["c"] == 0
        assert orphan_risk[0]["c"] == 0

        # 2. Risk score bands align with DIM_RISK_PROFILE
        mismatched_bands = query_dicts(
            """
            SELECT COUNT(*) AS c
            FROM FACT_TRANSACTIONS ft
            JOIN DIM_RISK_PROFILE dr ON ft.risk_profile_id = dr.risk_profile_id
            WHERE ft.risk_score < dr.min_score OR ft.risk_score > dr.max_score
            """
        )
        assert mismatched_bands[0]["c"] == 0

        # 3. Reconcile SQL VW_FRAUD_SUMMARY with Python pipeline metrics
        vw_summary = query_dicts("SELECT * FROM VW_FRAUD_SUMMARY")[0]
        assert vw_summary["total_transactions"] == summary["total_transactions"]
        assert vw_summary["fraud_transactions"] == summary["fraud_transactions"]
        assert vw_summary["flagged_transactions"] == summary["flagged_transactions"]
        assert vw_summary["tp"] == summary["metrics"]["true_positives"]
        assert vw_summary["fp"] == summary["metrics"]["false_positives"]
        assert vw_summary["fn"] == summary["metrics"]["false_negatives"]
        assert vw_summary["tn"] == summary["metrics"]["true_negatives"]

        # 4. Verify all other views execute cleanly
        assert len(query_dicts("SELECT * FROM VW_RISK_DISTRIBUTION")) == 4
        assert len(query_dicts("SELECT * FROM VW_RULE_PERFORMANCE")) == 5
        assert len(query_dicts("SELECT * FROM VW_HOURLY_FRAUD_ANALYSIS")) > 0
        assert len(query_dicts("SELECT * FROM VW_AMOUNT_ANALYSIS")) > 0
