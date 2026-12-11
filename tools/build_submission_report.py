"""Build a submission-ready report from project outputs and requirement evidence."""
import json
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
GITHUB_URL = "https://github.com/sunnykasana252-prog/HCL_PROJECT_repo_sunny_kasana.git"
O = ROOT / "reports" / "outputs"; CH = ROOT / "reports" / "charts"
k = json.loads((O / "kpi_summary.json").read_text()); q = json.loads((O / "data_quality_summary.json").read_text())
meta = json.loads((O / "_doc_meta.json").read_text()); trace = json.loads((O / "_trace_rows.json").read_text())
for trace_row in trace:
    if trace_row[0].lower() == "github repository":
        trace_row[2] = f"Link supplied by student: {GITHUB_URL}; repository content and access were not independently checked."
        trace_row[3] = "LINK PROVIDED"
        trace_row[4] = "Confirm visibility and final project contents."
rp = pd.read_csv(O / "fraud_rule_performance.csv"); rd = pd.read_csv(O / "risk_distribution.csv"); mid = pd.read_csv(O / "midnight_analysis.csv")
am = pd.read_csv(O / "amount_outlier_analysis.csv"); hr = pd.read_csv(O / "hourly_fraud_analysis.csv")
rec = pd.read_csv(O / "sql_python_reconciliation.csv")

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections: s.left_margin = s.right_margin = Inches(1.1); s.top_margin = s.bottom_margin = Inches(1)
for name, size in [("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12)]:
    h = doc.styles[name]; h.font.name = "Times New Roman"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = RGBColor(0x1d, 0x35, 0x57)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

def fld(par, code):
    r = par.add_run(); a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._r.append(a)
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = code; r._r.append(i)
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "end"); r._r.append(b)

def P(text, bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.15
    return p
def B(items):
    for t in items: doc.add_paragraph(t, style="List Bullet")
def add_hyperlink(paragraph, text, url):
    rel_id = paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink"); link.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r"); props = OxmlElement("w:rPr")
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0563C1"); props.append(color)
    underline = OxmlElement("w:u"); underline.set(qn("w:val"), "single"); props.append(underline)
    run.append(props)
    node = OxmlElement("w:t"); node.text = text; run.append(node)
    link.append(run); paragraph._p.append(link)
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), color); tcPr.append(sh)
def T(header, rows, widths=None, size=9):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1D3557")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; p = cells[i].paragraphs[0]
            if isinstance(v, str) and v.startswith("https://"):
                add_hyperlink(p, v, v)
            else:
                r = p.add_run(str(v)); r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    doc.add_paragraph()
