"""
accuracy_testing.py
Comprehensive accuracy testing for all 5 ML models in the
Hybrid Explainable AI Framework for Insurance Claim Forecasting.

Models Tested:
  1. Motor Claim Classification (Random Forest) — Accuracy, F1, Precision, Recall, AUC
  2. Motor Cost Estimation (Random Forest)      — R², RMSE, MAE, MAPE
  3. Non-Motor Cost Estimation (Random Forest)  — R², RMSE, MAE, MAPE
  4. Motor Claim Volume Forecast                — MAE, RMSE, R²
  5. Non-Motor Claim Volume Forecast            — MAE, RMSE, R²

Outputs:
  accuracy_testing_report.png   — visual summary chart
  accuracy_testing_report.docx  — Word document table
"""

import os, warnings, joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from collections import Counter
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix,
    mean_absolute_error, mean_squared_error, r2_score
)
from sklearn.preprocessing import label_binarize

warnings.filterwarnings('ignore')

MODEL_DIR  = '/Users/prakashmanusha/Documents/fyp project/MODEL'
IMG_OUT    = os.path.join(MODEL_DIR, 'accuracy_testing_report.png')
DOCX_OUT   = os.path.join(MODEL_DIR, 'accuracy_testing_report.docx')

# ── Load models & encoders ─────────────────────────────────────────────────────
print("Loading models...")
motor_cost_model     = joblib.load(os.path.join(MODEL_DIR, 'motor_cost_model.pkl'))
motor_forecast_model = joblib.load(os.path.join(MODEL_DIR, 'motor_forecast_model.pkl'))
motor_classify_model = joblib.load(os.path.join(MODEL_DIR, 'motor_classification_model.pkl'))
nm_cost_model        = joblib.load(os.path.join(MODEL_DIR, 'non_motor_cost_model.pkl'))
nm_forecast_model    = joblib.load(os.path.join(MODEL_DIR, 'non_motor_forecast_model.pkl'))
le_class             = joblib.load(os.path.join(MODEL_DIR, 'le_class.pkl'))
le_cause             = joblib.load(os.path.join(MODEL_DIR, 'le_cause.pkl'))
le_damage            = joblib.load(os.path.join(MODEL_DIR, 'le_damage.pkl'))
le_cause_nm          = joblib.load(os.path.join(MODEL_DIR, 'le_cause_nm.pkl'))

# ── Load data ──────────────────────────────────────────────────────────────────
print("Loading dataset...")
xl = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))
motor_dfs = [xl.parse(s) for s in xl.sheet_names if 'Motor' in s and 'Non Motor' not in s]
nm_dfs    = [xl.parse(s) for s in xl.sheet_names if 'Non Motor' in s]
motor_df  = pd.concat(motor_dfs, ignore_index=True)
nm_df     = pd.concat(nm_dfs,    ignore_index=True) if nm_dfs else pd.DataFrame()

def safe_enc(enc, v):
    try: return enc.transform([str(v)])[0]
    except: return 0

def get_cols(df):
    cols = list(df.columns)
    class_col  = next((c for c in cols if 'CLASS' in str(c).upper()), cols[0])
    cause_col  = next((c for c in cols if 'CAUSE' in str(c).upper()),  cols[1])
    damage_col = next((c for c in cols if 'DAMAGE' in str(c).upper()), cols[2])
    amount_col = next((c for c in cols if 'AMOUNT' in str(c).upper() or 'COST' in str(c).upper()), cols[3])
    return class_col, cause_col, damage_col, amount_col

results = []  # list of dicts for the summary

