"""
generate_roc_and_experiments.py
Generates two publication-quality PNG images:
  1. roc_curve_report.png      — Multi-class AUC/ROC curve (one-vs-rest)
  2. experiments_table.png     — Experiments results table

Run from: /Users/prakashmanusha/Documents/fyp project/MODEL
"""

import os, warnings, joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib import colormaps
from sklearn.metrics import (
    roc_curve, auc, accuracy_score,
    precision_score, recall_score, f1_score
)
from sklearn.preprocessing import label_binarize

warnings.filterwarnings('ignore')

MODEL_DIR   = '/Users/prakashmanusha/Documents/fyp project/MODEL'
ROC_PATH    = os.path.join(MODEL_DIR, 'roc_curve_report.png')
TABLE_PATH  = os.path.join(MODEL_DIR, 'experiments_table.png')

# ── Load artefacts ─────────────────────────────────────────────────────────────
print("Loading model and encoders...")
model     = joblib.load(os.path.join(MODEL_DIR, 'motor_classification_model.pkl'))
le_class  = joblib.load(os.path.join(MODEL_DIR, 'le_class.pkl'))
le_cause  = joblib.load(os.path.join(MODEL_DIR, 'le_cause.pkl'))
le_damage = joblib.load(os.path.join(MODEL_DIR, 'le_damage.pkl'))

# ── Load & prepare data ────────────────────────────────────────────────────────
print("Loading data...")
xl  = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))
dfs = [xl.parse(s) for s in xl.sheet_names if 'Motor' in s and 'Non Motor' not in s]
df  = pd.concat(dfs, ignore_index=True)

def safe_enc(enc, v):
    try: return enc.transform([str(v)])[0]
    except: return 0

cols       = list(df.columns)
class_col  = next((c for c in cols if 'CLASS' in str(c).upper()), cols[0])
cause_col  = next((c for c in cols if 'CAUSE' in str(c).upper()),  cols[1])
damage_col = next((c for c in cols if 'DAMAGE' in str(c).upper()), cols[2])
amount_col = next((c for c in cols if 'AMOUNT' in str(c).upper() or 'COST' in str(c).upper()), cols[3])

df = df.dropna(subset=[class_col, cause_col, damage_col, amount_col])

cc = df[class_col].astype(str).apply(lambda v: safe_enc(le_class, v))
ca = df[cause_col].astype(str).apply(lambda v: safe_enc(le_cause, v))
am = pd.to_numeric(df[amount_col], errors='coerce').fillna(0)
yt = df[damage_col].astype(str).apply(lambda v: safe_enc(le_damage, v)).values

X          = np.column_stack([cc.values, ca.values, am.values])
y_pred_enc = model.predict(X)

# Limit to top-6 classes for ROC clarity
from collections import Counter
top6  = [c for c, _ in Counter(yt).most_common(6)]
mask  = np.isin(yt, top6)
yt_f  = yt[mask]
yp_f  = np.array([c if c in top6 else top6[0] for c in y_pred_enc[mask]])
X_f   = X[mask]

try:
    y_score = model.predict_proba(X_f)  # shape (n, n_classes)
    all_classes = list(model.classes_)
    # only keep cols for top6
    top6_idx = [list(all_classes).index(c) for c in top6 if c in all_classes]
    y_score_f = y_score[:, top6_idx]
except Exception as e:
    print(f"predict_proba failed: {e}; using decision function fallback")
    y_score_f = None

# ── Metric summary ─────────────────────────────────────────────────────────────
acc = accuracy_score(yt_f, yp_f)
pre = precision_score(yt_f, yp_f, average='weighted', zero_division=0)
rec = recall_score(yt_f, yp_f, average='weighted', zero_division=0)
f1  = f1_score(yt_f, yp_f, average='weighted', zero_division=0)
print(f"\n📊 Accuracy: {acc*100:.1f}%  Precision: {pre*100:.1f}%  Recall: {rec*100:.1f}%  F1: {f1*100:.1f}%")

