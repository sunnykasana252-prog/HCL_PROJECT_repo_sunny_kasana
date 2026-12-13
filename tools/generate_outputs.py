"""Generate every real output report/chart from the executed pipeline.

Run from project root:   python tools/generate_outputs.py
All numbers come from the live pipeline (no hard-coded results).
"""
from __future__ import annotations
import json, sys, time, platform, shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.services.pipeline import pipeline_state
from app.services.analytics import get_sql_analytics_bundle

OUT = ROOT / "reports" / "outputs"
CH = ROOT / "reports" / "charts"
OUT.mkdir(parents=True, exist_ok=True); CH.mkdir(parents=True, exist_ok=True)
(ROOT / "powerbi" / "datasets").mkdir(parents=True, exist_ok=True)


def main() -> None:
    t0 = time.time()
    log = [f"Run started {datetime.now().isoformat(timespec='seconds')} | Python {platform.python_version()} | {platform.system()}"]
    summary, quality = pipeline_state.load_demo_dataset()
    df = pipeline_state.processed_df.copy()
    meta = pipeline_state.active_metadata
    m = summary.metrics
    log.append(f"Pipeline OK in {time.time()-t0:.1f}s: raw={quality.rows_before_cleaning} clean={quality.rows_after_cleaning} status={quality.status}")

    # 1-2 full results + flagged
    res_cols = ["transaction_id","tx_timestamp_iso","tx_day","tx_hour","tx_minute","Amount","fraud_label","fraud_flag",
                "risk_score","risk_level","rule_high_amount","rule_velocity","rule_midnight","rule_duplicate","rule_outlier",
                "velocity_tx_count","outlier_score","triggered_rules_text","explanation_summary"]
    df[res_cols].to_csv(OUT / "fraud_detection_results.csv", index=False)
    df[df.fraud_flag == 1][res_cols].sort_values("risk_score", ascending=False).to_csv(OUT / "flagged_transactions.csv", index=False)

    # 3 rule performance (computed from the dataframe, cross-checked with SQL view below)
    rules = {"High Value Transaction":"rule_high_amount","Velocity Anomaly":"rule_velocity","Midnight / Unusual Time":"rule_midnight",
             "Duplicate / Suspicious":"rule_duplicate","Statistical Outlier":"rule_outlier"}
    fraud_total = int((df.fraud_label == 1).sum())
    rows = []
    for name, col in rules.items():
        t = df[df[col] == 1]
        tp = int((t.fraud_label == 1).sum()); trig = len(t)
        rows.append({"rule": name, "weight": meta["weights"][{"rule_high_amount":"high_amount","rule_velocity":"velocity","rule_midnight":"midnight","rule_duplicate":"duplicate","rule_outlier":"outlier"}[col]],
                     "triggers": trig, "true_positives": tp, "false_positives": trig - tp,
                     "precision_pct": round(tp/trig*100, 2) if trig else 0.0,
                     "recall_pct": round(tp/fraud_total*100, 2) if fraud_total else 0.0})
    rp = pd.DataFrame(rows); rp.to_csv(OUT / "fraud_rule_performance.csv", index=False)

    # 4 risk distribution
    rd = df.groupby("risk_level").agg(transactions=("transaction_id","count"), actual_fraud=("fraud_label","sum"), flagged=("fraud_flag","sum")).reindex(["Low","Medium","High","Critical"]).fillna(0).astype(int)
    rd["fraud_rate_pct"] = (rd.actual_fraud / rd.transactions.replace(0, np.nan) * 100).round(3)
    rd.reset_index().to_csv(OUT / "risk_distribution.csv", index=False)

    # 5 confusion matrix
    cm = pd.DataFrame({"Predicted Not Flagged":[m.true_negatives, m.false_negatives], "Predicted Flagged":[m.false_positives, m.true_positives]}, index=["Actual Legitimate","Actual Fraud"])
    cm.to_csv(OUT / "confusion_matrix.csv")

    # independent re-computation of metrics (validation)
    tp = int(((df.fraud_flag==1)&(df.fraud_label==1)).sum()); fp = int(((df.fraud_flag==1)&(df.fraud_label==0)).sum())
    fn = int(((df.fraud_flag==0)&(df.fraud_label==1)).sum()); tn = int(((df.fraud_flag==0)&(df.fraud_label==0)).sum())
    prec = tp/(tp+fp); rec = tp/(tp+fn); f1 = 2*prec*rec/(prec+rec)
    assert (tp,fp,fn,tn) == (m.true_positives,m.false_positives,m.false_negatives,m.true_negatives), "confusion mismatch"
    assert abs(prec*100 - m.precision) < 0.01 and abs(rec*100 - m.recall) < 0.01 and abs(f1*100 - m.f1_score) < 0.01
    log.append("Independent metric recomputation matches evaluation module (TP/FP/FN/TN, precision, recall, F1)")

    # 6 KPI summary
    kpi = {
        "total_transactions": summary.total_transactions, "labelled_fraud": summary.fraud_transactions,
        "legitimate": summary.legitimate_transactions, "fraud_rate_pct": summary.fraud_rate_pct,
        "flagged_transactions": summary.flagged_transactions, "flagged_rate_pct": summary.flagged_rate_pct,
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "precision_pct": round(prec*100,2), "recall_pct": round(rec*100,2), "f1_pct": round(f1*100,2),
        "specificity_pct": m.specificity, "accuracy_pct": m.accuracy, "false_positive_rate_pct": m.false_positive_rate,
        "precision_lift_vs_base_rate_x": round(prec*100/summary.fraud_rate_pct, 1),
        "naive_all_legitimate_accuracy_pct": round(summary.legitimate_transactions/summary.total_transactions*100, 2),
        "total_amount": round(float(df.Amount.sum()),2), "fraud_amount": round(float(df.loc[df.fraud_label==1,"Amount"].sum()),2),
        "fraud_amount_caught": round(float(df.loc[(df.fraud_label==1)&(df.fraud_flag==1),"Amount"].sum()),2),
        "flag_threshold_score": meta["flag_threshold_score"], "high_amount_threshold": meta["high_amount_threshold"],
        "weights": meta["weights"], "risk_thresholds": meta["risk_thresholds"],
        "high_risk": summary.high_risk_transactions, "critical_risk": summary.critical_risk_transactions,
        "near_duplicate_suspects": summary.duplicate_suspect_count, "outlier_rule_triggers": summary.outlier_count,
    }
    (OUT / "kpi_summary.json").write_text(json.dumps(kpi, indent=2))

    # 7 hourly / daily / amount
    hr = df.groupby("tx_hour").agg(transactions=("transaction_id","count"), fraud=("fraud_label","sum"), flagged=("fraud_flag","sum"), avg_risk=("risk_score","mean")).reset_index()
    hr["fraud_rate_pct"] = (hr.fraud/hr.transactions*100).round(3); hr["avg_risk"] = hr.avg_risk.round(2)
    hr.to_csv(OUT / "hourly_fraud_analysis.csv", index=False)
    dy = df.groupby("tx_day").agg(transactions=("transaction_id","count"), fraud=("fraud_label","sum"), flagged=("fraud_flag","sum")).reset_index()
    dy["fraud_rate_pct"] = (dy.fraud/dy.transactions*100).round(3); dy.to_csv(OUT / "daily_fraud_analysis.csv", index=False)
    order = ["Micro (<$10)","Small ($10-$49.99)","Medium ($50-$199.99)","Elevated ($200-$499.99)","High ($500+)"]
    am = df.groupby("amount_tier").agg(transactions=("transaction_id","count"), fraud=("fraud_label","sum"), flagged=("fraud_flag","sum"), avg_amount=("Amount","mean"), max_amount=("Amount","max")).reindex(order).reset_index()
    am["fraud_rate_pct"] = (am.fraud/am.transactions*100).round(3); am.round(2).to_csv(OUT / "amount_outlier_analysis.csv", index=False)

    # midnight analysis
    mid = df.groupby("is_midnight").agg(transactions=("transaction_id","count"), fraud=("fraud_label","sum"), flagged=("fraud_flag","sum")).reset_index()
    mid["fraud_rate_pct"] = (mid.fraud/mid.transactions*100).round(3)
    mid["segment"] = mid.is_midnight.map({1:"Midnight window 00:00-05:59", 0:"Other hours"})
    mid.to_csv(OUT / "midnight_analysis.csv", index=False)
    bnd = df[df.is_midnight_boundary == 1]
    boundary = {"boundary_rows": int(len(bnd)), "boundary_fraud": int(bnd.fraud_label.sum())}

    # 13 SQL outputs (live SQL against SQLite mirror)
    sql = get_sql_analytics_bundle()
    sql_dir = OUT / "sql_query_outputs"; sql_dir.mkdir(exist_ok=True)
    for key, val in sql.items():
        if isinstance(val, list):
            pd.DataFrame(val).to_csv(sql_dir / f"{key}.csv", index=False)
    (sql_dir / "fraud_summary_view.json").write_text(json.dumps(sql["fraud_summary_view"], indent=2, default=str))
    # SQL vs Python reconciliation
    sql_rules = {r["rule_name"]: r for r in sql["rule_trigger_counts"]}
    recon = []
    for _, r in rp.iterrows():
        s = sql_rules.get(r["rule"])
        recon.append({"rule": r["rule"], "python_triggers": int(r.triggers), "sql_triggers": int(s["total_triggers"]) if s else None,
                      "match": bool(s and int(s["total_triggers"]) == int(r.triggers) and int(s["true_positives"]) == int(r.true_positives))})
    pd.DataFrame(recon).to_csv(OUT / "sql_python_reconciliation.csv", index=False)
    sfs = sql["fraud_summary_view"]
    log.append(f"SQL view reconciliation: rules matched = {sum(x['match'] for x in recon)}/{len(recon)}; SQL summary total={sfs.get('total_transactions')} vs Python {len(df)}")

    # 14 Power BI dataset copy. The root export is authoritative; keep this
    # documented dashboard copy byte-for-byte synchronized on every refresh.
    shutil.copyfile(ROOT / "powerbi" / "powerbi_export.csv", ROOT / "powerbi" / "datasets" / "powerbi_export.csv")

    # data quality copy
    (OUT / "data_quality_summary.json").write_text(json.dumps(quality.model_dump(), indent=2))

    # charts
    plt.rcParams.update({"figure.dpi":150, "font.size":10})
    fig, ax = plt.subplots(figsize=(5.2,4.2))
    cmv = cm.values; ax.imshow(cmv, cmap="Blues")
    for i in range(2):
        for j in range(2): ax.text(j, i, f"{cmv[i,j]:,}", ha="center", va="center", color="white" if cmv[i,j] > cmv.max()/2 else "black", fontsize=13, fontweight="bold")
    ax.set_xticks([0,1], ["Not Flagged","Flagged"]); ax.set_yticks([0,1], ["Legitimate","Fraud"]); ax.set_xlabel("Predicted"); ax.set_ylabel("Actual"); ax.set_title("Confusion Matrix (flag threshold = %d)" % meta["flag_threshold_score"])
    fig.tight_layout(); fig.savefig(CH / "confusion_matrix.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5,3.8)); w=0.38; x=np.arange(len(rp))
    ax.bar(x-w/2, rp.true_positives, w, label="True positives", color="#2a9d8f"); ax.bar(x+w/2, rp.false_positives, w, label="False positives", color="#e76f51")
    ax.set_yscale("log"); ax.set_xticks(x, [r.replace(" / ","/\n").replace(" ","\n",1) for r in rp.rule], fontsize=8); ax.set_ylabel("Transactions (log scale)"); ax.set_title("Rule-wise True vs False Positives"); ax.legend()
    fig.tight_layout(); fig.savefig(CH / "rule_performance.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6,3.8)); colors=["#8ecae6","#ffb703","#fb8500","#d00000"]
    ax.bar(rd.index, rd.transactions, color=colors); ax.set_yscale("log"); ax.set_ylabel("Transactions (log scale)"); ax.set_title("Risk Level Distribution")
    for i,(k,v) in enumerate(rd.transactions.items()): ax.text(i, v, f"{v:,}\n(fraud {rd.actual_fraud[k]})", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(top=rd.transactions.max()*8); fig.tight_layout(); fig.savefig(CH / "risk_distribution.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7,3.8)); ax.bar(hr.tx_hour, hr.fraud, color="#d62828", label="Labelled fraud"); ax.set_xlabel("Hour of day (relative to dataset start)"); ax.set_ylabel("Fraud count")
    ax2 = ax.twinx(); ax2.plot(hr.tx_hour, hr.fraud_rate_pct, color="#003049", marker="o", ms=3, label="Fraud rate %"); ax2.set_ylabel("Fraud rate %")
    ax.axvspan(-0.5, 5.5, color="#ffd166", alpha=0.3); ax.set_title("Hourly Fraud (shaded = midnight window 00-05)"); fig.tight_layout(); fig.savefig(CH / "hourly_fraud.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6,3.6)); ax.hist(df.risk_score, bins=[0,15,20,25,35,40,45,60,75,100,140], color="#457b9d", edgecolor="white"); ax.set_yscale("log"); ax.set_xlabel("Risk score"); ax.set_ylabel("Transactions (log)"); ax.set_title("Risk Score Distribution"); fig.tight_layout(); fig.savefig(CH / "risk_score_histogram.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.5,3.6)); ax.bar(["Labelled fraud","Flagged","True positives"], [kpi["labelled_fraud"], kpi["flagged_transactions"], kpi["TP"]], color=["#d62828","#f77f00","#2a9d8f"]); ax.set_yscale("log"); ax.set_title("Flagged vs Labelled Fraud")
    for i,v in enumerate([kpi["labelled_fraud"], kpi["flagged_transactions"], kpi["TP"]]): ax.text(i, v, f"{v:,}", ha="center", va="bottom")
    fig.tight_layout(); fig.savefig(CH / "flagged_vs_labelled.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6,3.6)); ax.bar(am.amount_tier.str.replace(" (","\n(", regex=False), am.fraud_rate_pct, color="#6a4c93"); ax.set_ylabel("Fraud rate %"); ax.set_title("Fraud Rate by Amount Tier"); plt.xticks(fontsize=7); fig.tight_layout(); fig.savefig(CH / "amount_tier_fraud_rate.png"); plt.close(fig)

    log.append(f"Generated reports in {OUT.relative_to(ROOT)} and charts in {CH.relative_to(ROOT)}; total runtime {time.time()-t0:.1f}s")
    (OUT / "execution_log.txt").write_text("\n".join(log) + "\n" + json.dumps({"midnight_boundary": boundary}, indent=2))
    print("\n".join(log)); print(json.dumps(kpi, indent=1)[:1800])


if __name__ == "__main__":
    main()
