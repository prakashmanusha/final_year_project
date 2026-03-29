import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Cell
} from 'recharts';
import { FaBrain, FaSearch, FaLightbulb, FaSpinner, FaTable } from 'react-icons/fa';
import ConfusionMatrixHeatmap from '../../components/ConfusionMatrixHeatmap';
import './XAI.css';

const XAI = () => {
    const [activeTab, setActiveTab] = useState('global');
    const [loading, setLoading] = useState(false);

    // Global state
    const [globalModel, setGlobalModel] = useState('motor');
    const [globalData, setGlobalData] = useState([]);

    // Confusion matrix state
    const [cmData, setCmData] = useState(null);
    const [cmLoading, setCmLoading] = useState(false);

    const [localFormData, setLocalFormData] = useState({
        modelType: 'motor',
        policyClass: 'MOTOR',
        cause: 'ACCIDENT',
        damage: 'Minor'
    });
    const [localExplanation, setLocalExplanation] = useState(null);
    const [showLocalResult, setShowLocalResult] = useState(false);

    // Fetch global explanation when model changes
    useEffect(() => {
        if (activeTab === 'global') {
            fetchGlobalExplanation();
        } else if (activeTab === 'confusion' && !cmData) {
            fetchConfusionMatrix();
        }
    }, [globalModel, activeTab]);

    const fetchGlobalExplanation = async () => {
        setLoading(true);
        try {
            const response = await axios.get(`http://localhost:8080/api/xai/global/${globalModel}`);
            const features = response.data.features.map(f => ({
                feature: f.feature,
                importance: f.importance,
                description: f.description
            }));
            setGlobalData(features);
        } catch (error) {
            console.error('Error fetching global explanation:', error);
        }
        setLoading(false);
    };

    const fetchConfusionMatrix = async () => {
        setCmLoading(true);
        try {
            const response = await axios.get('http://localhost:8080/api/xai/confusion-matrix');
            setCmData(response.data);
        } catch (error) {
            console.error('Error fetching confusion matrix:', error);
        }
        setCmLoading(false);
    };

    const handleLocalChange = (e) => {
        const { name, value } = e.target;
        setLocalFormData(prev => {
            let newData = { ...prev, [name]: value };
            if (name === 'modelType') {
                if (value === 'motor') {
                    newData.policyClass = 'MOTOR';
                    newData.cause = 'ACCIDENT';
                    newData.damage = 'Minor';
                } else if (value === 'non-motor') {
                    newData.policyClass = 'NON MOTOR';
                    newData.cause = 'FIRE';
                }
            }
            return newData;
        });
    };

    const loadHighRiskTest = () => {
        setLocalFormData({
            modelType: 'motor',
            policyClass: 'MOTOR',
            cause: 'ACCIDENT',
            damage: 'Severe'
        });
    };

    const loadLowRiskTest = () => {
        setLocalFormData({
            modelType: 'motor',
            policyClass: 'MOTOR 3RD PARTY',
            cause: 'FLOOD',
            damage: 'Minor'
        });
    };

    const explainLocal = async () => {
        setLoading(true);
        try {
            const response = await axios.post('http://localhost:8080/api/xai/explain', localFormData);
            setLocalExplanation(response.data);
            setShowLocalResult(true);
        } catch (error) {
            console.error('Error explaining prediction:', error);
        }
        setLoading(false);
    };

    return (
        <div className="container xai-wrapper">
            <div style={{ textAlign: 'center' }}>
                <h1 className="page-title">Explainable AI (XAI)</h1>
                <div className="xai-tabs">
                    <div
                        className={`xai-tab ${activeTab === 'global' ? 'active' : ''}`}
                        onClick={() => setActiveTab('global')}
                    >
                        Global Explanation
                    </div>
                    <div
                        className={`xai-tab ${activeTab === 'local' ? 'active' : ''}`}
                        onClick={() => setActiveTab('local')}
                    >
                        Local Explanation
                    </div>
                    <div
                        className={`xai-tab ${activeTab === 'confusion' ? 'active' : ''}`}
                        onClick={() => setActiveTab('confusion')}
                    >
                        <FaTable style={{ marginRight: '0.4rem' }} />Confusion Matrix
                    </div>
                </div>
            </div>

            {activeTab === 'global' && (
                <div className="xai-section">
                    <div className="card">
                        <div className="dashboard-filters" style={{ marginBottom: '1.5rem', flexWrap: 'wrap' }}>
                            <div className="filter-group" style={{ maxWidth: '250px' }}>
                                <label className="form-label">Select Model</label>
                                <select
                                    className="form-control"
                                    value={globalModel}
                                    onChange={(e) => setGlobalModel(e.target.value)}
                                >
                                    <option value="motor">Motor Cost Estimation</option>
                                    <option value="non-motor">Non-Motor Cost Estimation</option>
                                    <option value="classification">Claim Classification</option>
                                </select>
                            </div>
                        </div>

                        {loading ? (
                            <div style={{ textAlign: 'center', padding: '3rem' }}>
                                <FaSpinner className="spinner" style={{ fontSize: '3rem', color: '#3b82f6' }} />
                                <p>Calculating SHAP values...</p>
                            </div>
                        ) : (
                            <>
                                <h3 className="chart-title">SHAP Global Feature Importance</h3>
                                <div style={{ height: 400 }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <BarChart data={globalData} layout="vertical" margin={{ top: 5, right: 30, left: 100, bottom: 5 }}>
                                            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                                            <XAxis type="number" tick={{ fill: '#64748b' }} axisLine={{ stroke: '#cbd5e1' }} />
                                            <YAxis dataKey="feature" type="category" width={110} tick={{ fill: '#475569', fontSize: 13, fontWeight: 500 }} axisLine={false} tickLine={false} />
                                            <Tooltip cursor={{fill: '#f1f5f9'}} contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }} />
                                            <Bar dataKey="importance" fill="#2563eb" radius={[0, 6, 6, 0]} name="Importance Score" barSize={35} />
                                        </BarChart>
                                    </ResponsiveContainer>
                                </div>

                                <div style={{ marginTop: '2rem' }}>
                                    <h3>Ranked Feature Influence</h3>
                                    <table className="feature-table">
                                        <thead>
                                            <tr>
                                                <th>Rank</th>
                                                <th>Feature Name</th>
                                                <th>Importance Score</th>
                                                <th>Description</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {globalData.map((item, index) => (
                                                <tr key={index}>
                                                    <td>{index + 1}</td>
                                                    <td>{item.feature}</td>
                                                    <td>{(item.importance * 100).toFixed(1)}%</td>
                                                    <td>{item.description}</td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            </>
                        )}
                    </div>
                </div>
            )}

            {activeTab === 'local' && (
                <div className="xai-section forecasting-grid">
                    <div className="controls-card">
                        <h3>Explain Single Prediction</h3>

                        <div className="form-group">
                            <label className="form-label">Model Type</label>
                            <select
                                className="form-control"
                                name="modelType"
                                value={localFormData.modelType}
                                onChange={handleLocalChange}
                            >
                                <option value="motor">Motor Cost Model</option>
                                <option value="non-motor">Non-Motor Cost Model</option>
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Policy Class</label>
                            <select
                                className="form-control"
                                name="policyClass"
                                value={localFormData.policyClass}
                                onChange={handleLocalChange}
                                disabled={localFormData.modelType === 'non-motor'}
                            >
                                {localFormData.modelType === 'motor' ? (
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
                            <label className="form-label">Cause</label>
                            <select
                                className="form-control"
                                name="cause"
                                value={localFormData.cause}
                                onChange={handleLocalChange}
                            >
                                {localFormData.modelType === 'motor' ? (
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
                            <label className="form-label">Damage Severity</label>
                            <select
                                className="form-control"
                                name="damage"
                                value={localFormData.damage}
                                onChange={handleLocalChange}
                                disabled={localFormData.modelType === 'non-motor'}
                            >
                                <option value="Minor">Minor</option>
                                <option value="Moderate">Moderate</option>
                                <option value="Severe">Severe</option>
                            </select>
                        </div>

                        <button
                            className="btn btn-primary"
                            style={{ width: '100%', marginTop: '1.5rem', marginBottom: '1.5rem' }}
                            onClick={explainLocal}
                            disabled={loading}
                        >
                            {loading ? (
                                <><FaSpinner className="spinner" style={{ marginRight: '0.5rem' }} /> Calculating...</>
                            ) : (
                                <><FaSearch style={{ marginRight: '0.5rem' }} /> Explain This Prediction</>
                            )}
                        </button>
                        
                        <div style={{ borderTop: '1px solid #e2e8f0', paddingTop: '1.25rem' }}>
                            <h4 style={{ fontSize: '0.85rem', color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '1rem', textAlign: 'center' }}>Test Scenarios</h4>
                            <div style={{ display: 'flex', gap: '0.75rem', flexDirection: 'column' }}>
                                <button className="glass-btn-secondary" style={{ width: '100%', padding: '0.65rem', fontSize: '0.9rem', color: '#dc2626' }} onClick={loadHighRiskTest} disabled={loading}>
                                    Load High-Risk Sample
                                </button>
                                <button className="glass-btn-secondary" style={{ width: '100%', padding: '0.65rem', fontSize: '0.9rem', color: '#059669' }} onClick={loadLowRiskTest} disabled={loading}>
                                    Load Low-Risk Sample
                                </button>
                            </div>
                        </div>
                    </div>

                    <div className="results-card">
                        {showLocalResult && localExplanation ? (
                            <>
                                <h3>Prediction Explanation</h3>

                                {/* Prediction Summary */}
                                <div style={{
                                    background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                                    color: 'white',
                                    padding: '1.75rem',
                                    borderRadius: '12px',
                                    marginBottom: '1.5rem',
                                    boxShadow: '0 10px 15px -3px rgba(37, 99, 235, 0.2), 0 4px 6px -4px rgba(37, 99, 235, 0.1)'
                                }}>
                                    <div style={{ fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '0.05em', opacity: 0.9, fontWeight: 600 }}>Predicted Cost Estimate</div>
                                    <div style={{ fontSize: '2.5rem', fontWeight: '800', marginTop: '0.5rem', letterSpacing: '-0.02em' }}>
                                        LKR {localExplanation.prediction.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}
                                    </div>
                                    <div style={{ fontSize: '0.85rem', marginTop: '0.75rem', opacity: 0.85, fontWeight: 500 }}>
                                        Base Model Value: LKR {localExplanation.baseValue.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}
                                    </div>
                                </div>
                                
                                {/* Dynamic Insight Badges */}
                                {localExplanation.features && localExplanation.features.length > 0 && (
                                    <div style={{ marginBottom: '1.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
                                        {localExplanation.features.slice(0, 2).map((feature, idx) => (
                                            <div key={idx} style={{ 
                                                display: 'flex', alignItems: 'center', gap: '0.5rem',
                                                background: feature.shapValue > 0 ? '#fef2f2' : '#ecfdf5',
                                                border: `1px solid ${feature.shapValue > 0 ? '#fecaca' : '#a7f3d0'}`,
                                                color: feature.shapValue > 0 ? '#dc2626' : '#059669',
                                                padding: '0.5rem 1rem', borderRadius: '20px', fontSize: '0.85rem', fontWeight: 600 
                                            }}>
                                                <span>{feature.shapValue > 0 ? '🔺' : '🔻'}</span>
                                                <span>Top {feature.shapValue > 0 ? 'Risk' : 'Savings'} Driver: {feature.feature}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}

                                {/* Human Explanation */}
                                <div className="explanation-text-panel" style={{ marginBottom: '2rem' }}>
                                    <div style={{ display: 'flex', alignItems: 'flex-start' }}>
                                        <FaLightbulb style={{ marginRight: '1rem', color: '#fbbf24', fontSize: '1.75rem', flexShrink: 0, marginTop: '0.2rem' }} />
                                        <div className="explanation-text" style={{ whiteSpace: 'pre-line' }}>
                                            {localExplanation.humanExplanation}
                                        </div>
                                    </div>
                                </div>

                                {/* SHAP Values Chart */}
                                <div style={{ height: 350, marginTop: '2rem' }}>
                                    <h4 className="chart-title">Feature Contribution (SHAP Values)</h4>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <BarChart
                                            data={localExplanation.features}
                                            layout="vertical"
                                            margin={{ top: 5, right: 30, left: 120, bottom: 5 }}
                                        >
                                            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                                            <XAxis type="number" tick={{ fill: '#64748b' }} axisLine={{ stroke: '#cbd5e1' }} />
                                            <YAxis
                                                dataKey="feature"
                                                type="category"
                                                width={110}
                                                tick={{ fill: '#475569', fontSize: 13, fontWeight: 500 }} axisLine={false} tickLine={false}
                                            />
                                            <Tooltip
                                                cursor={{fill: '#f1f5f9'}}
                                                contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }}
                                                formatter={(value, name, props) => [
                                                    `LKR ${value.toLocaleString('en-US', { minimumFractionDigits: 0 })}`,
                                                    props.payload.description
                                                ]}
                                            />
                                            <ReferenceLine x={0} stroke="#94a3b8" strokeWidth={2} />
                                            <Bar dataKey="shapValue" barSize={35} radius={[0, 6, 6, 0]}>
                                                {localExplanation.features.map((entry, index) => (
                                                    <Cell key={`cell-${index}`} fill={entry.shapValue > 0 ? '#ef4444' : '#10b981'} />
                                                ))}
                                            </Bar>
                                        </BarChart>
                                    </ResponsiveContainer>
                                    <div style={{ textAlign: 'center', fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '1rem' }}>
                                        <span style={{ marginRight: '1rem' }}><span style={{ color: '#ef4444', fontSize: '1.2rem' }}>■</span> Increases Cost</span>
                                        <span><span style={{ color: '#10b981', fontSize: '1.2rem' }}>■</span> Decreases Cost</span>
                                    </div>
                                </div>
                            </>
                        ) : (
                            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-secondary)' }}>
                                <FaBrain style={{ fontSize: '3rem', marginBottom: '1rem', color: '#e2e8f0' }} />
                                <p>Fill in the claim details and click "Explain This Prediction"</p>
                                <p style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>to see how the AI model makes its prediction.</p>
                            </div>
                        )}
                    </div>
                </div>
            )}
            {activeTab === 'confusion' && (
                <div className="xai-section">
                    <div className="card">
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
                            <div>
                                <h3 style={{ margin: 0, color: '#0f172a', fontWeight: 700 }}>Motor Claim Classification — Confusion Matrix</h3>
                                <p style={{ margin: '0.25rem 0 0', color: '#64748b', fontSize: '0.9rem' }}>
                                    Predicted vs. actual damage types across all historical Motor claims.
                                </p>
                            </div>
                            <button
                                className="btn btn-primary"
                                onClick={fetchConfusionMatrix}
                                disabled={cmLoading}
                                style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}
                            >
                                {cmLoading ? <FaSpinner style={{ animation: 'spin 1s linear infinite' }} /> : <FaTable />}
                                {cmLoading ? 'Loading...' : 'Refresh'}
                            </button>
                        </div>

                        {cmLoading && !cmData && (
                            <div style={{ textAlign: 'center', padding: '4rem', color: '#64748b' }}>
                                <FaSpinner style={{ fontSize: '2rem', marginBottom: '1rem', animation: 'spin 1s linear infinite' }} />
                                <p style={{ marginTop: '0.75rem' }}>Computing confusion matrix from <strong>motor_classification_model.pkl</strong>...</p>
                            </div>
                        )}

                        {cmData && !cmData.error && (
                            <>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '2rem' }}>
                                    {[
                                        { label: 'Accuracy', value: `${cmData.accuracy}%`, color: 'linear-gradient(135deg,#2563eb,#3b82f6)' },
                                        { label: 'Precision', value: `${cmData.precision}%`, color: 'linear-gradient(135deg,#7c3aed,#a855f7)' },
                                        { label: 'Recall', value: `${cmData.recall}%`, color: 'linear-gradient(135deg,#059669,#34d399)' },
                                        { label: 'Test Samples', value: cmData.totalSamples?.toLocaleString(), color: 'linear-gradient(135deg,#d97706,#f59e0b)' },
                                    ].map((m, i) => (
                                        <div key={i} style={{ background: m.color, borderRadius: 14, padding: '1.25rem 1.5rem', color: 'white', boxShadow: '0 8px 15px -3px rgba(0,0,0,0.1)' }}>
                                            <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', opacity: 0.9, fontWeight: 600, marginBottom: '0.5rem' }}>{m.label}</div>
                                            <div style={{ fontSize: '1.8rem', fontWeight: 800 }}>{m.value ?? '--'}</div>
                                        </div>
                                    ))}
                                </div>

                                <ConfusionMatrixHeatmap
                                    labels={cmData.labels}
                                    matrix={cmData.matrix}
                                    accuracy={cmData.accuracy}
                                    precision={cmData.precision}
                                    recall={cmData.recall}
                                    totalSamples={cmData.totalSamples}
                                />

                                <p style={{ textAlign: 'center', marginTop: '1.5rem', fontSize: '0.82rem', color: '#94a3b8' }}>
                                    🟢 Diagonal = correct predictions &nbsp;|&nbsp; 🔴 Off-diagonal = misclassifications &nbsp;|&nbsp; Showing top-8 most frequent damage classes
                                </p>
                            </>
                        )}

                        {cmData?.error && (
                            <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>
                                ⚠️ {cmData.error}
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default XAI;