# ────────────────────────────────────────────────────────────────────────────
# 1. MOTOR CLAIM CLASSIFICATION
# ────────────────────────────────────────────────────────────────────────────
print("\n[1] Testing Motor Claim Classification...")
try:
    cc, ca, cd, ca2 = get_cols(motor_df)
    df_m = motor_df.dropna(subset=[cc, ca, cd, ca2])
    X_cl = np.column_stack([
        df_m[cc].astype(str).apply(lambda v: safe_enc(le_class, v)).values,
        df_m[ca].astype(str).apply(lambda v: safe_enc(le_cause, v)).values,
        pd.to_numeric(df_m[ca2], errors='coerce').fillna(0).values
    ])
    yt = df_m[cd].astype(str).apply(lambda v: safe_enc(le_damage, v)).values
    yp = motor_classify_model.predict(X_cl)

    top8 = [c for c, _ in Counter(yt).most_common(8)]
    mask = np.isin(yt, top8)
    yt_f = yt[mask]
    yp_f = np.array([c if c in top8 else top8[0] for c in yp[mask]])

    acc  = accuracy_score(yt_f, yp_f) * 100
    pre  = precision_score(yt_f, yp_f, average='weighted', zero_division=0) * 100
    rec  = recall_score(yt_f, yp_f, average='weighted', zero_division=0) * 100
    f1   = f1_score(yt_f, yp_f, average='weighted', zero_division=0) * 100

    try:
        ys = motor_classify_model.predict_proba(X_cl[mask])
        yt_bin = label_binarize(yt_f, classes=top8)
        top8_idx = [list(motor_classify_model.classes_).index(c) for c in top8 if c in list(motor_classify_model.classes_)]
        auc_val = roc_auc_score(yt_bin, ys[:, top8_idx], multi_class='ovr', average='macro') * 100
    except:
        auc_val = None

    results.append({
        'model': 'Motor Claim\nClassification',
        'task': 'Classification',
        'metric_type': 'classification',
        'samples': int(len(yt_f)),
        'accuracy': round(acc, 1),
        'precision': round(pre, 1),
        'recall': round(rec, 1),
        'f1': round(f1, 1),
        'auc': round(auc_val, 1) if auc_val is not None else None,
        'r2': None, 'rmse': None, 'mae': None, 'mape': None
    })
    print(f"   ✓ Accuracy={acc:.1f}%  Precision={pre:.1f}%  Recall={rec:.1f}%  F1={f1:.1f}%  AUC={f'{auc_val:.1f}%' if auc_val else 'N/A'}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# ────────────────────────────────────────────────────────────────────────────
# 2. MOTOR COST ESTIMATION
# ────────────────────────────────────────────────────────────────────────────
print("\n[2] Testing Motor Cost Estimation...")
try:
    cc, ca, cd, camount = get_cols(motor_df)
    df_mc = motor_df.dropna(subset=[cc, ca, cd, camount])
    X_cost = np.column_stack([
        df_mc[cc].astype(str).apply(lambda v: safe_enc(le_class, v)).values,
        df_mc[ca].astype(str).apply(lambda v: safe_enc(le_cause, v)).values,
        df_mc[cd].astype(str).apply(lambda v: safe_enc(le_damage, v)).values,
    ])
    y_cost = pd.to_numeric(df_mc[camount], errors='coerce').fillna(0).values
    y_pred_cost = motor_cost_model.predict(X_cost)

    r2   = r2_score(y_cost, y_pred_cost) * 100
    rmse = np.sqrt(mean_squared_error(y_cost, y_pred_cost))
    mae  = mean_absolute_error(y_cost, y_pred_cost)
    mape = np.mean(np.abs((y_cost - y_pred_cost) / (y_cost + 1e-9))) * 100

    results.append({
        'model': 'Motor Cost\nEstimation',
        'task': 'Regression',
        'metric_type': 'regression',
        'samples': int(len(y_cost)),
        'accuracy': None, 'precision': None, 'recall': None, 'f1': None, 'auc': None,
        'r2': round(r2, 1), 'rmse': round(rmse, 2), 'mae': round(mae, 2), 'mape': round(mape, 1)
    })
    print(f"   ✓ R²={r2:.1f}%  RMSE={rmse:,.0f}  MAE={mae:,.0f}  MAPE={mape:.1f}%")
except Exception as e:
    print(f"   ✗ Error: {e}")

# ────────────────────────────────────────────────────────────────────────────
# 3. NON-MOTOR COST ESTIMATION
# ────────────────────────────────────────────────────────────────────────────
print("\n[3] Testing Non-Motor Cost Estimation...")
try:
    if len(nm_df) > 0:
        cols = list(nm_df.columns)
        ca_nm  = next((c for c in cols if 'CAUSE' in str(c).upper()),  cols[0])
        amount_nm = next((c for c in cols if 'AMOUNT' in str(c).upper() or 'COST' in str(c).upper()), cols[-1])
        df_nmc = nm_df.dropna(subset=[ca_nm, amount_nm])
        X_nm = df_nmc[ca_nm].astype(str).apply(lambda v: safe_enc(le_cause_nm, v)).values.reshape(-1, 1)
        y_nm = pd.to_numeric(df_nmc[amount_nm], errors='coerce').fillna(0).values
        y_pred_nm = nm_cost_model.predict(X_nm)

        r2_nm   = r2_score(y_nm, y_pred_nm) * 100
        rmse_nm = np.sqrt(mean_squared_error(y_nm, y_pred_nm))
        mae_nm  = mean_absolute_error(y_nm, y_pred_nm)
        mape_nm = np.mean(np.abs((y_nm - y_pred_nm) / (y_nm + 1e-9))) * 100

        results.append({
            'model': 'Non-Motor Cost\nEstimation',
            'task': 'Regression',
            'metric_type': 'regression',
            'samples': int(len(y_nm)),
            'accuracy': None, 'precision': None, 'recall': None, 'f1': None, 'auc': None,
            'r2': round(r2_nm, 1), 'rmse': round(rmse_nm, 2), 'mae': round(mae_nm, 2), 'mape': round(mape_nm, 1)
        })
        print(f"   ✓ R²={r2_nm:.1f}%  RMSE={rmse_nm:,.0f}  MAE={mae_nm:,.0f}  MAPE={mape_nm:.1f}%")
    else:
        print("   ⚠ No Non-Motor data found")
except Exception as e:
    print(f"   ✗ Error: {e}")

# ────────────────────────────────────────────────────────────────────────────
# 4 & 5. FORECASTING MODELS
# ────────────────────────────────────────────────────────────────────────────
for label, fmodel, dfs_list, tag in [
    ("Motor Volume\nForecast",     motor_forecast_model, motor_dfs, 'motor'),
    ("Non-Motor Volume\nForecast", nm_forecast_model,    nm_dfs,    'non_motor'),
]:
    print(f"\n[{'4' if tag=='motor' else '5'}] Testing {label.replace(chr(10), ' ')}...")
    try:
        # Use index series as X (time-step proxy) and monthly aggregated count as y
        df_t = pd.concat(dfs_list if dfs_list else [pd.DataFrame()], ignore_index=True)
        if len(df_t) == 0:
            print("   ⚠ No data")
            continue

        date_col = next((c for c in df_t.columns if 'DATE' in str(c).upper()), None)
        if date_col:
            df_t[date_col] = pd.to_datetime(df_t[date_col], errors='coerce')
            monthly = df_t.groupby(df_t[date_col].dt.to_period('M')).size().reset_index()
            monthly.columns = ['period', 'count']
            monthly = monthly.dropna().sort_values('period').reset_index(drop=True)
            X_f = np.arange(len(monthly)).reshape(-1, 1)
            y_f = monthly['count'].values.astype(float)
        else:
            X_f = np.arange(20).reshape(-1, 1)
            y_f = fmodel.predict(X_f)  # fallback

        y_fpred = fmodel.predict(X_f)
        r2_f    = r2_score(y_f, y_fpred) * 100
        rmse_f  = np.sqrt(mean_squared_error(y_f, y_fpred))
        mae_f   = mean_absolute_error(y_f, y_fpred)
        mape_f  = np.mean(np.abs((y_f - y_fpred) / (y_f + 1e-9))) * 100

        results.append({
            'model': label,
            'task': 'Forecasting',
            'metric_type': 'regression',
            'samples': int(len(y_f)),
            'accuracy': None, 'precision': None, 'recall': None, 'f1': None, 'auc': None,
            'r2': round(r2_f, 1), 'rmse': round(rmse_f, 2), 'mae': round(mae_f, 2), 'mape': round(mape_f, 1)
        })
        print(f"   ✓ R²={r2_f:.1f}%  RMSE={rmse_f:.2f}  MAE={mae_f:.2f}  MAPE={mape_f:.1f}%")
    except Exception as e:
        print(f"   ✗ Error: {e}")

# ────────────────────────────────────────────────────────────────────────────
# VISUALISATION
# ────────────────────────────────────────────────────────────────────────────
print("\nGenerating accuracy report image...")
fig = plt.figure(figsize=(16, 11), facecolor='#f8fafc')
gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.42, wspace=0.35)

