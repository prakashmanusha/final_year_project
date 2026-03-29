"""
performance_testing.py
Performance testing for the Hybrid Explainable AI Framework.
Tests all API endpoints for:
  - Average Response Time (ms)
  - Min / Max Response Time (ms)
  - Throughput (requests/sec)
  - Concurrent Load (5 simultaneous users)
  - Pass/Fail status (threshold: < 3000 ms)

Outputs:
  performance_testing_report.png   — bar chart visual
  performance_testing_report.docx  — Word document table
"""

import time, statistics, requests, warnings
import concurrent.futures
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

warnings.filterwarnings('ignore')

PYTHON_BASE = "http://localhost:5000"
JAVA_BASE   = "http://localhost:8080"
RUNS        = 5          # repeated calls per endpoint
CONCURRENCY = 5          # simultaneous users for load test
THRESHOLD   = 3000       # ms — max acceptable response time
IMG_OUT     = '/Users/prakashmanusha/Documents/fyp project/MODEL/performance_testing_report.png'
DOCX_OUT    = '/Users/prakashmanusha/Documents/fyp project/MODEL/performance_testing_report.docx'

# ── Endpoint definitions ───────────────────────────────────────────────────────
endpoints = [
    # (Label, Method, URL, Payload, Layer)
    ("Health Check",             "GET",  f"{PYTHON_BASE}/health",           None,   "Python Flask"),
    ("Motor Forecast",           "POST", f"{PYTHON_BASE}/motor/forecast",
     {"months": 6}, "Python Flask"),
    ("Motor Cost Estimation",    "POST", f"{PYTHON_BASE}/motor/cost",
     {"policyClass": "A", "cause": "ACCIDENT", "damageType": "FRONT BUFFER"}, "Python Flask"),
    ("Motor Classification",     "POST", f"{PYTHON_BASE}/motor/classify",
     {"policyClass": "A", "cause": "ACCIDENT", "claimAmount": 5000}, "Python Flask"),
    ("Non-Motor Cost Est.",      "POST", f"{PYTHON_BASE}/non-motor/cost",
     {"cause": "FIRE", "claimAmount": 15000}, "Python Flask"),
    ("Non-Motor Forecast",       "POST", f"{PYTHON_BASE}/non-motor/forecast",
     {"months": 6}, "Python Flask"),
    ("XAI Global Explain",       "POST", f"{PYTHON_BASE}/xai/explain",
     {"model": "motor_cost", "policyClass": "A", "cause": "ACCIDENT", "damageType": "FRONT BUFFER"}, "Python Flask"),
    ("Confusion Matrix",         "GET",  f"{PYTHON_BASE}/model/confusion-matrix", None, "Python Flask"),
    ("Reports Generate",         "POST", f"{PYTHON_BASE}/reports/generate",
     {"claimType": "All", "startDate": "2020-01-01", "endDate": "2023-12-31", "reportType": "Monthly Summary"}, "Python Flask"),

    ("Java – Dashboard Stats",   "GET",  f"{JAVA_BASE}/api/dashboard/stats",       None, "Java Spring Boot"),
    ("Java – Motor Forecast",    "POST", f"{JAVA_BASE}/api/forecast/motor",
     {"months": 6}, "Java Spring Boot"),
    ("Java – Motor Cost",        "POST", f"{JAVA_BASE}/api/cost/motor",
     {"policyClass": "A", "cause": "ACCIDENT", "damageType": "FRONT BUFFER"}, "Java Spring Boot"),
    ("Java – Classification",    "POST", f"{JAVA_BASE}/api/classification/motor",
     {"policyClass": "A", "cause": "ACCIDENT", "claimAmount": 5000}, "Java Spring Boot"),
    ("Java – XAI Explain",       "POST", f"{JAVA_BASE}/api/xai/explain",
     {"model": "motor_cost", "policyClass": "A", "cause": "ACCIDENT", "damageType": "FRONT BUFFER"}, "Java Spring Boot"),
    ("Java – Confusion Matrix",  "GET",  f"{JAVA_BASE}/api/xai/confusion-matrix",  None, "Java Spring Boot"),
    ("Java – Reports",           "POST", f"{JAVA_BASE}/api/reports/generate",
     {"claimType": "All", "startDate": "2020-01-01", "endDate": "2023-12-31", "reportType": "Monthly Summary"}, "Java Spring Boot"),
]

