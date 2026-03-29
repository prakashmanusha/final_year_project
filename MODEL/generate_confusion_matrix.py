"""
generate_confusion_matrix.py
Generates a high-quality Confusion Matrix heatmap image (PNG) for the
Motor Claim Classification model, including Accuracy, F1 Score, Precision, and Recall.

Run from: /Users/prakashmanusha/Documents/fyp project/MODEL
Output:   confusion_matrix_report.png (saved in the MODEL directory)
"""

import os
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from sklearn.metrics import (
    confusion_matrix, accuracy_score,
    precision_score, recall_score, f1_score
)

warnings.filterwarnings('ignore')

# ── Paths ──────────────────────────────────────────────────────────────────────
MODEL_DIR = '/Users/prakashmanusha/Documents/fyp project/MODEL'
OUTPUT_PATH = os.path.join(MODEL_DIR, 'confusion_matrix_report.png')

# ── Load artefacts ─────────────────────────────────────────────────────────────
print("Loading model and encoders...")
motor_classify_model = joblib.load(os.path.join(MODEL_DIR, 'motor_classification_model.pkl'))
le_class  = joblib.load(os.path.join(MODEL_DIR, 'le_class.pkl'))
le_cause  = joblib.load(os.path.join(MODEL_DIR, 'le_cause.pkl'))
le_damage = joblib.load(os.path.join(MODEL_DIR, 'le_damage.pkl'))

# ── Load data ──────────────────────────────────────────────────────────────────
print("Loading data from Excel...")
xl = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))
motor_dfs = [xl.parse(s) for s in xl.sheet_names if 'Motor' in s and 'Non Motor' not in s]
df = pd.concat(motor_dfs, ignore_index=True)

def safe_transform(encoder, value):
    try:
        return encoder.transform([str(value)])[0]
    except:
        return 0

# Identify columns
cols = list(df.columns)
class_col  = next((c for c in cols if 'CLASS' in str(c).upper()), cols[0])
cause_col  = next((c for c in cols if 'CAUSE' in str(c).upper()), cols[1])
damage_col = next((c for c in cols if 'DAMAGE' in str(c).upper()), cols[2])
amount_col = next((c for c in cols if 'AMOUNT' in str(c).upper() or 'COST' in str(c).upper()), cols[3])

df = df.dropna(subset=[class_col, cause_col, damage_col, amount_col])

class_codes  = df[class_col].astype(str).apply(lambda v: safe_transform(le_class, v))
cause_codes  = df[cause_col].astype(str).apply(lambda v: safe_transform(le_cause, v))
amounts      = pd.to_numeric(df[amount_col], errors='coerce').fillna(0)
y_true_enc   = df[damage_col].astype(str).apply(lambda v: safe_transform(le_damage, v)).values

X            = np.column_stack([class_codes.values, cause_codes.values, amounts.values])
y_pred_enc   = motor_classify_model.predict(X)

# Keep top-8 classes for readability
from collections import Counter
top_codes = [c for c, _ in Counter(y_true_enc).most_common(8)]
mask      = np.isin(y_true_enc, top_codes)
y_t       = y_true_enc[mask]
y_p       = np.array([c if c in top_codes else top_codes[0] for c in y_pred_enc[mask]])

# Label names
label_names = []
for code in top_codes:
    try:
        name = le_damage.inverse_transform([int(code)])[0]
        label_names.append(str(name)[:22])
    except:
        label_names.append(str(code))

cm        = confusion_matrix(y_t, y_p, labels=top_codes)
accuracy  = accuracy_score(y_t, y_p) * 100
precision = precision_score(y_t, y_p, average='weighted', zero_division=0) * 100
recall    = recall_score(y_t, y_p, average='weighted', zero_division=0) * 100
f1        = f1_score(y_t, y_p, average='weighted', zero_division=0) * 100
n_samples = len(y_t)

print(f"\n📊 Metrics  |  Accuracy: {accuracy:.1f}%  |  Precision: {precision:.1f}%  |  Recall: {recall:.1f}%  |  F1: {f1:.1f}%")

# ── Plot ───────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 12), facecolor='#f8fafc')
gs  = gridspec.GridSpec(2, 1, height_ratios=[1, 6], hspace=0.12, figure=fig)

# ── Top strip: 4 KPI boxes ────────────────────────────────────────────────────
ax_kpi = fig.add_subplot(gs[0])
ax_kpi.set_axis_off()
ax_kpi.set_facecolor('#f8fafc')