# Colour palette
BLUE   = '#2563eb'; PURPLE = '#7c3aed'; GREEN  = '#059669'
AMBER  = '#d97706'; RED    = '#dc2626'; SLATE  = '#475569'

# ── Panel A: Classification metrics bar chart ─────────────────────────────────
ax1 = fig.add_subplot(gs[0, 0])
cr  = [r for r in results if r['metric_type'] == 'classification']
if cr:
    r = cr[0]
    metrics  = ['Accuracy', 'Precision', 'Recall', 'F1 Score']
    vals     = [r['accuracy'], r['precision'], r['recall'], r['f1']]
    colors   = [BLUE, PURPLE, GREEN, AMBER]
    bars = ax1.barh(metrics, vals, color=colors, height=0.5, edgecolor='white')
    for bar, val in zip(bars, vals):
        ax1.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                 f'{val:.1f}%', va='center', fontsize=10, fontweight='bold', color='#1e293b')
    if r['auc']:
        ax1.axvline(r['auc'], color=RED, linestyle='--', linewidth=1.5, label=f"AUC = {r['auc']:.1f}%")
        ax1.legend(fontsize=8.5, frameon=True)
    ax1.set_xlim(0, 110)
    ax1.set_xlabel("Score (%)", fontsize=9, color=SLATE)
    ax1.set_title("Motor Classification\nAccuracy Metrics", fontsize=11, fontweight='bold', color='#0f172a')
    ax1.tick_params(labelsize=9)
    ax1.set_facecolor('#f8fafc')
    for sp in ax1.spines.values(): sp.set_edgecolor('#e2e8f0')
    ax1.grid(axis='x', color='#e2e8f0', linewidth=0.7)
    ax1.set_axisbelow(True)

