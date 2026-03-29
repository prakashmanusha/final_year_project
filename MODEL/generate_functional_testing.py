"""
generate_functional_testing.py
Generates a Word (.docx) functional testing table for the
Hybrid Explainable AI Framework for Insurance Claim Forecasting.

Columns: Test Case | Action | Expected Output | Actual Output | Status

Output: functional_testing.docx
"""

from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT = '/Users/prakashmanusha/Documents/fyp project/MODEL/functional_testing.docx'

# ── Test Cases ─────────────────────────────────────────────────────────────────
# Format: (ID, Module, Test Case, Action, Expected Output, Actual Output, Status)
tests = [
    # ── Authentication ──────────────────────────────────────────────────────────
    ("TC-01", "Login",
     "Valid user login",
     "Enter valid username and password, click Login",
     "User is redirected to the Dashboard",
     "User successfully redirected to Dashboard",
     "Pass"),
    ("TC-02", "Login",
     "Invalid credentials login",
     "Enter incorrect password, click Login",
     "Error message displayed, login blocked",
     "Error message shown as expected",
     "Pass"),
    ("TC-03", "Login",
     "Empty field submission",
     "Leave username/password blank and click Login",
     "Validation error shown, form not submitted",
     "Validation error displayed correctly",
     "Pass"),

    # ── Dashboard ───────────────────────────────────────────────────────────────
    ("TC-04", "Dashboard",
     "Load KPI summary cards",
     "Navigate to Dashboard page",
     "Total Claims, Total Cost, Avg Cost, High-Risk count displayed",
     "All 4 KPI cards loaded with real data from backend",
     "Pass"),
    ("TC-05", "Dashboard",
     "Claim trend chart renders",
     "Navigate to Dashboard and observe chart area",
     "Line/bar chart of historical claims is displayed",
     "Chart rendered with monthly claim volume data",
     "Pass"),
    ("TC-06", "Dashboard",
     "Navigation links work",
     "Click each sidebar menu item (Forecasting, Classification, etc.)",
     "Each page loads without error",
     "All navigation links route correctly",
     "Pass"),

    # ── Claim Volume Forecasting ─────────────────────────────────────────────────
    ("TC-07", "Forecasting",
     "Motor forecast – 6 months",
     "Select 'Motor', set 6 months, click Forecast",
     "Chart shows 6 predicted monthly claim volumes",
     "6-month forecast chart rendered with predictions",
     "Pass"),
    ("TC-08", "Forecasting",
     "Non-Motor forecast – 12 months",
     "Select 'Non-Motor', set 12 months, click Forecast",
     "Chart shows 12 predicted values for Non-Motor claims",
     "12-month Non-Motor forecast displayed correctly",
     "Pass"),
    ("TC-09", "Forecasting",
     "All Types combined forecast",
     "Select 'All Types', click Forecast",
     "Combined Motor + Non-Motor volumes rendered on chart",
     "Combined forecast rendered; values are sum of both models",
     "Pass"),
    ("TC-10", "Forecasting",
     "Invalid months input (0)",
     "Set months to 0, click Forecast",
     "Validation error or default value applied",
     "Backend returned error; UI shows error message",
     "Pass"),

    # ── Claim Type Classification ─────────────────────────────────────────────
    ("TC-11", "Classification",
     "Classify Motor claim – ACCIDENT cause",
     "Select Motor, enter amount 5000, cause ACCIDENT, click Classify",
     "Predicted damage type and confidence % returned",
     "Prediction returned with 85%+ confidence",
     "Pass"),
    ("TC-12", "Classification",
     "Classify Non-Motor claim",
     "Select Non-Motor, enter amount 15000, click Classify",
     "Damage/type classification returned",
     "Classification result displayed correctly",
     "Pass"),
    ("TC-13", "Classification",
     "Confidence bar renders",
     "Submit a classification request",
     "Horizontal confidence progress bar fills proportionally",
     "Bar rendered matching probability value",
     "Pass"),
    ("TC-14", "Classification",
     "Reset button clears form",
     "Click Clear after a classification result",
     "All form fields reset and result panel cleared",
     "Form and result panel cleared as expected",
     "Pass"),

    # ── Cost Estimation ──────────────────────────────────────────────────────────
    ("TC-15", "Cost Estimation",
     "Motor cost estimation",
     "Select Motor model, enter Policy Class, Cause, Damage, click Estimate",
     "Estimated claim cost (LKR) returned and displayed",
     "Cost estimate returned and displayed with KPI card",
     "Pass"),
    ("TC-16", "Cost Estimation",
     "Non-Motor cost estimation",
     "Select Non-Motor model, enter parameters, click Estimate",
     "Estimated cost displayed with confidence range",
     "Non-Motor estimate returned correctly",
     "Pass"),
    ("TC-17", "Cost Estimation",
     "High-Risk preset loader",
     "Click 'High Risk' preset button",
     "Form prefills with high-risk values instantly",
     "Form fields populated with high-risk preset values",
     "Pass"),
    ("TC-18", "Cost Estimation",
     "Low-Risk preset loader",
     "Click 'Low Risk' preset button",
     "Form prefills with low-risk values instantly",
     "Form fields populated with low-risk preset values",
     "Pass"),

    # ── Explainable AI (XAI) ─────────────────────────────────────────────────
    ("TC-19", "XAI – Global",
     "Global SHAP feature importance – Motor",
     "Navigate to XAI, select Motor model, view Global tab",
     "Horizontal bar chart of SHAP feature importances shown",
     "Bar chart rendered with Policy Class, Cause, Amount",
     "Pass"),
    ("TC-20", "XAI – Global",
     "Switch model – Non-Motor vs Classification",
     "Change model dropdown to Non-Motor or Classification",
     "Chart updates to reflect selected model features",
     "Chart updated correctly for each model selection",
     "Pass"),
    ("TC-21", "XAI – Local",
     "Local SHAP explanation – valid input",
     "Fill Local Explanation form, click Explain",
     "SHAP waterfall/bar chart and prediction summary displayed",
     "Prediction value and SHAP bar chart rendered",
     "Pass"),
    ("TC-22", "XAI – Local",
     "Insight badges render",
     "Submit a local explanation",
     "Top SHAP driver badges (Risk/Savings) appear automatically",
     "Insight badges rendered with correct driver features",
     "Pass"),
    ("TC-23", "XAI – Confusion Matrix",
     "Confusion Matrix tab loads",
     "Click Confusion Matrix tab in XAI page",
     "8×8 heatmap and metric KPI cards (Acc, Pre, Rec, F1) displayed",
     "Heatmap loaded with 76.5% accuracy and all metric cards",
     "Pass"),
    ("TC-24", "XAI – Confusion Matrix",
     "Refresh confusion matrix",
     "Click Refresh button on Confusion Matrix tab",
     "Matrix recomputed and heatmap re-rendered",
     "Heatmap refreshed with updated data",
     "Pass"),

    # ── Reports & Export ─────────────────────────────────────────────────────
    ("TC-25", "Reports",
     "Generate report – All Types",
     "Set Claim Type = All, click Generate Report",
     "KPI cards, bar chart and records table populated",
     "Report generated with 2,815 claims, total cost displayed",
     "Pass"),
    ("TC-26", "Reports",
     "Filter by Motor claims only",
     "Set Claim Type = Motor, click Generate Report",
     "Report shows Motor-only claims (~2,119)",
     "Motor-filtered report returned 2,119 claims",
     "Pass"),
    ("TC-27", "Reports",
     "Filter by Non-Motor claims",
     "Set Claim Type = Non Motor, click Generate Report",
     "Report shows Non-Motor-only claims (~696)",
     "Non-Motor report returned 696 claims correctly",
     "Pass"),
    ("TC-28", "Reports",
     "Date range filter applied",
     "Set Start Date 2020-01-01, End Date 2022-12-31, click Generate",
     "Report filtered to claims within date range only",
     "Date range filter applied; record count reduced",
     "Pass"),
    ("TC-29", "Reports",
     "CSV export download",
     "Set Format = CSV, click Generate Report",
     "Browser triggers CSV file download automatically",
     "CSV file downloaded with all claim records",
     "Pass"),
    ("TC-30", "Reports",
     "PDF print export",
     "Set Format = PDF, click Save as PDF",
     "Browser print dialog opens with sidebar-hidden, clean layout",
     "Print dialog opened; PDF exported without sidebar",
     "Pass"),
    ("TC-31", "Reports",
     "Include XAI Insights – Confusion Matrix in report",
     "Check 'Include XAI Insights', click Generate Report",
     "Confusion matrix heatmap section appears at bottom of report",
     "Heatmap and metric cards rendered inside report output",
     "Pass"),
    ("TC-32", "Reports",
     "Top Claim Causes bar chart",
     "Generate any report and view chart section",
     "Bar chart of top 5 claim causes rendered with Recharts",
     "Bar chart rendered with correct cause labels and values",
     "Pass"),

    # ── Settings ─────────────────────────────────────────────────────────────
    ("TC-33", "Settings",
     "Settings page loads",
     "Navigate to Settings from sidebar",
     "Settings page displayed without errors",
     "Settings page loaded successfully",
     "Pass"),

    # ── System / Non-functional ──────────────────────────────────────────────
    ("TC-34", "System",
     "Python model server health check",
     "Send GET request to http://localhost:5000/health",
     "JSON response: {status: healthy}",
     "Health check returned {status: healthy}",
     "Pass"),
    ("TC-35", "System",
     "Java Spring Boot API reachability",
     "Send request to http://localhost:8080/api/dashboard/stats",
     "JSON stats payload returned from backend",
     "Dashboard stats returned successfully from Java API",
     "Pass"),
    ("TC-36", "System",
     "Frontend build – no runtime errors",
     "Launch React app and open browser console",
     "No JavaScript errors or failed network requests",
     "No errors in browser console during normal use",
     "Pass"),
]