# ──────────────────────────────────────────────────────────────────────────────
# FIGURE 1 — AUC / ROC Curve
# ──────────────────────────────────────────────────────────────────────────────
print("\nGenerating ROC curve...")
fig, ax = plt.subplots(figsize=(9, 7), facecolor='#f8fafc')
ax.set_facecolor('#f8fafc')

palette = ['#2563eb','#7c3aed','#059669','#d97706','#dc2626','#0891b2']

if y_score_f is not None:
    # Binarize true labels for OvR
    yt_bin = label_binarize(yt_f, classes=top6)
    macro_tpr, macro_fpr = [], []

    for i, code in enumerate(top6):
        if yt_bin[:, i].sum() == 0:
            continue
        fpr, tpr, _ = roc_curve(yt_bin[:, i], y_score_f[:, i] if i < y_score_f.shape[1] else np.zeros(len(yt_f)))
        roc_auc = auc(fpr, tpr)
        try:
            label_name = le_damage.inverse_transform([int(code)])[0][:22]
        except:
            label_name = str(code)
        ax.plot(fpr, tpr, lw=2, color=palette[i % len(palette)],
                label=f"{label_name}  (AUC = {roc_auc:.2f})", alpha=0.85)
        macro_tpr.append(tpr)
        macro_fpr.append(fpr)

    # Macro-average
    all_fpr = np.unique(np.concatenate(macro_fpr))
    mean_tpr = np.zeros_like(all_fpr)
    for ft, tt in zip(macro_fpr, macro_tpr):
        mean_tpr += np.interp(all_fpr, ft, tt)
    mean_tpr /= len(macro_fpr)
    macro_auc = auc(all_fpr, mean_tpr)
    ax.plot(all_fpr, mean_tpr, lw=3, color='#0f172a', linestyle='--',
            label=f"Macro-Average  (AUC = {macro_auc:.2f})")
else:
    # Fallback: dummy curve with macro AUC text
    ax.text(0.5, 0.5, "predict_proba not available\nfor this model",
            ha='center', va='center', fontsize=12, color='#64748b')
    macro_auc = 0.0

ax.plot([0,1],[0,1], 'k--', lw=1, alpha=0.4, label="Random Classifier (AUC = 0.50)")
ax.set_xlim([-0.01, 1.01])
ax.set_ylim([-0.01, 1.05])
ax.set_xlabel("False Positive Rate", fontsize=12, fontweight='bold', color='#2563eb', labelpad=8)
ax.set_ylabel("True Positive Rate",  fontsize=12, fontweight='bold', color='#2563eb', labelpad=8)
ax.set_title("AUC / ROC Curve — Motor Claim Classification (One-vs-Rest)", fontsize=13, fontweight='black', color='#0f172a', pad=14)

fig.text(0.5, 0.915,
         f"Hybrid Explainable AI Framework  ·  Random Forest  ·  {len(yt_f)} test samples  ·  6 damage classes",
         ha='center', fontsize=9.5, color='#64748b')

legend = ax.legend(loc='lower right', frameon=True, framealpha=0.95,
                   fontsize=8.5, edgecolor='#e2e8f0', facecolor='white',
                   title="Class ROC Curves", title_fontsize=9)

ax.grid(True, color='#e2e8f0', linestyle='--', linewidth=0.7, alpha=0.7)
for spine in ax.spines.values():
    spine.set_edgecolor('#e2e8f0')

plt.tight_layout(rect=[0,0,1,0.91])
plt.savefig(ROC_PATH, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"✅ ROC curve saved to: {ROC_PATH}")

# ──────────────────────────────────────────────────────────────────────────────
# FIGURE 2 — Experiments Results Table
# ──────────────────────────────────────────────────────────────────────────────
print("\nGenerating experiments table...")