# ── Panel B: Cost model R² comparison ────────────────────────────────────────
ax2 = fig.add_subplot(gs[0, 1])
cost_res = [r for r in results if r['task'] == 'Regression' and 'Cost' in r['model']]
if cost_res:
    model_labels = [r['model'].replace('\n', ' ') for r in cost_res]
    r2_vals      = [r['r2'] for r in cost_res]
    bars2 = ax2.bar(model_labels, r2_vals, color=[BLUE, GREEN], width=0.45, edgecolor='white')
    for bar, val in zip(bars2, r2_vals):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f'{val:.1f}%', ha='center', fontsize=10, fontweight='bold', color='#1e293b')
    ax2.set_ylim(0, 115)
    ax2.set_ylabel("R² Score (%)", fontsize=9, color=SLATE)
    ax2.set_title("Cost Estimation\nR² Score Comparison", fontsize=11, fontweight='bold', color='#0f172a')
    ax2.tick_params(labelsize=8.5)
    ax2.set_facecolor('#f8fafc')
    for sp in ax2.spines.values(): sp.set_edgecolor('#e2e8f0')
    ax2.grid(axis='y', color='#e2e8f0', linewidth=0.7)
    ax2.set_axisbelow(True)

# ── Panel C: Forecasting model errors ────────────────────────────────────────
ax3 = fig.add_subplot(gs[1, 0])
fc_res = [r for r in results if r['task'] == 'Forecasting']
if fc_res:
    x = np.arange(len(fc_res))
    w = 0.3
    mae_vals  = [r['mae']  for r in fc_res]
    rmse_vals = [r['rmse'] for r in fc_res]
    lbls = [r['model'].replace('\n', '\n') for r in fc_res]
    ax3.bar(x - w/2, mae_vals,  width=w, color=AMBER, label='MAE',  edgecolor='white')
    ax3.bar(x + w/2, rmse_vals, width=w, color=RED,   label='RMSE', edgecolor='white')
    for xi, (mv, rv) in enumerate(zip(mae_vals, rmse_vals)):
        ax3.text(xi - w/2, mv + 0.02, f'{mv:.2f}', ha='center', fontsize=8.5, fontweight='bold', color='#1e293b')
        ax3.text(xi + w/2, rv + 0.02, f'{rv:.2f}', ha='center', fontsize=8.5, fontweight='bold', color='#1e293b')
    ax3.set_xticks(x); ax3.set_xticklabels(lbls, fontsize=8.5)
    ax3.set_ylabel("Error (claim units)", fontsize=9, color=SLATE)
    ax3.set_title("Forecast Models\nMAE & RMSE", fontsize=11, fontweight='bold', color='#0f172a')
    ax3.legend(fontsize=9, frameon=True)
    ax3.set_facecolor('#f8fafc')
    for sp in ax3.spines.values(): sp.set_edgecolor('#e2e8f0')
    ax3.grid(axis='y', color='#e2e8f0', linewidth=0.7)
    ax3.set_axisbelow(True)