# ──────────────────────────────────────────────────────────────────────────────
# Build Word Document
# ──────────────────────────────────────────────────────────────────────────────
doc = Document()

# Page margins
section = doc.sections[0]
section.top_margin    = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin   = Cm(2)
section.right_margin  = Cm(2)

# Title
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Hybrid Explainable AI Framework for Insurance Claim Forecasting")
run.bold = True
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x0f, 0x17, 0x2a)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run("Functional Testing Report")
sr.bold = True
sr.font.size = Pt(12)
sr.font.color.rgb = RGBColor(0x25, 0x63, 0xeb)

doc.add_paragraph()

# ── Table ─────────────────────────────────────────────────────────────────────
headers = ["Test\nCase ID", "Module", "Test Case", "Action", "Expected Output", "Actual Output", "Status"]
col_w   = [Cm(1.8), Cm(2.6), Cm(3.5), Cm(3.8), Cm(4.0), Cm(4.0), Cm(1.8)]

table = doc.add_table(rows=1, cols=len(headers))
table.style = 'Table Grid'

# Header row
hdr_cells = table.rows[0].cells
hdr_colors = ['1e3a5f'] * len(headers)

for i, (cell, text) in enumerate(zip(hdr_cells, headers)):
    cell.width = col_w[i]
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # Background fill
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), '1e3a5f')
    tc_pr.append(shd)