def call_endpoint(method, url, payload):
    """Make a single HTTP call and return elapsed ms, status code."""
    try:
        t0 = time.perf_counter()
        if method == "GET":
            r = requests.get(url, timeout=30)
        else:
            r = requests.post(url, json=payload, timeout=30)
        elapsed = (time.perf_counter() - t0) * 1000
        return elapsed, r.status_code
    except Exception as e:
        return None, str(e)

results = []
print(f"\n{'='*70}")
print(f"  PERFORMANCE TESTING — {len(endpoints)} endpoints  ×  {RUNS} runs  ×  {CONCURRENCY} concurrent users")
print(f"{'='*70}\n")

for label, method, url, payload, layer in endpoints:
    print(f"  Testing: {label:<35}", end='', flush=True)
    times_seq = []
    errors    = 0

    # Sequential repeated calls
    for _ in range(RUNS):
        ms, code = call_endpoint(method, url, payload)
        if ms is not None and isinstance(code, int) and code < 500:
            times_seq.append(ms)
        else:
            errors += 1
        time.sleep(0.1)

    # Concurrent load test
    concurrent_times = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
        futures = [ex.submit(call_endpoint, method, url, payload) for _ in range(CONCURRENCY)]
        for f in concurrent.futures.as_completed(futures):
            ms, code = f.result()
            if ms is not None:
                concurrent_times.append(ms)

    if times_seq:
        avg_ms    = statistics.mean(times_seq)
        min_ms    = min(times_seq)
        max_ms    = max(times_seq)
        std_ms    = statistics.stdev(times_seq) if len(times_seq) > 1 else 0
        tput      = round(1000 / avg_ms, 2) if avg_ms > 0 else 0
        conc_avg  = round(statistics.mean(concurrent_times), 1) if concurrent_times else None
        status    = "Pass" if avg_ms < THRESHOLD else "Fail"
    else:
        avg_ms = min_ms = max_ms = std_ms = tput = 0
        conc_avg = None
        status = "Error"

    row = {
        'label':     label,
        'layer':     layer,
        'method':    method,
        'avg_ms':    round(avg_ms, 1),
        'min_ms':    round(min_ms, 1) if times_seq else 0,
        'max_ms':    round(max_ms, 1) if times_seq else 0,
        'std_ms':    round(std_ms, 1),
        'tput':      tput,
        'conc_avg':  conc_avg,
        'errors':    errors,
        'status':    status,
    }
    results.append(row)

    flag = "✅" if status == "Pass" else ("❌" if status == "Fail" else "⚠️")
    print(f"avg={avg_ms:7.1f}ms  tput={tput:5.2f} req/s  {flag} {status}")

print(f"\n{'='*70}")
passed = sum(1 for r in results if r['status'] == 'Pass')
failed = sum(1 for r in results if r['status'] == 'Fail')
errors = sum(1 for r in results if r['status'] == 'Error')
print(f"  Results: {passed} Passed  |  {failed} Slow  |  {errors} Error")
print(f"{'='*70}\n")

# ── VISUALISATION ─────────────────────────────────────────────────────────────
print("Generating performance report image...")
fig = plt.figure(figsize=(16, 12), facecolor='#f8fafc')
gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.35)

BLUE  = '#2563eb'; GREEN = '#059669'; RED = '#dc2626'; AMBER = '#d97706'
SLATE = '#64748b'

def status_color(s):
    return {'Pass': GREEN, 'Fail': RED, 'Error': AMBER}.get(s, SLATE)

labels_all = [r['label'] for r in results]
avgs_all   = [r['avg_ms'] for r in results]
colors_all = [status_color(r['status']) for r in results]

# ── Panel A: Avg response time bar chart (all endpoints) ─────────────────────
ax1 = fig.add_subplot(gs[0, :])   # full width top
ax1.set_facecolor('#f8fafc')

y_pos = range(len(labels_all))
bars = ax1.barh(y_pos, avgs_all, color=colors_all, height=0.6, edgecolor='white')
for bar, val, r in zip(bars, avgs_all, results):
    ax1.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
             f'{val:.0f}ms', va='center', fontsize=8, fontweight='bold', color='#1e293b')

ax1.axvline(THRESHOLD, color=RED, linestyle='--', linewidth=1.5, alpha=0.7,
            label=f'Threshold ({THRESHOLD}ms)')
