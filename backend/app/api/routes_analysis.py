"""Fraud pattern analytics, rule performance, SQL views, and CSV/Power BI exports."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.config import get_settings, resolve_project_path
from app.database import query_dicts
from app.services.analytics import get_fraud_patterns_analytics, get_sql_analytics_bundle
from app.services.pipeline import pipeline_state

router = APIRouter(prefix="/api", tags=["Analytics & Exports"])


@router.get("/analysis")
def get_analysis(
    risk_level: str | None = Query(default=None),
    time_bucket: str | None = Query(default=None),
    only_flagged: bool = Query(default=False),
) -> dict:
    """Return combined pattern analytics, SQL view results, and automated insights."""
    pipeline_state.ensure_initialized()
    assert pipeline_state.summary is not None
    return {
        "summary": pipeline_state.summary,
        "patterns": get_fraud_patterns_analytics(
            risk_level=risk_level,
            time_bucket=time_bucket,
            only_flagged=only_flagged,
        ),
        "sql_analytics": get_sql_analytics_bundle(),
    }


@router.get("/rules")
def get_rules() -> dict:
    """Return active rule configuration, weights, thresholds, and per-rule SQL performance."""
    pipeline_state.ensure_initialized()
    assert pipeline_state.summary is not None
    rules = query_dicts("SELECT * FROM VW_RULE_PERFORMANCE ORDER BY total_triggers DESC")
    return {
        "rules": rules,
        "active_thresholds": pipeline_state.summary.active_thresholds,
        "metrics": pipeline_state.summary.metrics,
    }


@router.get("/fraud-patterns")
def get_fraud_patterns(
    risk_level: str | None = Query(default=None),
    time_bucket: str | None = Query(default=None),
    only_flagged: bool = Query(default=False),
) -> dict:
    """Return filtered hourly, amount-tier, risk-level, and rule frequency patterns."""
    pipeline_state.ensure_initialized()
    return get_fraud_patterns_analytics(
        risk_level=risk_level,
        time_bucket=time_bucket,
        only_flagged=only_flagged,
    )


@router.get("/rule-performance")
def get_rule_performance() -> dict:
    """Return per-rule performance metrics and overall confusion matrix."""
    return get_rules()


@router.get("/sql-analytics")
def get_sql_analytics() -> dict:
    """Execute SQL views and window-function queries against the relational store."""
    pipeline_state.ensure_initialized()
    return get_sql_analytics_bundle()


@router.get("/export")
def export_dataset(
    format: str = Query(default="cleaned", pattern="^(cleaned|powerbi|quality)$"),
) -> FileResponse:
    """Download processed CSV exports (cleaned, powerbi, or quality report)."""
    pipeline_state.ensure_initialized()
    settings = get_settings()
    if format == "powerbi":
        path = resolve_project_path(settings.powerbi_export_path)
        filename = "powerbi_export.csv"
    elif format == "quality":
        path = resolve_project_path(settings.quality_report_csv_path)
        filename = "data_quality_report.csv"
    else:
        path = resolve_project_path(settings.cleaned_dataset_path)
        filename = "cleaned_transactions.csv"

    if not path.exists():
        raise HTTPException(
            status_code=404, detail=f"Export file {filename} has not been generated yet."
        )
    return FileResponse(path=str(path), media_type="text/csv", filename=filename)
