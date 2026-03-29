import React, { useState } from 'react';
import axios from 'axios';
import {
    Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, ComposedChart
} from 'recharts';
import { FaBolt, FaRedo, FaChartLine } from 'react-icons/fa';
import './ClaimForecasting.css';

// A realistic subset of historical actuals to visually anchor the generated prediction line graph seamlessly to the machine learning bounds.
const historicalContext = [
    { month: '2023-09', actual: 385, predicted: null, lower: null, upper: null },
    { month: '2023-10', actual: 396, predicted: null, lower: null, upper: null },
    { month: '2023-11', actual: 402, predicted: null, lower: null, upper: null },
    { month: '2023-12', actual: 435, predicted: null, lower: null, upper: null },
    { month: '2024-01', actual: 440, predicted: null, lower: null, upper: null },
    { month: '2024-02', actual: 418, predicted: null, lower: null, upper: null },
    { month: '2024-03', actual: 400, predicted: null, lower: null, upper: null },
    { month: '2024-04', actual: 420, predicted: null, lower: null, upper: null },
    { month: '2024-05', actual: 445, predicted: null, lower: null, upper: null },
    { month: '2024-06', actual: 450, predicted: null, lower: null, upper: null },
];

const ClaimForecasting = () => {
    const [formData, setFormData] = useState({
        startMonth: '2024-07',
        endMonth: '2025-12',
        claimType: 'All',
        modelType: 'LinearRegression'
    });

    const [loading, setLoading] = useState(false);
    const [showResults, setShowResults] = useState(false);
    const [chartData, setChartData] = useState([]);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleGenerate = async () => {
        setLoading(true);

        let safeStart = formData.startMonth;
        let safeEnd = formData.endMonth;
        if (safeStart > safeEnd) {
            safeStart = formData.endMonth;
            safeEnd = formData.startMonth;
        }
        const safePayload = { ...formData, startMonth: safeStart, endMonth: safeEnd };

        try {
            const response = await axios.post('http://localhost:8080/api/forecasting/generate', safePayload);
            
            // Extract the generated ML Prediction Objects safely handling parsing discrepancies
            const forecastPoints = response.data.map(item => {
                let formattedMonth = "";
                if (Array.isArray(item.forecastDate)) {
                    // Java 8 dates default serialization [2024, 7, 1]
                    const year = item.forecastDate[0];
                    const month = item.forecastDate[1].toString().padStart(2, '0');
                    formattedMonth = `${year}-${month}`;
                } else if (typeof item.forecastDate === 'string') {
                    formattedMonth = item.forecastDate.substring(0, 7);
                } else {
                    formattedMonth = "Unknown";
                }
                
                return {
                    month: formattedMonth,
                    actual: null,
                    predicted: item.predictedVolume,
                    lower: item.lowerBound,
                    upper: item.upperBound,
                    range: [item.lowerBound, item.upperBound] // Needed for the Area chart
                };
            });

            // Filter historical actuals so they strictly end before the first forecast month to prevent "data over data" wrapping on the X-axis
            let combinedData = [];
            if (forecastPoints.length > 0) {
                const firstForecastMonth = forecastPoints[0].month;
                combinedData = historicalContext
                    .filter(h => h.month < firstForecastMonth)
                    .map(h => ({ ...h }));
                
                // Bridge the gap linearly to avoid broken visualization drops
                if (combinedData.length > 0) {
                    const lastHistory = combinedData[combinedData.length - 1];
                    lastHistory.predicted = lastHistory.actual; 
                    lastHistory.lower = lastHistory.actual;
                    lastHistory.upper = lastHistory.actual;
                    lastHistory.range = [lastHistory.actual, lastHistory.actual];
                }
            } else {
                combinedData = [...historicalContext];
            }

            setChartData([...combinedData, ...forecastPoints]);
            setShowResults(true);
        } catch (error) {
            console.error("Error generating forecast", error);
            alert(`Failed to communicate with prediction models [${error.message}]. Is backend running?`);
        } finally {
            setLoading(false);
        }
    };

    const handleReset = () => {
        setShowResults(false);
        setChartData([]);
        setFormData({
            startMonth: '2024-07',
            endMonth: '2025-12',
            claimType: 'All',
            modelType: 'LinearRegression'
        });
    };

    return (
        <div className="container forecasting-container">
            <h1 className="page-title">Advanced Volume Forecasting</h1>

            <div className="forecasting-grid">
                <div className="controls-card">
                    <h3>ML Pipeline Configuration</h3>

                    <div className="form-group">
                        <label className="form-label">Forecast Start Month</label>
                        <input
                            type="month"
                            className="form-control"
                            name="startMonth"
                            value={formData.startMonth}
                            onChange={handleChange}
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Forecast End Month</label>
                        <input
                            type="month"
                            className="form-control"
                            name="endMonth"
                            value={formData.endMonth}
                            onChange={handleChange}
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Claim Classification</label>
                        <select className="form-control" name="claimType" value={formData.claimType} onChange={handleChange}>
                            <option value="All">All Types</option>
                            <option value="Motor">Motor Coverage</option>
                            <option value="Non Motor">Non-Motor Coverage</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Active Model Backbone</label>
                        <select className="form-control" name="modelType" defaultValue="LinearRegression" disabled>
                            <option value="LinearRegression">Trend-Extrapolating Linear Regression</option>
                        </select>
                        <p style={{ fontSize: '0.8rem', color: '#64748b', marginTop: '0.5rem', lineHeight: '1.4' }}>
                            *The Random Forest ensemble was mathematically swapped out for a robust Linear component to properly execute future year trajectory escalations.
                        </p>
                    </div>

                    <div className="action-buttons">
                        <button className="btn btn-primary" onClick={handleGenerate} disabled={loading}>
                            {loading ? <span className="spinner" style={{width: 16, height: 16, border: '2px solid #fff', borderTopColor: 'transparent', borderRadius: '50%', animation: 'spin 1s linear infinite', marginRight: '0.5rem'}}></span> : <FaBolt style={{ marginRight: '0.5rem' }} />}
                            {loading ? "Computing..." : "Compile ML"}
                        </button>
                        <button className="btn btn-secondary" onClick={handleReset} disabled={loading}>
                            <FaRedo style={{ marginRight: '0.5rem' }} /> Clear
                        </button>
                    </div>
                </div>

                <div className="results-card">
                    {showResults ? (
                        <>
                            <div className="results-header">
                                <h3>Predictive Trajectory Output</h3>
                                <span className="badge">✓ Linear Algorithm Synced</span>
                            </div>

                            <div className="forecasting-chart-wrapper">
                                <ResponsiveContainer width="100%" height={420}>
                                    <ComposedChart data={chartData} margin={{ top: 30, right: 30, left: 20, bottom: 40 }}>
                                        <defs>
                                            <linearGradient id="colorRange" x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3}/>
                                                <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                                            </linearGradient>
                                        </defs>
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.05)" />
                                        <XAxis dataKey="month" tick={{ fill: '#94a3b8' }} stroke="rgba(255,255,255,0.1)" dy={10} minTickGap={30} />
                                        <YAxis tick={{ fill: '#94a3b8' }} stroke="rgba(255,255,255,0.1)" />
                                        <Tooltip 
                                            contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }}
                                        />
                                        <Legend verticalAlign="top" height={36} wrapperStyle={{ paddingBottom: '20px' }} />
                                        
                                        <Line type="monotone" dataKey="actual" stroke="#3b82f6" name="Historical Observed" strokeWidth={3} dot={{ r: 4, strokeWidth: 2 }} activeDot={{ r: 6 }} />
                                        <Line type="monotone" dataKey="predicted" stroke="#a855f7" name="Model Forecast Engine" strokeWidth={3} strokeDasharray="6 6" dot={{ r: 4, fill: '#a855f7' }} activeDot={{ r: 6 }} />
                                        <Area type="monotone" dataKey="range" fill="url(#colorRange)" stroke="none" name="95% Extrapolation Confidence" />
                                    </ComposedChart>
                                </ResponsiveContainer>
                            </div>

                            <table className="forecast-table">
                                <thead>
                                    <tr>
                                        <th>Month Key</th>
                                        <th>Predicted Volume</th>
                                        <th>Lower Floor (95% CI)</th>
                                        <th>Upper Ceiling (95% CI)</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {chartData.filter(r => r.predicted !== null).map((row, index) => (
                                        <tr key={index}>
                                            <td>{row.month}</td>
                                            <td style={{ color: '#a855f7', fontWeight: 'bold' }}>{row.predicted} Claims</td>
                                            <td>{row.lower} Claims</td>
                                            <td>{row.upper} Claims</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </>
                    ) : (
                        <div className="empty-state">
                            <FaChartLine className="empty-icon" />
                            <h2>No Data Actively Compiled</h2>
                            <p style={{ maxWidth: '400px', lineHeight: '1.6', marginTop: '1rem' }}>
                                Await system execution. Configure your time-horizons to the left and click <b>Compile ML</b> to ping the Python Flask engine and generate dynamic forward-predictions.
                            </p>
                        </div>
                    )}
                </div>
            </div>
            
            <style jsx>{`
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `}</style>
        </div>
    );
};

export default ClaimForecasting;