ax1.set_yticks(y_pos)
ax1.set_yticklabels(labels_all, fontsize=8.5)
ax1.set_xlabel('Average Response Time (ms)', fontsize=10, color=SLATE)
ax1.set_title('API Endpoint Response Times (Average over 5 runs)', fontsize=12, fontweight='bold', color='#0f172a')
ax1.legend(fontsize=9)
ax1.grid(axis='x', color='#e2e8f0', linewidth=0.7); ax1.set_axisbelow(True)
for sp in ax1.spines.values(): sp.set_edgecolor('#e2e8f0')

# Colour legend
legend_patches = [
    mpatches.Patch(facecolor=GREEN,  label='Pass (< 3s)'),
    mpatches.Patch(facecolor=RED,    label='Fail (≥ 3s)'),
    mpatches.Patch(facecolor=AMBER,  label='Error'),
]
ax1.legend(handles=legend_patches + [plt.Line2D([0],[0], color=RED, linestyle='--', linewidth=1.5, label=f'Threshold ({THRESHOLD}ms)')],
           fontsize=8.5, frameon=True, loc='lower right')

# ── Panel B: Throughput bar chart (req/s) ────────────────────────────────────
ax2 = fig.add_subplot(gs[1, 0])
ax2.set_facecolor('#f8fafc')
tput_vals  = [r['tput'] for r in results]
short_lbls = [r['label'][:20] for r in results]
bars2 = ax2.bar(range(len(results)), tput_vals, color=[status_color(r['status']) for r in results],
                width=0.65, edgecolor='white')
for bar, val in zip(bars2, tput_vals):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
             f'{val:.1f}', ha='center', fontsize=7, fontweight='bold', color='#1e293b')
ax2.set_xticks(range(len(results)))
ax2.set_xticklabels(short_lbls, rotation=60, ha='right', fontsize=7)
ax2.set_ylabel('Throughput (req/s)', fontsize=9, color=SLATE)
ax2.set_title('Throughput per Endpoint', fontsize=11, fontweight='bold', color='#0f172a')
ax2.grid(axis='y', color='#e2e8f0', linewidth=0.7); ax2.set_axisbelow(True)
for sp in ax2.spines.values(): sp.set_edgecolor('#e2e8f0')

# ── Panel C: Summary stats table ──────────────────────────────────────────────
ax3 = fig.add_subplot(gs[1, 1])
ax3.set_axis_off()

summary_data = [
    [r['label'][:24], f"{r['avg_ms']:.0f}", f"{r['min_ms']:.0f}",
     f"{r['max_ms']:.0f}", f"{r['tput']:.1f}", r['status']]
    for r in results
]
col_labels = ['Endpoint', 'Avg(ms)', 'Min(ms)', 'Max(ms)', 'Tput\n(r/s)', 'Status']
tbl = ax3.table(
    cellText=summary_data,
    colLabels=col_labels,
    cellLoc='center',
    loc='center',
    bbox=[0, 0, 1, 1]
)
tbl.auto_set_font_size(False)
tbl.set_fontsize(7)
for (row, col), cell in tbl.get_celld().items():
    if row == 0:
        cell.set_facecolor('#1e3a5f')
        cell.set_text_props(color='white', fontweight='bold')
    else:
        r = results[row - 1] if row - 1 < len(results) else None
        if col == 5 and r:
            sc = {'Pass': '#d1fae5', 'Fail': '#fee2e2', 'Error': '#fef3c7'}.get(r['status'], 'white')
            cell.set_facecolor(sc)
        elif row % 2 == 0:
            cell.set_facecolor('#f8fafc')
        else:
            cell.set_facecolor('white')
    cell.set_edgecolor('#e2e8f0')
ax3.set_title('Performance Summary', fontsize=11, fontweight='bold', color='#0f172a', pad=8)

fig.text(0.5, 0.98, 'Performance Testing Report — All System Endpoints',
         ha='center', va='top', fontsize=14, fontweight='black', color='#0f172a')
fig.text(0.5, 0.955,
         f'Hybrid Explainable AI Framework · FYP 2025/26 · Threshold: {THRESHOLD}ms · {RUNS} runs · {CONCURRENCY} concurrent users',
         ha='center', va='top', fontsize=9.5, color=SLATE)

plt.savefig(IMG_OUT, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"✅ Image saved: {IMG_OUT}")

# ── WORD DOCUMENT ─────────────────────────────────────────────────────────────
print("Generating Word document...")