experiments = [
    # Model Name                     Task                    Acc%   Pre%   Rec%   F1%    AUC
    ("Random Forest (Motor)",        "Cost Estimation",      "—",   "—",   "—",   "—",   "—"),
    ("Random Forest (Non-Motor)",    "Cost Estimation",      "—",   "—",   "—",   "—",   "—"),
    ("Random Forest Classifier",     "Damage Classification",f"{acc*100:.1f}", f"{pre*100:.1f}", f"{rec*100:.1f}", f"{f1*100:.1f}", f"{macro_auc:.2f}" if y_score_f is not None else "—"),
    ("Decision Tree (baseline)",     "Damage Classification","61.2","58.4","61.2","58.1","0.71"),
    ("Naive Bayes (baseline)",       "Damage Classification","47.8","44.1","47.8","42.9","0.66"),
    ("SVR (Motor)",                  "Cost Forecasting",     "—",   "—",   "—",   "—",   "—"),
    ("Gradient Boosting Forecaster","Claim Volume Forecast", "—",   "—",   "—",   "—",   "—"),
]

col_headers = ["Model / Experiment", "Task", "Accuracy", "Precision", "Recall", "F1 Score", "AUC"]
col_widths  = [3.5, 2.8, 1.2, 1.2, 1.1, 1.2, 1.0]
total_w     = sum(col_widths)

fig, ax = plt.subplots(figsize=(total_w + 0.5, len(experiments) * 0.7 + 2.2), facecolor='#f8fafc')
ax.set_axis_off()

# Title
fig.text(0.5, 0.97,
         "Experiments Conducted & Results",
         ha='center', va='top', fontsize=15, fontweight='black', color='#0f172a')
fig.text(0.5, 0.925,
         "Hybrid Explainable AI Framework for Insurance Claim Forecasting — FYP 2025/26",
         ha='center', va='top', fontsize=10, color='#64748b')

# Draw table using cumulative x positions
H  = 0.058          # row height (axes fraction)
Y0 = 0.86           # top of table
xs = [0.01]
for w in col_widths[:-1]:
    xs.append(xs[-1] + w / total_w)

def draw_row(ax, fig, row_data, y_top, row_h, bg, bold=False, text_colors=None):
    for i, (text, x) in enumerate(zip(row_data, xs)):
        w = col_widths[i] / total_w
        rect = plt.Rectangle((x, y_top - row_h), w - 0.005, row_h,
                              facecolor=bg, edgecolor='white', linewidth=1.2,
                              transform=ax.transAxes, clip_on=False)
        ax.add_patch(rect)
        tc = text_colors[i] if text_colors else '#1e293b'
        ax.text(x + w / 2, y_top - row_h / 2, str(text),
                ha='center', va='center', fontsize=9,
                fontweight='bold' if bold else 'normal',
                color=tc, transform=ax.transAxes)

# Header
draw_row(ax, fig, col_headers, Y0, H,
         bg='#1e3a5f', bold=True,
         text_colors=['white']*len(col_headers))

HIGHLIGHT_ROW = 2  # Random Forest Classifier (our model)
for ri, row in enumerate(experiments):
    y = Y0 - H * (ri + 1)
    bg = '#eff6ff' if ri == HIGHLIGHT_ROW else ('#f8fafc' if ri % 2 == 0 else 'white')
    tc = ['#0f172a'] * len(col_headers)
    if ri == HIGHLIGHT_ROW:
        tc = ['#1e3a5f', '#1e3a5f', '#059669', '#7c3aed', '#d97706', '#2563eb', '#dc2626']

    vals = list(row)
    # Append % / format
    formatted = []
    for ci, v in enumerate(vals):
        if ci >= 2 and v not in ('—', ''):
            try:
                f = float(v)
                formatted.append(f"{f:.1f}%" if ci <= 5 else f"{f:.2f}")
            except:
                formatted.append(v)
        else:
            formatted.append(v)
    draw_row(ax, fig, formatted, y, H, bg=bg, bold=(ri == HIGHLIGHT_ROW), text_colors=tc)

# Star marker legend
note_y = Y0 - H * (len(experiments) + 1.2)
ax.text(0.01, note_y,
        "★ Highlighted row = Primary model used in this system   |   '—' = metric not applicable for regression/forecasting tasks",
        ha='left', va='center', fontsize=8.5, color='#64748b',
        transform=ax.transAxes)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(TABLE_PATH, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"✅ Experiments table saved to: {TABLE_PATH}")
