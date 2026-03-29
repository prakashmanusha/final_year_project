import React, { useState } from 'react';
import axios from 'axios';
import { FaCalculator, FaRedo, FaMoneyCheckAlt } from 'react-icons/fa';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import './CostEstimation.css';

const CostEstimation = () => {
    const [formData, setFormData] = useState({
        claimType: 'Motor',
        policyClass: 'MOTOR',
        cause: 'ACCIDENT',
        damage: 'Minor',
        predictedCount: 150,
        avgClaimAmount: 2500,
        inflationFactor: 1.05,
        externalRiskFactor: 5
    });

    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        
        setFormData((prevData) => {
            let newData = { ...prevData, [name]: value };
            
            // If claimType changes, reset dependant fields to valid defaults
            if (name === 'claimType') {
                if (value === 'Motor') {
                    newData.policyClass = 'MOTOR';
                    newData.cause = 'ACCIDENT';
                } else if (value === 'Non Motor') {
                    newData.policyClass = 'NON MOTOR';
                    newData.cause = 'FIRE';
                }
            }
            
            return newData;
        });
    };

    const handleEstimate = async () => {
        setLoading(true);
        try {
            const response = await axios.post('http://localhost:8080/api/cost/estimate', formData);
            setResult(response.data);
        } catch (error) {
            console.error("Error estimating cost", error);
            alert(`Estimation failed [${error.message}]`);
        } finally {
            setLoading(false);
        }
    };

    const handleReset = () => {
        setResult(null);
        setFormData({
            claimType: 'Motor',
            policyClass: 'MOTOR',
            cause: 'ACCIDENT',
            damage: 'Minor',
            predictedCount: 150,
            avgClaimAmount: 2500,
            inflationFactor: 1.05,
            externalRiskFactor: 5
        });
    };

    return (
        <div className="page-container glass-theme">
            <h1 className="page-title gradient-text">Claim Cost Estimation</h1>

            <div className="classification-layout-grid">
                <div className="controls-card glass-panel">
                    <h3 className="card-title">Hybrid Parameters</h3>

                    <div className="classification-form-grid" style={{ gap: '1rem' }}>
                        <div className="form-group">
                            <label className="form-label">Claim Type</label>
                            <select className="form-control glass-input" name="claimType" value={formData.claimType} onChange={handleChange}>
                                <option value="Motor">Motor</option>
                                <option value="Non Motor">Non Motor</option>
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Policy Class</label>
                            <select className="form-control glass-input" name="policyClass" value={formData.policyClass} onChange={handleChange} disabled={formData.claimType === 'Non Motor'}>
                                {formData.claimType === 'Motor' ? (
                                    <>
                                        <option value="MOTOR">MOTOR</option>
                                        <option value="MOTOR 3RD PARTY">MOTOR 3RD PARTY</option>
                                    </>
                                ) : (
                                    <option value="NON MOTOR">NON MOTOR</option>
                                )}
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Causation / Origin</label>
                            <select className="form-control glass-input" name="cause" value={formData.cause} onChange={handleChange}>
                                {formData.claimType === 'Motor' ? (
                                    <>
                                        <option value="ACCIDENT">ACCIDENT</option>
                                        <option value="PARTIAL LOST - ACCIDENT">PARTIAL LOST - ACCIDENT</option>
                                        <option value="MAJOR ILLNESS">MAJOR ILLNESS</option>
                                        <option value="FLOOD">FLOOD</option>
                                    </>
                                ) : (
                                    <>
                                        <option value="ACCIDENT">ACCIDENT</option>
                                        <option value="MAJOR ILLNESS">MAJOR ILLNESS</option>
                                        <option value="FLOOD">FLOOD</option>
                                        <option value="FIRE">FIRE</option>
                                        <option value="IMPACT DAMAGE">IMPACT DAMAGE</option>
                                        <option value="ELECTRICAL SURGE">ELECTRICAL SURGE</option>
                                    </>
                                )}
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Damage Level</label>
                            <select className="form-control glass-input" name="damage" value={formData.damage} onChange={handleChange} disabled={formData.claimType === 'Non Motor'}>
                                <option value="Minor">Minor</option>
                                <option value="Moderate">Moderate</option>
                                <option value="Severe">Severe</option>
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Predicted Claim Count</label>
                            <input type="number" className="form-control glass-input" name="predictedCount" value={formData.predictedCount} onChange={handleChange} />
                        </div>

                        <div className="form-group">
                            <label className="form-label">Avg. Claim Volume (Fallback)</label>
                            <input type="number" className="form-control glass-input" name="avgClaimAmount" value={formData.avgClaimAmount} onChange={handleChange} />
                        </div>

                        <div className="form-group">
                            <label className="form-label">Calculated Inflation Factor</label>
                            <input type="number" step="0.01" className="form-control glass-input" name="inflationFactor" value={formData.inflationFactor} onChange={handleChange} />
                        </div>

                        <div className="form-group" style={{ gridColumn: '1 / -1' }}>
                            <label className="form-label">External Risk Multiplier (1-10)</label>
                            <div className="slider-wrapper">
                                <input
                                    type="range"
                                    min="1"
                                    max="10"
                                    className="glass-slider"
                                    name="externalRiskFactor"
                                    value={formData.externalRiskFactor}
                                    onChange={handleChange}
                                />
                                <span className="slider-badge">{formData.externalRiskFactor}</span>
                            </div>
                        </div>
                    </div>

                    <div className="action-buttons-container" style={{ marginTop: '1.5rem' }}>
                        <button className={`btn btn-primary glass-btn-primary ${loading ? 'loading' : ''}`} onClick={handleEstimate} disabled={loading}>
                            <FaCalculator style={{ marginRight: '0.75rem' }} /> {loading ? 'Estimating...' : 'Compile Cost'}
                        </button>
                        <button className="btn btn-secondary glass-btn-secondary" onClick={handleReset} disabled={loading}>
                            <FaRedo style={{ marginRight: '0.5rem' }} /> Clear
                        </button>
                    </div>
                </div>

                <div className="results-card glass-panel" style={{ display: 'flex', flexDirection: 'column' }}>
                    {result ? (
                        <div className="results-wrapper fade-in" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                            <div className="prediction-header">
                                <h3 className="card-title" style={{ marginBottom: 0 }}>Hybrid Regression Output</h3>
                                <span className="badge badge-success">✓ Gradient Boosting Executed</span>
                            </div>

                            <div className="kpi-glass-grid">
                                <div className="kpi-glass-card">
                                    <div className="kpi-glass-title">Total Operational Cost</div>
                                    <div className="kpi-glass-value gradient-text-blue">LKR {result.totalCost.toLocaleString(undefined, { maximumFractionDigits: 0 })}</div>
                                </div>
                                <div className="kpi-glass-card">
                                    <div className="kpi-glass-title">Portfolio Risk Level</div>
                                    <div className={`kpi-glass-value risk-${result.riskLevel.toLowerCase()}`}>{result.riskLevel.toUpperCase()}</div>
                                </div>
                            </div>

                            <h3 className="card-title" style={{ marginTop: '2.5rem', marginBottom: '1rem', fontSize: '1.05rem', color: '#cbd5e1' }}>Cost Logic Breakdown</h3>
                            
                            <div className="chart-glass-wrapper" style={{ flex: 1, minHeight: '280px', padding: '1rem 0' }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={result.breakdown} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                                        <XAxis dataKey="type" tick={{ fill: '#64748b', fontSize: 12 }} axisLine={{ stroke: '#cbd5e1' }} tickLine={false} />
                                        <YAxis tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={(val) => `LKR ${(val/1000).toFixed(0)}k`} />
                                        <Tooltip 
                                            formatter={(value) => `LKR ${value.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
                                            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', color: '#1e293b', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }}
                                            itemStyle={{ color: '#2563eb', fontWeight: 'bold' }}
                                        />
                                        <defs>
                                            <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="0%" stopColor="#3b82f6" stopOpacity={1} />
                                                <stop offset="100%" stopColor="#2563eb" stopOpacity={0.8} />
                                            </linearGradient>
                                        </defs>
                                        <Bar dataKey="amount" fill="url(#barGradient)" radius={[6, 6, 0, 0]} barSize={45} />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>

                        </div>
                    ) : (
                        <div className="empty-state-container" style={{ flex: 1 }}>
                            <FaMoneyCheckAlt className="empty-state-icon pulse-animation" />
                            <p className="empty-state-text">Input parameters to synthesize the Cost Estimation engine.</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default CostEstimation;