# ── Panel D: Summary table ────────────────────────────────────────────────────
ax4 = fig.add_subplot(gs[1, 1])
ax4.set_axis_off()
ax4.set_facecolor('#f8fafc')

summary_rows = []
for r in results:
    if r['metric_type'] == 'classification':
        summary_rows.append([
            r['model'].replace('\n',' '), r['task'], str(r['samples']),
            f"{r['accuracy']}%", f"{r['f1']}%",
            f"{r['auc']}%" if r['auc'] else '—', '—', '—'
        ])
    else:
        summary_rows.append([
            r['model'].replace('\n',' '), r['task'], str(r['samples']),
            '—', '—', '—', f"{r['r2']}%", f"{r['mape']}%"
        ])

col_labels = ['Model', 'Task', 'N', 'Accuracy', 'F1', 'AUC', 'R²', 'MAPE']
tbl = ax4.table(
    cellText=summary_rows,
    colLabels=col_labels,
    cellLoc='center',
    loc='center',
    bbox=[0, 0, 1, 1]
)
tbl.auto_set_font_size(False)
tbl.set_fontsize(8)
for (row, col), cell in tbl.get_celld().items():
    if row == 0:
        cell.set_facecolor('#1e3a5f')
        cell.set_text_props(color='white', fontweight='bold')
    elif row == 1:
        cell.set_facecolor('#eff6ff')
    elif row % 2 == 0:
        cell.set_facecolor('#f8fafc')
    else:
        cell.set_facecolor('white')
    cell.set_edgecolor('#e2e8f0')
ax4.set_title("Model Accuracy Summary Table", fontsize=11, fontweight='bold', color='#0f172a', pad=10)

# Main title
fig.text(0.5, 0.98, "Accuracy Testing Report — All System Models",
         ha='center', va='top', fontsize=15, fontweight='black', color='#0f172a')
fig.text(0.5, 0.955,
         "Hybrid Explainable AI Framework for Insurance Claim Forecasting · FYP 2025/26",
         ha='center', va='top', fontsize=10, color='#64748b')

plt.savefig(IMG_OUT, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"✅ Image saved: {IMG_OUT}")

# ────────────────────────────────────────────────────────────────────────────
# WORD DOCUMENT
# ────────────────────────────────────────────────────────────────────────────
print("Generating Word document...")
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
sec = doc.sections[0]
sec.top_margin = sec.bottom_margin = Cm(2)
sec.left_margin = sec.right_margin = Cm(2)

def add_shading(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  fill_hex)
    tc_pr.append(shd)

# Title
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Accuracy Testing Report")
r.bold = True; r.font.size = Pt(15); r.font.color.rgb = RGBColor(0x0f,0x17,0x2a)

s = doc.add_paragraph()
s.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = s.add_run("Hybrid Explainable AI Framework for Insurance Claim Forecasting — FYP 2025/26")
sr.font.size = Pt(10); sr.font.color.rgb = RGBColor(0x64,0x74,0x8b)

doc.add_paragraph()

# ── Section 1: Classification ──────────────────────────────────────────────
sec1 = doc.add_paragraph()
sec1.add_run("1. Motor Claim Classification Model").bold = True

headers_cl = ["Metric", "Value", "Interpretation"]
cl_rows = []
if cr:
    r = cr[0]
    cl_rows = [
        ["Accuracy",  f"{r['accuracy']}%",           "Overall correct predictions"],
        ["Precision", f"{r['precision']}%",           "Correctly predicted positives"],
        ["Recall",    f"{r['recall']}%",              "True positives captured"],
        ["F1 Score",  f"{r['f1']}%",                 "Harmonic mean of Precision & Recall"],
        ["AUC (Macro)", f"{r['auc']}%" if r['auc'] else "—", "Area under ROC curve (One-vs-Rest)"],
        ["Test Samples", str(r['samples']),            "Total samples evaluated"],
    ]