def IMG(path, w=5.6, cap=None):
    doc.add_picture(str(path), width=Inches(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap: P(cap, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
def H(t, l=1): doc.add_heading(t, level=l)
def CODE(t):
    p = doc.add_paragraph(); r = p.add_run(t); r.font.name = "Courier New"; r.font.size = Pt(8.5); p.paragraph_format.left_indent = Inches(0.3)

# ---------------- cover
for _ in range(2): doc.add_paragraph()
P("HCL CAREER TRAINING PROGRAM", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
P("PROJECT REPORT", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
doc.add_paragraph()
P("Credit Card Transaction and Fraud Pattern Analysis System", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=22)
P("Domain: Banking and Finance  |  Project No. 7", align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
doc.add_paragraph()
T(["Detail", "Value"], [("Student Name", "Sunny Kasana"), ("Roll Number", "2500320101200"), ("Branch", "B.Tech Computer Science and Engineering"), ("Section", "CSE-36"),
    ("College", "ABES Engineering College, Ghaziabad"), ("Program", "HCL Career Training Program"),
    ("Prepared", "December 2026"), ("GitHub Repository", GITHUB_URL)], widths=[2, 4], size=11)
doc.add_page_break()
H("Student Details"); T(["Field", "Value"], [("Name", "Sunny Kasana"), ("Roll No.", "2500320101200"), ("Branch / Section", "B.Tech CSE / CSE-36"), ("College", "ABES Engineering College, Ghaziabad"), ("Project", "No. 7 - Credit Card Transaction and Fraud Pattern Analysis System")], widths=[2, 4], size=11)
H("Declaration")
P("Student declaration: I have reviewed this report and confirm that it accurately describes the project, its sources, results, and remaining work. I will sign only after checking the final submission.")
P("Signature: ____________________        Date: ____________")
H("Acknowledgement")
P("I thank HCL for the career training programme and its project guidelines, the faculty of ABES Engineering College, Ghaziabad for their guidance, and the Machine Learning Group of Universite Libre de Bruxelles (ULB) for making the credit-card fraud dataset public.")
doc.add_page_break()
H("Table of Contents")
TOC = ["Abstract","Introduction","Problem Statement","Objectives","Project Scope","Existing System","Proposed System","Tools and Technologies","Dataset Description and Source","System Architecture","Workflow Diagram","Data Preprocessing","Data-Quality Analysis","Feature Engineering","Fraud Detection Algorithms and Rules","Risk-Scoring Methodology","Database Design","ER / Star-Schema Diagram","SQL Implementation","Python Implementation","API Documentation","Power BI Dashboard","KPI Definitions and Formulas","Actual Execution Outputs","Confusion Matrix","Precision, Recall and F1-Score","Fraud Rule Performance","Risk Distribution","Business Insights","Testing and Validation","HCL Assignment Submission Checklist","Limitations","Future Enhancements","Conclusion","References","Appendices"]
for i, t in enumerate(TOC, 1): P(f"{i}. {t}", size=11)
doc.add_page_break()
fp = doc.sections[0].footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; fp.add_run("Sunny Kasana | 2500320101200 | Credit Card Fraud Analysis | Page "); fld(fp, "PAGE")

# ---------------- body
n = [0]
def S(title): n[0] += 1; H(f"{n[0]}. {title}")
S("Abstract")
P(f"This project analyses credit-card transactions with five explainable fraud rules. A 10% stratified ULB dataset sample ({q['rows_before_cleaning']:,} rows and {q['fraud_rows']} labelled frauds) is cleaned to {q['rows_after_cleaning']:,} rows and scored with a weighted risk system. At threshold {k['flag_threshold_score']:.0f}, it flags {k['flagged_transactions']:,} transactions and captures {k['TP']} of {k['labelled_fraud']} fraud cases (recall {k['recall_pct']}%, precision {k['precision_pct']}%, F1 {k['f1_pct']}%). The project includes a Python pipeline, SQLite-backed SQL analysis, Oracle-compatible scripts, API, reports, and Power BI preparation files. The saved test record reports {meta['tests']}. A Power BI .pbix, Oracle execution, and demo video are not included; repository publication is not verified.")
S("Introduction")
P("Card-not-present and card-present fraud cause significant losses for banks. Fraud is rare, so detection systems must find a handful of malicious transactions among hundreds of thousands of legitimate ones while keeping false alerts manageable. This project demonstrates a transparent, rule-based approach whose every alert can be explained to an analyst or auditor.")
S("Problem Statement")
P("Given a labelled credit-card transaction dataset with extreme class imbalance, build a Python and SQL based analytical system that cleans the data, flags suspicious transactions using at least three rules, handles duplicate transactions and midnight-boundary cases, compares flagged counts with labelled fraud using precision and recall, and presents the results in a Power BI dashboard.")
S("Objectives")
B(["Clean and validate the transaction data and report its quality.", "Implement more than three explainable fraud rules and a composite risk score.", "Compare flagged transactions with labelled fraud (confusion matrix, precision, recall, F1).", "Handle class imbalance, duplicates and midnight edge cases correctly.", "Design a star schema and Oracle-compatible SQL with window functions for velocity checks.", "Provide an API, tests, documentation and a Power BI specification."])
S("Project Scope")
P("In scope: data cleaning, feature engineering, rule engine, evaluation, relational model and SQL, API, tests, documentation, Power BI dataset and specification. Out of scope: machine-learning models, real-time streaming, and a built .pbix file (not possible without Power BI Desktop).")
S("Existing System")
P("Traditional fraud screening relies on fixed manual thresholds (for example, 'amount above X') and accuracy-oriented reports. With a fraud rate of %.4f%%, an all-legitimate decision is %.2f%% accurate, so accuracy hides failure; such systems also give no reason for an alert." % (k['fraud_rate_pct'], k['naive_all_legitimate_accuracy_pct']))
S("Proposed System")
P("A configurable multi-rule engine with weights, a bounded risk score and risk bands, plus text explanations for each alert, evaluated with imbalance-aware metrics and mirrored in SQL views so that Python and SQL results can be reconciled.")
S("Tools and Technologies")
T(["Area", "Technology"], [("Language", "Python 3.12"), ("Data", "pandas, NumPy"), ("API", "FastAPI, Uvicorn, Pydantic"), ("Database", "SQLite mirror via SQLAlchemy; Oracle 19c+ scripts"), ("Charts", "Matplotlib"), ("Testing", "pytest, httpx TestClient"), ("Notebook", "Jupyter"), ("BI", "Power BI Desktop (specification only)")], widths=[1.8, 4.2], size=11)
S("Dataset Description and Source")
P(f"Source: ULB Machine Learning Group, 'Credit Card Fraud Detection' (Kaggle, mlg-ulb/creditcardfraud): 284,807 transactions over two days with 492 frauds. This project uses a reproducible 10% stratified, chronologically ordered sample (seed 42): {q['rows_before_cleaning']:,} rows and 31 columns (Time, V1-V28 PCA features, Amount, Class). The dataset contains no cardholder or merchant identifier; PCA features are anonymised. Because of this, a behavioural-cohort key derived from amount band and PCA sign pattern is used as a proxy for a card in the velocity and duplicate rules.")
S("System Architecture")
P("Layers: (1) data layer (raw/processed CSV), (2) processing layer (cleaning, features, rules, evaluation), (3) storage layer (star schema and views), (4) service layer (FastAPI), (5) presentation layer (notebook, charts, Power BI).")
S("Workflow Diagram")
P("Raw CSV -> Validation and cleaning -> Feature engineering -> Five fraud rules -> Weighted risk score and band -> Flag decision (score >= 40) -> Evaluation against labels -> Load star schema -> SQL views and window queries -> CSV/JSON exports, API, Power BI.", italic=True)
S("Data Preprocessing")
P(f"Eight checks are applied: schema validation, exact-duplicate removal, numeric coercion, timestamp validity, negative-amount removal, label validity, median imputation of PCA nulls, and retention of $0.00 verification events. Result: {q['duplicate_rows']} duplicates removed, no other defects.")
S("Data-Quality Analysis")
T(["Check", "Result", "Detail"], [(c["check"], c["result"], c["detail"]) for c in q["checks"]], widths=[2.0, 0.9, 3.4], size=9)
P("Status is WARNING only because 10 exact duplicate rows were found and removed. The IQR amount outliers are kept because high legitimate spend is valid behaviour and may carry fraud signal.")
S("Feature Engineering")
P("Derived features: tx_day, tx_hour and tx_minute (integer arithmetic on whole seconds so that 23:59:59 to 00:00:00 never rolls incorrectly), time_bucket, is_midnight (hours 0-5), is_midnight_boundary, amount_tier (five bands), time_id and velocity_group_key. Note: Time in the source is relative to the first transaction; the project anchors it at 00:00 on 2023-09-01. Therefore 'midnight' refers to the dataset clock and is an assumption rather than verified local time.")
S("Fraud Detection Algorithms and Rules")
T(["Rule", "Weight", "Logic"], [("High Value", 20, f"Amount >= max(P95, Q3+3xIQR) = ${k['high_amount_threshold']}"), ("Velocity", 25, ">= 4 cohort transactions in a 300 s window"), ("Midnight", 15, "Hour 00:00-05:59"), ("Duplicate / near-duplicate", 20, "Same amount and cohort within 120 s (exact duplicates are removed earlier)"), ("Statistical Outlier", 40, ">= 4 PCA components outside 1.5xIQR fences and robust MAD-based z-score >= 4.2")], widths=[1.8, 0.8, 3.7], size=10)
S("Risk-Scoring Methodology")
P("Risk score = sum of weights of triggered rules. Bands: Low < 25, Medium 25-44.99, High 45-74.99, Critical >= 75. A transaction is flagged when score >= 40. Because the outlier rule carries weight 40, it alone is enough to raise a flag, and the other rules only add to the score or combine to reach 40 (for example velocity 25 + duplicate 20 = 45).")
S("Database Design")
P("Star schema with fact table FACT_TRANSACTIONS and dimensions DIM_TIME, DIM_RISK_PROFILE and DIM_INGESTION_BATCH. Each fact row references one row in each dimension (1:N).")
T(["Table", "PK", "Role"], [("FACT_TRANSACTIONS", "transaction_id", "22 columns: amount, labels, rule flags, score, explanation"), ("DIM_TIME", "time_id", "Minute-level time and midnight flags"), ("DIM_RISK_PROFILE", "risk_profile_id", "Risk bands and actions"), ("DIM_INGESTION_BATCH", "batch_id", "Run audit and quality metrics")], widths=[2.0, 1.5, 2.8], size=10)
S("ER / Star-Schema Diagram")
IMG(ROOT / "schema" / "er_diagram.png", 6.0, "Figure 1: Star schema generated from database/01_create_tables.sql")
S("SQL Implementation")
P("Scripts 01-06 define the Oracle DDL, constraints, seed data, analytical queries, views and validation. The velocity check uses a RANGE window over seconds:")
CODE("COUNT(*) OVER (PARTITION BY velocity_group_key\n    ORDER BY tx_time_seconds\n    RANGE BETWEEN 300 PRECEDING AND CURRENT ROW) AS rolling_5min_tx_count")
P("LAG computes time since the previous cohort transaction; ROW_NUMBER with LAG finds near-duplicates; RANK and DENSE_RANK order suspicious transactions. Execution status: all 9 statements of 04_analysis_queries.sql ran successfully on the SQLite mirror (FETCH FIRST was mechanically translated to LIMIT). The Oracle scripts themselves were not executed because no Oracle instance was available. SQL and Python rule counts reconcile for all five rules:")
T(["Rule", "Python triggers", "SQL triggers", "Match"], [(r.rule, r.python_triggers, r.sql_triggers, r.match) for r in rec.itertuples()], size=10)
S("Python Implementation")
P("Modules (backend/app/services): data_cleaning.py, feature_engineering.py, fraud_rules.py, evaluation.py, analytics.py, pipeline.py; database.py handles persistence. Configuration lives in config/dataset_config.json so that thresholds and weights are defined once. tools/generate_outputs.py produces every report in this document and independently recomputes the confusion matrix and metrics as a check.")
S("API Documentation")
T(["Endpoint", "Purpose"], [("GET /api/health", "Service status"), ("POST /api/upload", "Upload and process a CSV"), ("POST /api/process", "Re-run with tuned parameters"), ("GET /api/transactions", "Paginated transactions (page, page_size)"), ("GET /api/transactions/{id}", "One transaction; 404 if unknown"), ("GET /api/summary, /api/metrics, /api/data-quality", "KPIs, confusion metrics, quality"), ("GET /api/analysis, /api/fraud-patterns, /api/rule-performance, /api/rules", "Pattern and rule analytics"), ("GET /api/sql-analytics", "Live SQL views and window queries"), ("GET /api/export", "CSV export")], widths=[3.0, 3.3], size=10)
P("The saved automated test record includes API health, endpoint, upload, and SQL-view checks. These are recorded test results; this report does not claim a separate manual browser review of every endpoint.")
S("Power BI Dashboard")
P("STATUS: the .pbix file has not been created, because Power BI Desktop was not available in the build environment. Delivered instead: the import dataset (powerbi/datasets/powerbi_export.csv, 28,471 rows), DAX measures (powerbi/DAX_Measures.md) and a page-by-page specification (powerbi/dashboard/DASHBOARD_BUILD_SPEC.md) covering six pages: Executive Overview, Fraud Analysis, Risk Analysis, Rule Performance, Time Analysis and Transaction Details, with slicers and drill-downs. The charts shown in this report are Matplotlib outputs, not Power BI screenshots.")
S("KPI Definitions and Formulas")
T(["KPI", "Formula", "Actual"], [("Fraud rate", "fraud / total", f"{k['fraud_rate_pct']}%"), ("Flagged rate", "flagged / total", f"{k['flagged_rate_pct']}%"), ("Precision", "TP / (TP+FP)", f"{k['precision_pct']}%"), ("Recall", "TP / (TP+FN)", f"{k['recall_pct']}%"), ("F1", "2TP / (2TP+FP+FN)", f"{k['f1_pct']}%"), ("Specificity", "TN / (TN+FP)", f"{k['specificity_pct']}%"), ("False-positive rate", "FP / (FP+TN)", f"{k['false_positive_rate_pct']}%"), ("Accuracy", "(TP+TN) / total", f"{k['accuracy_pct']}%")], widths=[2, 2, 2], size=10)
S("Actual Execution Outputs")
P(f"Pipeline run: {q['rows_before_cleaning']:,} raw rows -> {q['rows_after_cleaning']:,} clean rows; {k['labelled_fraud']} labelled frauds; {k['flagged_transactions']:,} flagged ({k['flagged_rate_pct']}%); high-risk {k['high_risk']}, critical {k['critical_risk']}. Total amount ${k['total_amount']:,.2f}; fraud amount ${k['fraud_amount']:,.2f}, of which ${k['fraud_amount_caught']:,.2f} was in flagged transactions.")
IMG(CH / "flagged_vs_labelled.png", 4.4, "Figure 2: Flagged transactions versus labelled fraud (log scale)")
S("Confusion Matrix")
T(["", "Predicted not flagged", "Predicted flagged"], [("Actual legitimate", f"{k['TN']:,} (TN)", f"{k['FP']:,} (FP)"), ("Actual fraud", f"{k['FN']} (FN)", f"{k['TP']} (TP)")], widths=[1.8, 2.2, 2.2], size=11)
IMG(CH / "confusion_matrix.png", 3.9, "Figure 3: Confusion matrix")
S("Precision, Recall and F1-Score")
P(f"Precision {k['precision_pct']}% means about one in {round(k['flagged_transactions']/k['TP'])} alerts is genuine fraud; this is {k['precision_lift_vs_base_rate_x']} times better than the {k['fraud_rate_pct']}% base rate but still produces roughly {round(k['FP']/k['TP'])} false alerts per true fraud. Recall {k['recall_pct']}% means {k['TP']} of {k['labelled_fraud']} frauds were caught. F1 is {k['f1_pct']}% (62/1275, computed from raw counts). Accuracy ({k['accuracy_pct']}%) is not meaningful here because a model that flags nothing would score {k['naive_all_legitimate_accuracy_pct']}%.")
S("Fraud Rule Performance")
T(["Rule", "Weight", "Triggers", "TP", "FP", "Precision %", "Recall %"], [tuple(r) for r in rp.itertuples(index=False)], size=9)
IMG(CH / "rule_performance.png", 5.4, "Figure 4: True vs false positives per rule")
P("Interpretation: the Statistical Outlier rule is the only strongly informative rule (precision 4.98%, recall 63.27%) and accounts for all true positives of the final flag set. Velocity and High Value have precision below or near the base rate, so they currently add alerts without adding proportional fraud capture. These weaknesses are reported honestly; they suggest re-tuning or replacing the cohort proxy once real card identifiers are available.")
S("Risk Distribution")
T(["Risk level", "Transactions", "Actual fraud", "Flagged", "Fraud rate %"], [tuple(r) for r in rd.itertuples(index=False)], size=10)
IMG(CH / "risk_distribution.png", 4.6, "Figure 5: Risk level distribution (log scale)")
IMG(CH / "risk_score_histogram.png", 4.6, "Figure 6: Risk score histogram")
S("Business Insights")
mr = mid.loc[mid.is_midnight == 1, "fraud_rate_pct"].iloc[0]; orr = mid.loc[mid.is_midnight == 0, "fraud_rate_pct"].iloc[0]
B([f"Fraud rate increases with risk band, from {rd.fraud_rate_pct.iloc[0]}% (Low) to {rd.fraud_rate_pct.iloc[3]}% (Critical, only {int(rd.transactions.iloc[3])} rows).", f"Hours 00-05 show {mr}% fraud against {orr}% for other hours, about {mr/orr:.1f} times higher (only {int(mid.loc[mid.is_midnight==1,'fraud'].iloc[0])} frauds, so indicative).", "Fraud is not concentrated in large amounts: the $500+ tier contains no frauds; Micro and Elevated tiers have the highest rates.", "Recommendation: prioritise analyst review by risk score and outlier score; remove or retune low-precision rules; collect card IDs to make velocity meaningful."])
IMG(CH / "hourly_fraud.png", 5.4, "Figure 7: Hourly fraud counts and rate")
IMG(CH / "amount_tier_fraud_rate.png", 4.6, "Figure 8: Fraud rate by amount tier")
S("Testing and Validation")
P(f"The saved test record reports: {meta['tests']}. It lists checks for cleaning, evaluation formulas, fraud rules, API endpoints, SQL integrity and cross-layer consistency. The pipeline was also run for this submission review; its main totals match the saved project summary. The test record is retained in reports/outputs/pytest_results.txt.")
T(["Defect found and fixed", "File"], [(c[0], c[1]) for c in meta["changes"]], widths=[4.2, 2.1], size=9)
S("HCL Assignment Submission Checklist")
P("This checklist follows the supplied Project 7 requirement row. PASS means the project files contain the item. PARTIAL means supporting files exist but the stated execution or finished artifact is missing. PENDING means the item still needs to be supplied or confirmed.")
checklist = [
    ("Python outlier and rule-based flags; at least three rules", "Five rules in backend/app/services/fraud_rules.py; per-rule results included", "PASS"),
    ("Compare flagged transactions with labelled fraud; report precision and recall", "28,471 clean rows; 1,226 alerts; TP=31; precision=2.53%; recall=63.27%", "PASS"),
    ("Handle imbalanced classes, duplicates, and midnight edge cases", "0.1721% fraud rate; 10 exact duplicates removed; boundary logic and test are documented", "PASS"),
    ("SQL window functions for velocity checks", "Queries included; SQLite mirror run; Oracle execution remains", "PARTIAL"),
    ("Power BI flagged-transaction view", "View definition included in the SQL scripts; Oracle execution remains", "PARTIAL"),
    ("Problem statement, KPI definitions, ER/star-schema diagram", "Included under reports, schema, and documentation", "PASS"),
    ("Python cleaning script and notebook", "Included under backend/app/services and notebooks", "PASS"),
    ("Oracle SQL DDL, load, queries, and views", "Scripts and SQL*Loader files included; execution on Oracle remains to be done", "PARTIAL"),
    ("Power BI dashboard (.pbix) with slicers and drill-down", "CSV export, DAX measures, and build specification included; .pbix not present", "PENDING"),
    ("Data-quality report and insights summary", "Included under reports/documentation and reports/outputs", "PASS"),
    ("README", "Project README.md included", "PASS"),
    ("GitHub repository", f"Link supplied and included on the cover: {GITHUB_URL}. Repository contents and access not independently checked.", "LINK PROVIDED"),
    ("Demo video", "A video script/checklist is documented; no finished video was found in the project", "PENDING"),
]
T(["Requirement", "Evidence / status detail", "Status"], checklist, widths=[1.9, 3.55, 0.65], size=8)
P("Before handing in the package, finish the pending Power BI dashboard and demo video, confirm the supplied repository is accessible and contains the final project, and run the Oracle scripts if an Oracle database is available. If the instructor accepts a Power BI build guide instead of a .pbix, ask for that exception and label the dashboard item accordingly.")
S("Limitations")
B(meta["limits"])
S("Future Enhancements")
B(["Build and publish the .pbix dashboard in Power BI Desktop.", "Run and validate the Oracle scripts and SQL*Loader on Oracle 19c+.", "Use a train/validation/test split to tune rule weights and the flag threshold.", "Add supervised models (for example gradient boosting) as a comparison to the rule engine.", "Use real card and merchant identifiers for true velocity checks.", "Stream scoring for near-real-time alerting."])
S("Conclusion")
P(f"The project provides a working Python fraud-analysis pipeline with five explainable rules, a SQL-backed SQLite mirror, Oracle-compatible scripts, a FastAPI service, and supporting reports. On the demo sample it catches {k['recall_pct']}% of labelled fraud at {k['precision_pct']}% precision; the alert rate is useful for demonstrating recall but includes many false positives. The submission checklist identifies unfinished or unverified items: the Power BI .pbix, Oracle execution, confirmation that the supplied GitHub repository is accessible and complete, and a finished demo video.")
S("References")
B(["Dal Pozzolo, A., et al. (2015). Calibrating Probability with Undersampling for Unbalanced Classification. IEEE SSCI.", "Machine Learning Group ULB. Credit Card Fraud Detection dataset. Kaggle: mlg-ulb/creditcardfraud.", "Oracle Database SQL Language Reference: Analytic Functions (19c).", "FastAPI documentation, pandas documentation, scikit-learn documentation on precision, recall and F1.", "Microsoft Learn: Power BI Desktop and DAX reference."])
S("Appendices")
H("Appendix A - Requirement Traceability Matrix", 2)
T(["Requirement", "File", "Status", "Remaining"], [(r[0], r[1], r[3], r[4]) for r in trace], widths=[2.0, 2.3, 0.8, 1.4], size=8)
H("Appendix B - Commands (Windows / VS Code)", 2)
for command in ["python -m venv .venv", ".venv\\Scripts\\activate", "pip install -r requirements.txt", "python notebooks\\fraud_analysis_pipeline.py", "python tools\\generate_outputs.py", "python database\\run_sql_on_sqlite.py", "python -m pytest backend tests -v", "cd backend", "python -m uvicorn app.main:app --reload --port 8000"]:
    CODE(command)
H("Appendix C - Output files", 2)
B(sorted(p.name for p in O.iterdir() if p.is_file() and not p.name.startswith("_")))
doc.save(ROOT / "reports" / "documentation" / "Sunny_Kasana_Credit_Card_Fraud_Project_Submission_Report_Final.docx"); print("final submission report saved")