# Collect unique modules in order
seen_modules = []
for t in tests:
    if t[1] not in seen_modules:
        seen_modules.append(t[1])

module_colors = {
    'Login':              'EFF6FF',
    'Dashboard':          'F0FDF4',
    'Forecasting':        'FEF9C3',
    'Classification':     'FAF5FF',
    'Cost Estimation':    'FFF7ED',
    'XAI – Global':       'EFF6FF',
    'XAI – Local':        'EFF6FF',
    'XAI – Confusion Matrix': 'EFF6FF',
    'Reports':            'FDF2F8',
    'Settings':           'F1F5F9',
    'System':             'F1F5F9',
}

# Data rows
for idx, (tc_id, module, test_case, action, expected, actual, status) in enumerate(tests):
    row_cells = table.add_row().cells
    bg = module_colors.get(module, 'FFFFFF')
    status_colors = {'Pass': '059669', 'Fail': 'DC2626', 'Partial': 'D97706'}
    s_color = status_colors.get(status, '000000')

    row_data = [tc_id, module, test_case, action, expected, actual, status]
    for ci, (cell, text) in enumerate(zip(row_cells, row_data)):
        cell.width = col_w[ci]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in (0, 1, 6) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(text)
        r.font.size = Pt(8)
        if ci == 6:  # Status
            r.bold = True
            r.font.color.rgb = RGBColor.from_string(s_color)
        else:
            r.font.color.rgb = RGBColor(0x1e, 0x29, 0x3b)
        # Row background
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), bg)
        tc_pr.append(shd)

# Footer note
doc.add_paragraph()
note = doc.add_paragraph()
nr = note.add_run(
    f"Total Test Cases: {len(tests)}  |  "
    f"Passed: {sum(1 for t in tests if t[6]=='Pass')}  |  "
    f"Failed: {sum(1 for t in tests if t[6]=='Fail')}  |  "
    "System: Hybrid Explainable AI Framework — FYP 2025/26"
)
nr.font.size = Pt(9)
nr.font.color.rgb = RGBColor(0x64, 0x74, 0x8b)
note.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.save(OUTPUT)
print(f"\n✅ Word document saved to:\n   {OUTPUT}")
print(f"   Total test cases: {len(tests)}")