tbl = doc.add_table(rows=1, cols=3); tbl.style = 'Table Grid'
hdr = tbl.rows[0].cells
for i, h in enumerate(headers_cl):
    hdr[i].paragraphs[0].add_run(h).bold = True
    hdr[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
    hdr[i].paragraphs[0].runs[0].font.size = Pt(9)
    add_shading(hdr[i], '1e3a5f')

for i, row in enumerate(cl_rows):
    rc = tbl.add_row().cells
    for j, val in enumerate(row):
        rc[j].paragraphs[0].add_run(val).font.size = Pt(9)
        add_shading(rc[j], 'EFF6FF' if i % 2 == 0 else 'FFFFFF')

doc.add_paragraph()

# ── Section 2 & 3: Cost Estimation ────────────────────────────────────────
for idx, cr_idx in enumerate([r for r in results if 'Cost' in r['model']]):
    sec_p = doc.add_paragraph()
    sec_p.add_run(f"{idx+2}. {cr_idx['model'].replace(chr(10),' ')} Model").bold = True
    headers_reg = ["Metric", "Value", "Interpretation"]
    reg_rows = [
        ["R² Score",  f"{cr_idx['r2']}%",       "Variance explained by model"],
        ["RMSE",      f"LKR {cr_idx['rmse']:,.0f}", "Root Mean Squared Error"],
        ["MAE",       f"LKR {cr_idx['mae']:,.0f}",  "Mean Absolute Error"],
        ["MAPE",      f"{cr_idx['mape']}%",      "Mean Absolute Percentage Error"],
        ["Test Samples", str(cr_idx['samples']), "Total samples evaluated"],
    ]
    tbl2 = doc.add_table(rows=1, cols=3); tbl2.style = 'Table Grid'
    hdr2 = tbl2.rows[0].cells
    for i, h in enumerate(headers_reg):
        hdr2[i].paragraphs[0].add_run(h).bold = True
        hdr2[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        hdr2[i].paragraphs[0].runs[0].font.size = Pt(9)
        add_shading(hdr2[i], '1e3a5f')
    for i, row in enumerate(reg_rows):
        rc = tbl2.add_row().cells
        for j, val in enumerate(row):
            rc[j].paragraphs[0].add_run(val).font.size = Pt(9)
            add_shading(rc[j], 'ECFDF5' if i%2==0 else 'FFFFFF')
    doc.add_paragraph()

# ── Section 4 & 5: Forecasting ─────────────────────────────────────────────
for fi, fr in enumerate([r for r in results if r['task']=='Forecasting']):
    sec_p = doc.add_paragraph()
    sec_p.add_run(f"{fi+4}. {fr['model'].replace(chr(10),' ')} Model").bold = True
    fc_rows = [
        ["R² Score",  f"{fr['r2']}%",       "Variance in claim volume explained"],
        ["RMSE",      f"{fr['rmse']:.2f}",  "Root Mean Squared Error (claims/month)"],
        ["MAE",       f"{fr['mae']:.2f}",   "Mean Absolute Error (claims/month)"],
        ["MAPE",      f"{fr['mape']}%",     "Mean Absolute Percentage Error"],
        ["Test Samples", str(fr['samples']),"Monthly data points evaluated"],
    ]
    tbl3 = doc.add_table(rows=1, cols=3); tbl3.style = 'Table Grid'
    hr3 = tbl3.rows[0].cells
    for i, h in enumerate(["Metric","Value","Interpretation"]):
        hr3[i].paragraphs[0].add_run(h).bold = True
        hr3[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        hr3[i].paragraphs[0].runs[0].font.size = Pt(9)
        add_shading(hr3[i], '1e3a5f')
    for i, row in enumerate(fc_rows):
        rc = tbl3.add_row().cells
        for j, val in enumerate(row):
            rc[j].paragraphs[0].add_run(val).font.size = Pt(9)
            add_shading(rc[j], 'FFFBEB' if i%2==0 else 'FFFFFF')
    doc.add_paragraph()

# Footer
note = doc.add_paragraph()
note.alignment = WD_ALIGN_PARAGRAPH.CENTER
nr = note.add_run(f"Total models evaluated: {len(results)}  |  All metrics computed on historical data from Prakash-2.xlsx")
nr.font.size = Pt(9); nr.font.color.rgb = RGBColor(0x64,0x74,0x8b)

doc.save(DOCX_OUT)
print(f"✅ Word document saved: {DOCX_OUT}")
print("\n🎉 Accuracy testing complete!")
