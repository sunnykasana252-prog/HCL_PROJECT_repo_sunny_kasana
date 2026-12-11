"""Draw the star-schema ER diagram by parsing database/01_create_tables.sql (so it cannot drift from the DDL)."""
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
ddl = (ROOT / "database" / "01_create_tables.sql").read_text()
cons = (ROOT / "database" / "02_constraints.sql").read_text()
tables = {}
for name, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", ddl, flags=re.S):
    cols = []
    for line in body.strip().splitlines():
        line = line.strip().rstrip(",")
        if not line or line.startswith("--"): continue
        parts = line.split()
        cols.append((parts[0], parts[1]))
    tables[name] = cols
pk = {"DIM_TIME": {"time_id"}, "DIM_RISK_PROFILE": {"risk_profile_id"}, "DIM_INGESTION_BATCH": {"batch_id"}, "FACT_TRANSACTIONS": {"transaction_id"}}
fk = {"time_id", "risk_profile_id", "batch_id"}
print({t: len(c) for t, c in tables.items()}, "PK/FK statements in 02:", len(re.findall(r"PRIMARY KEY|FOREIGN KEY", cons)))

fig, ax = plt.subplots(figsize=(16, 11)); ax.set_xlim(0, 16); ax.set_ylim(0, 11); ax.axis("off")
pos = {"DIM_TIME": (0.4, 5.2), "DIM_RISK_PROFILE": (0.4, 0.6), "DIM_INGESTION_BATCH": (12.2, 5.6), "FACT_TRANSACTIONS": (5.4, 0.4)}
width = {"DIM_TIME": 4.2, "DIM_RISK_PROFILE": 4.2, "DIM_INGESTION_BATCH": 3.6, "FACT_TRANSACTIONS": 5.0}
colors = {"FACT_TRANSACTIONS": "#c1121f", "DIM_TIME": "#1d3557", "DIM_RISK_PROFILE": "#1d3557", "DIM_INGESTION_BATCH": "#1d3557"}
anchors = {}
rh = 0.36
for t, cols in tables.items():
    x, y = pos[t]; w = width[t]; h = rh * (len(cols) + 1)
    if t == "FACT_TRANSACTIONS": y = 10.6 - h
    if t == "DIM_TIME": y = 10.2 - h
    if t == "DIM_RISK_PROFILE": y = 2.4 - h + 0.3 if False else 0.4
    if t == "DIM_INGESTION_BATCH": y = 10.2 - h
    anchors[t] = (x, y, w, h)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc="white", ec=colors[t], lw=2))
    ax.add_patch(FancyBboxPatch((x, y + h - rh), w, rh, boxstyle="round,pad=0.02", fc=colors[t], ec=colors[t]))
    ax.text(x + w / 2, y + h - rh / 2, t + ("  (FACT)" if t.startswith("FACT") else "  (DIM)"), ha="center", va="center", color="white", fontweight="bold", fontsize=10)
    for i, (c, ty) in enumerate(cols):
        yy = y + h - rh * (i + 1.5)
        tag = "PK" if c in pk[t] else ("FK" if (t == "FACT_TRANSACTIONS" and c in fk) else "")
        ax.text(x + 0.1, yy, tag, fontsize=7.5, fontweight="bold", color="#c1121f", va="center")
        ax.text(x + 0.5, yy, c, fontsize=7.8, va="center", family="monospace", fontweight="bold" if tag else "normal")
        ax.text(x + w - 0.1, yy, ty, fontsize=7, va="center", ha="right", color="#555")
def row_y(t, col):
    x, y, w, h = anchors[t]; i = [c for c, _ in tables[t]].index(col)
    return y + h - rh * (i + 1.5)
fx, fy, fw, fh = anchors["FACT_TRANSACTIONS"]
for dim, col, side in [("DIM_TIME", "time_id", "L"), ("DIM_RISK_PROFILE", "risk_profile_id", "L"), ("DIM_INGESTION_BATCH", "batch_id", "R")]:
    dx, dy, dw, dh = anchors[dim]
    y1 = row_y(dim, col); y2 = row_y("FACT_TRANSACTIONS", col)
    x1 = dx + dw if side == "L" else dx; x2 = fx if side == "L" else fx + fw
    ax.plot([x1, (x1 + x2) / 2, (x1 + x2) / 2, x2], [y1, y1, y2, y2], color="#444", lw=1.4)
    ax.text(x1 + (0.15 if side == "L" else -0.15), y1 + 0.1, "1", fontsize=11, fontweight="bold", ha="center")
    ax.text(x2 + (-0.2 if side == "L" else 0.2), y2 + 0.1, "N", fontsize=11, fontweight="bold", ha="center")
ax.set_title("Credit Card Fraud Star Schema (generated from database/01_create_tables.sql)\nOne dimension row (1) relates to many fact rows (N); FACT_TRANSACTIONS PK = transaction_id", fontsize=12, fontweight="bold")
out = ROOT / "schema"; out.mkdir(exist_ok=True)
fig.savefig(out / "er_diagram.png", dpi=220, bbox_inches="tight"); print("saved")