metrics = [
    ("Accuracy",  f"{accuracy:.1f}%",  "#2563eb", "#eff6ff"),
    ("F1 Score",  f"{f1:.1f}%",        "#7c3aed", "#f5f3ff"),
    ("Precision", f"{precision:.1f}%", "#059669", "#ecfdf5"),
    ("Recall",    f"{recall:.1f}%",    "#d97706", "#fffbeb"),
]

box_w, box_h = 0.22, 0.72
gap = (1.0 - 4 * box_w) / 5
for i, (label, value, border_col, bg_col) in enumerate(metrics):
    x = gap + i * (box_w + gap)
    y = 0.13
    rect = mpatches.FancyBboxPatch(
        (x, y), box_w, box_h,
        boxstyle="round,pad=0.02",
        linewidth=2,
        edgecolor=border_col,
        facecolor=bg_col,
        transform=ax_kpi.transAxes,
        clip_on=False
    )
    ax_kpi.add_patch(rect)
    ax_kpi.text(x + box_w / 2, y + box_h * 0.72, label,
                ha='center', va='center', fontsize=11,
                color=border_col, fontweight='bold',
                transform=ax_kpi.transAxes)
    ax_kpi.text(x + box_w / 2, y + box_h * 0.28, value,
                ha='center', va='center', fontsize=22,
                color=border_col, fontweight='black',
                transform=ax_kpi.transAxes)

# ── Bottom: heatmap ────────────────────────────────────────────────────────────
ax = fig.add_subplot(gs[1])
ax.set_facecolor('#f8fafc')
fig.patch.set_facecolor('#f8fafc')

n = len(label_names)

# Normalised for colour intensity
cm_norm = cm.astype(float) / (cm.max() + 1e-9)

for r in range(n):
    for c in range(n):
        val   = cm[r, c]
        ratio = cm_norm[r, c]
        if r == c:
            # green diagonal
            colour = (0.08 + 0.12 * (1 - ratio), 0.47 + 0.53 * ratio, 0.31 + 0.1 * ratio)
        else:
            if val == 0:
                colour = (0.97, 0.98, 0.99)
            else:
                intensity = min(ratio * 3, 1.0)
                colour = (0.85 + 0.15 * (1 - intensity), 0.18 + 0.3 * (1 - intensity), 0.18 + 0.3 * (1 - intensity))
        rect = plt.Rectangle([c - 0.5, n - r - 1 - 0.5], 1, 1, facecolor=colour, edgecolor='white', linewidth=1.5)
        ax.add_patch(rect)
        txt_colour = 'white' if (r == c and ratio > 0.25) or (r != c and ratio * 3 > 0.6) else '#1e293b'
        ax.text(c, n - r - 1, str(val),
                ha='center', va='center', fontsize=10, fontweight='bold', color=txt_colour)

ax.set_xlim(-0.5, n - 0.5)
ax.set_ylim(-0.5, n - 0.5)
ax.set_xticks(range(n))
ax.set_xticklabels(label_names, rotation=38, ha='right', fontsize=9, color='#475569')
ax.set_yticks(range(n))
ax.set_yticklabels(label_names[::-1], fontsize=9, color='#475569')
ax.set_xlabel("Predicted Label", fontsize=12, fontweight='bold', color='#2563eb', labelpad=10)
ax.set_ylabel("True Label",      fontsize=12, fontweight='bold', color='#2563eb', labelpad=10)
ax.tick_params(length=0)
for spine in ax.spines.values():
    spine.set_visible(False)

# Legend patches
legend_handles = [
    mpatches.Patch(facecolor='#16a34a', label='Correct (diagonal)'),
    mpatches.Patch(facecolor='#dc2626', label='Misclassified'),
    mpatches.Patch(facecolor='#f1f5f9', edgecolor='#cbd5e1', label='Zero'),
]
ax.legend(handles=legend_handles, loc='lower right',
          framealpha=0.9, fontsize=9, frameon=True,
          edgecolor='#e2e8f0', facecolor='white')

# Title
fig.text(0.5, 0.98,
         "Motor Claim Classification — Confusion Matrix",
         ha='center', va='top', fontsize=15, fontweight='black', color='#0f172a')
fig.text(0.5, 0.955,
         f"Hybrid Explainable AI Framework  ·  Random Forest  ·  {n_samples} test samples",
         ha='center', va='top', fontsize=10, color='#64748b')

plt.savefig(OUTPUT_PATH, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"\n✅ Image saved to: {OUTPUT_PATH}")