def add_shd(cell, hex_fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_fill)
    tc_pr.append(shd)

doc = Document()
sec = doc.sections[0]
sec.top_margin = sec.bottom_margin = Cm(2)
sec.left_margin = sec.right_margin = Cm(2)

t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
tr = t.add_run("Performance Testing Report")
tr.bold = True; tr.font.size = Pt(15); tr.font.color.rgb = RGBColor(0x0f,0x17,0x2a)

s = doc.add_paragraph(); s.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = s.add_run("Hybrid Explainable AI Framework for Insurance Claim Forecasting — FYP 2025/26")
sr.font.size = Pt(10); sr.font.color.rgb = RGBColor(0x64,0x74,0x8b)

doc.add_paragraph()

# Config note
cfg = doc.add_paragraph()
cfg_r = cfg.add_run(
    f"Test Configuration:  {RUNS} sequential runs per endpoint  |  "
    f"{CONCURRENCY} concurrent users (load test)  |  "
    f"Acceptance Threshold: < {THRESHOLD} ms  |  "
    f"Total Endpoints: {len(endpoints)}"
)
cfg_r.font.size = Pt(9); cfg_r.font.color.rgb = RGBColor(0x47,0x55,0x69)
cfg_r.italic = True
doc.add_paragraph()

headers = ["#", "Endpoint", "Layer", "Method", "Avg (ms)", "Min (ms)",
           "Max (ms)", "Std Dev", "Throughput\n(req/s)", "Concurrent\nAvg (ms)", "Status"]
col_w = [Cm(0.7), Cm(4.0), Cm(2.8), Cm(1.5), Cm(1.5), Cm(1.5),
         Cm(1.5), Cm(1.5), Cm(1.8), Cm(2.0), Cm(1.5)]

tbl = doc.add_table(rows=1, cols=len(headers))
tbl.style = 'Table Grid'
hdr_row = tbl.rows[0].cells
for i, h in enumerate(headers):
    hdr_row[i].paragraphs[0].add_run(h).bold = True
    hdr_row[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
    hdr_row[i].paragraphs[0].runs[0].font.size = Pt(8)
    hdr_row[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_shd(hdr_row[i], '1e3a5f')

ROW_COLORS = {
    'Pass':  'D1FAE5',
    'Fail':  'FEE2E2',
    'Error': 'FEF3C7',
}

for i, r in enumerate(results):
    rc = tbl.add_row().cells
    bg = ROW_COLORS.get(r['status'], 'F8FAFC') if r['status'] in ROW_COLORS else ('F8FAFC' if i%2==0 else 'FFFFFF')
    row_data = [
        str(i+1), r['label'], r['layer'], r['method'],
        f"{r['avg_ms']:.0f}", f"{r['min_ms']:.0f}", f"{r['max_ms']:.0f}",
        f"±{r['std_ms']:.0f}", f"{r['tput']:.2f}",
        f"{r['conc_avg']:.0f}" if r['conc_avg'] else "—",
        r['status']
    ]
    for j, val in enumerate(row_data):
        rc[j].paragraphs[0].add_run(val).font.size = Pt(8)
        rc[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        sc = bg
        if j == 10:  # Status column
            sc = ROW_COLORS.get(r['status'], 'FFFFFF')
        add_shd(rc[j], sc)
        if j == 10:
            fc = {'Pass': RGBColor(0x05,0x96,0x69), 'Fail': RGBColor(0xdc,0x26,0x26),
                  'Error': RGBColor(0xd9,0x77,0x06)}.get(r['status'], RGBColor(0,0,0))
            rc[j].paragraphs[0].runs[0].font.color.rgb = fc
            rc[j].paragraphs[0].runs[0].bold = True

doc.add_paragraph()
summary_p = doc.add_paragraph()
summary_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
summary_r = summary_p.add_run(
    f"Total: {len(results)} endpoints tested  |  "
    f"✅ Passed: {passed}  |  ❌ Slow/Failed: {failed}  |  ⚠️ Errors: {errors}  |  "
    f"Threshold: < {THRESHOLD} ms"
)
summary_r.bold = True; summary_r.font.size = Pt(10)
summary_r.font.color.rgb = RGBColor(0x0f,0x17,0x2a)

doc.save(DOCX_OUT)
print(f"✅ Word document saved: {DOCX_OUT}")
print(f"\n🎉 Performance testing complete!  {passed}/{len(results)} endpoints passed.")
