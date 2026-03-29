import React, { useState, useRef } from 'react';
import axios from 'axios';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts';
import { FaFileDownload, FaFilePdf, FaFileCsv, FaSpinner, FaChartBar, FaExclamationTriangle, FaCheckCircle, FaTable } from 'react-icons/fa';
import ConfusionMatrixHeatmap from '../../components/ConfusionMatrixHeatmap';
import './Reports.css';

const COLORS = ['#2563eb', '#7c3aed', '#10b981', '#f59e0b', '#ef4444'];

const Reports = () => {
    const [formData, setFormData] = useState({
        reportType: 'Monthly Summary',
        startDate: '',
        endDate: '',
        claimType: 'All',
        includeXAI: false,
        fileFormat: 'PDF'
    });

    const [loading, setLoading] = useState(false);
    const [reportData, setReportData] = useState(null);
    const [cmData, setCmData] = useState(null);
    const [error, setError] = useState(null);
    const printRef = useRef(null);

    const handleChange = (e) => {
        const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
        setFormData({ ...formData, [e.target.name]: value });
    };

    const handleGenerate = async () => {
        setLoading(true);
        setError(null);
        setReportData(null);
        setCmData(null);
        try {
            const [reportResp, cmResp] = await Promise.all([
                axios.post('http://localhost:8080/api/reports/generate', formData),
                formData.includeXAI ? axios.get('http://localhost:8080/api/xai/confusion-matrix') : Promise.resolve(null)
            ]);
            setReportData(reportResp.data);
            if (cmResp) setCmData(cmResp.data);
            if (formData.fileFormat === 'CSV') {
                downloadCSV(reportResp.data);
            }
        } catch (err) {
            console.error('Report generation failed:', err);
            setError(err.response?.data?.error || 'Failed to generate report. Please check your date range and try again.');
        }
        setLoading(false);
    };

    const downloadCSV = (data) => {
        const { records, metadata, reportType, claimType } = data;
        const header = ['#', 'Category', 'Cause', 'Date', 'Claim Amount (LKR)'];
        const rows = records.map((r, i) => [
            i + 1,
            r.category || '-',
            r.cause || '-',
            r.date || '-',
            r.amount != null ? r.amount.toFixed(2) : '-'
        ]);

        const metaRows = [
            ['Report Type', reportType],
            ['Claim Type', claimType],
            ['Total Claims', metadata.totalClaims],
            ['Total Cost (LKR)', metadata.totalCost.toFixed(2)],
            ['Average Cost (LKR)', metadata.avgCost.toFixed(2)],
            ['High-Risk Claims', metadata.highRiskCount],
            [],
            header,
            ...rows
        ];

        const csvContent = 'data:text/csv;charset=utf-8,' +
            metaRows.map(r => r.join(',')).join('\n');

        const link = document.createElement('a');
        link.setAttribute('href', encodeURI(csvContent));
        link.setAttribute('download', `${reportType.replace(/\s+/g, '_')}_report.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    const handlePDFPrint = () => {
        window.print();
    };

    const fmt = (n) => n?.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 }) ?? '--';
    const fmtLKR = (n) => `LKR ${fmt(n)}`;

    return (
        <div className="reports-wrapper">
            <div className="reports-header">
                <h1 className="reports-title">Reports &amp; Export</h1>
                <p className="reports-subtitle">Generate and download data-driven insurance analytics reports.</p>
            </div>

            <div className="reports-grid">
                {/* Control Panel */}
                <div className="reports-controls-card no-print">
                    <h3 className="reports-card-title">Report Configuration</h3>

                    <div className="form-group">
                        <label className="form-label">Report Type</label>
                        <select className="form-control" name="reportType" value={formData.reportType} onChange={handleChange}>
                            <option>Monthly Summary</option>
                            <option>Risk Assessment</option>
                            <option>Model Auditing</option>
                            <option>Regulatory Compliance</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Claim Type</label>
                        <select className="form-control" name="claimType" value={formData.claimType} onChange={handleChange}>
                            <option value="All">All Types</option>
                            <option value="Motor">Motor</option>
                            <option value="Non Motor">Non Motor</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Date Range (optional)</label>
                        <div className="date-range-row">
                            <input type="date" className="form-control date-input" name="startDate" value={formData.startDate} onChange={handleChange} placeholder="Start date" />
                            <span className="date-separator">to</span>
                            <input type="date" className="form-control date-input" name="endDate" value={formData.endDate} onChange={handleChange} placeholder="End date" />
                        </div>
                    </div>

                    <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: '0.75rem' }}>
                        <input type="checkbox" id="includeXAI" name="includeXAI" checked={formData.includeXAI} onChange={handleChange} style={{ width: 18, height: 18 }} />
                        <label htmlFor="includeXAI" className="form-label" style={{ marginBottom: 0, cursor: 'pointer' }}>Include XAI Insights</label>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Export Format</label>
                        <div style={{ display: 'flex', gap: '1rem' }}>
                            <label className="format-radio">
                                <input type="radio" name="fileFormat" value="PDF" checked={formData.fileFormat === 'PDF'} onChange={handleChange} />
                                <FaFilePdf style={{ color: '#ef4444', marginLeft: '0.5rem', marginRight: '0.35rem' }} /> PDF
                            </label>
                            <label className="format-radio">
                                <input type="radio" name="fileFormat" value="CSV" checked={formData.fileFormat === 'CSV'} onChange={handleChange} />
                                <FaFileCsv style={{ color: '#10b981', marginLeft: '0.5rem', marginRight: '0.35rem' }} /> CSV
                            </label>
                        </div>
                    </div>

                    <button className="btn-generate" onClick={handleGenerate} disabled={loading}>
                        {loading
                            ? <><FaSpinner className="spinner" style={{ marginRight: '0.5rem' }} />Generating...</>
                            : <><FaFileDownload style={{ marginRight: '0.5rem' }} />Generate Report</>}
                    </button>

                    {reportData && formData.fileFormat === 'PDF' && (
                        <button className="btn-print" onClick={handlePDFPrint}>
                            <FaFilePdf style={{ marginRight: '0.5rem' }} />Save as PDF
                        </button>
                    )}
                </div>

                {/* Results Panel */}
                <div className="reports-results-area" ref={printRef}>
                    {error && (
                        <div className="error-banner">
                            <FaExclamationTriangle style={{ marginRight: '0.75rem', flexShrink: 0 }} />
                            {error}
                        </div>
                    )}

                    {!reportData && !loading && !error && (
                        <div className="reports-placeholder">
                            <FaChartBar style={{ fontSize: '3.5rem', color: '#cbd5e1', marginBottom: '1rem' }} />
                            <p>Configure your report options and click <strong>Generate Report</strong></p>
                            <p style={{ fontSize: '0.875rem', color: '#94a3b8', marginTop: '0.5rem' }}>Your report will appear here with live data from the insurance dataset.</p>
                        </div>
                    )}

                    {reportData && (
                        <div className="report-output">
                            {/* Print Header */}
                            <div className="print-header">
                                <h2>{reportData.reportType}</h2>
                                <p>Hybrid Explainable AI Framework — Insurance Analytics</p>
                                <p>Generated: {new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })}</p>
                            </div>

                            {/* KPI Cards */}
                            <div className="kpi-grid">
                                <div className="kpi-card kpi-blue">
                                    <div className="kpi-label">Total Claims</div>
                                    <div className="kpi-value">{fmt(reportData.metadata.totalClaims)}</div>
                                </div>
                                <div className="kpi-card kpi-purple">
                                    <div className="kpi-label">Total Cost</div>
                                    <div className="kpi-value">{fmtLKR(reportData.metadata.totalCost)}</div>
                                </div>
                                <div className="kpi-card kpi-green">
                                    <div className="kpi-label">Average Cost / Claim</div>
                                    <div className="kpi-value">{fmtLKR(reportData.metadata.avgCost)}</div>
                                </div>
                                <div className="kpi-card kpi-red">
                                    <div className="kpi-label">High-Risk Claims</div>
                                    <div className="kpi-value"><FaExclamationTriangle style={{ marginRight:'0.4rem', fontSize:'1.1rem' }} />{fmt(reportData.metadata.highRiskCount)}</div>
                                </div>
                            </div>

                            {/* Cause Distribution Chart */}
                            {reportData.metadata.topCauses && reportData.metadata.topCauses.length > 0 && (
                                <div className="reports-chart-card">
                                    <h4 className="chart-title">Top Claim Causes</h4>
                                    <div style={{ height: 260 }}>
                                        <ResponsiveContainer width="100%" height="100%">
                                            <BarChart data={reportData.metadata.topCauses} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
                                                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                                                <XAxis dataKey="cause" tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} />
                                                <YAxis tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} />
                                                <Tooltip contentStyle={{ backgroundColor: '#fff', borderColor: '#e2e8f0', borderRadius: '8px' }} />
                                                <Bar dataKey="count" radius={[6, 6, 0, 0]} name="Claims">
                                                    {reportData.metadata.topCauses.map((_, index) => (
                                                        <Cell key={index} fill={COLORS[index % COLORS.length]} />
                                                    ))}
                                                </Bar>
                                            </BarChart>
                                        </ResponsiveContainer>
                                    </div>
                                </div>
                            )}

                            {/* Claims Data Table */}
                            <div className="reports-chart-card">
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                                    <h4 className="chart-title" style={{ marginBottom: 0 }}>Claim Records Sample</h4>
                                    <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Showing {reportData.records.length} of {reportData.metadata.totalClaims}</span>
                                </div>
                                <div style={{ overflowX: 'auto' }}>
                                    <table className="report-table">
                                        <thead>
                                            <tr>
                                                <th>#</th>
                                                <th>Category</th>
                                                <th>Cause</th>
                                                <th>Date</th>
                                                <th>Claim Amount (LKR)</th>
                                                <th>Risk Level</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {reportData.records.map((r, i) => (
                                                <tr key={i}>
                                                    <td>{i + 1}</td>
                                                    <td><span className="badge badge-blue">{r.category || '-'}</span></td>
                                                    <td>{r.cause || '-'}</td>
                                                    <td>{r.date || '-'}</td>
                                                    <td style={{ fontWeight: 600 }}>{fmtLKR(r.amount)}</td>
                                                    <td>
                                                        {r.amount > 1_000_000
                                                            ? <span className="badge badge-red">High Risk</span>
                                                            : r.amount > 200_000
                                                                ? <span className="badge badge-yellow">Medium</span>
                                                                : <span className="badge badge-green"><FaCheckCircle style={{ marginRight: '0.3rem' }} />Low</span>}
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                            {/* Confusion Matrix Section (when Include XAI Insights is checked) */}
                            {cmData && !cmData.error && (
                                <div className="reports-chart-card" style={{ pageBreakBefore: 'always' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem', paddingBottom: '0.75rem', borderBottom: '1px solid #f1f5f9' }}>
                                        <FaTable style={{ color: '#2563eb', fontSize: '1.1rem' }} />
                                        <h4 className="chart-title" style={{ margin: 0 }}>AI Model Evaluation — Confusion Matrix</h4>
                                        <span className="badge badge-blue" style={{ marginLeft: 'auto' }}>Motor Classification Model</span>
                                    </div>

                                    {/* CM Metric Row */}
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '0.75rem', marginBottom: '1.5rem' }}>
                                        {[
                                            { label: 'Accuracy', value: `${cmData.accuracy}%`, bg: '#eff6ff', color: '#2563eb' },
                                            { label: 'Precision', value: `${cmData.precision}%`, bg: '#f5f3ff', color: '#7c3aed' },
                                            { label: 'Recall', value: `${cmData.recall}%`, bg: '#ecfdf5', color: '#059669' },
                                            { label: 'Test Samples', value: cmData.totalSamples?.toLocaleString(), bg: '#fffbeb', color: '#d97706' },
                                        ].map((m, i) => (
                                            <div key={i} style={{ background: m.bg, border: `1px solid ${m.color}30`, borderRadius: 10, padding: '0.9rem 1rem', textAlign: 'center' }}>
                                                <div style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: m.color, fontWeight: 700, letterSpacing: '0.05em', marginBottom: '0.35rem' }}>{m.label}</div>
                                                <div style={{ fontSize: '1.4rem', fontWeight: 800, color: m.color }}>{m.value ?? '--'}</div>
                                            </div>
                                        ))}
                                    </div>

                                    {/* Heatmap SVG */}
                                    <ConfusionMatrixHeatmap
                                        labels={cmData.labels}
                                        matrix={cmData.matrix}
                                        accuracy={cmData.accuracy}
                                        precision={cmData.precision}
                                        recall={cmData.recall}
                                        totalSamples={cmData.totalSamples}
                                    />

                                    <p style={{ textAlign: 'center', marginTop: '1rem', fontSize: '0.78rem', color: '#94a3b8' }}>
                                        🟢 Diagonal = correct predictions &nbsp;|&nbsp; 🔴 Off-diagonal = misclassifications &nbsp;|&nbsp; Top-8 most frequent damage classes
                                    </p>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Reports;
