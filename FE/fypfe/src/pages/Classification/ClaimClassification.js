import React, { useState } from 'react';
import axios from 'axios';
import { FaFingerprint, FaUpload, FaRedo } from 'react-icons/fa';
import './ClaimClassification.css';

const ClaimClassification = () => {
    const [formData, setFormData] = useState({
        claimId: '',
        claimDate: '',
        policyType: 'MOTOR',
        claimedAmount: 5000,
        weatherCondition: 'ACCIDENT'
    });

    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleClassify = async () => {
        setLoading(true);
        try {
            const response = await axios.post('http://localhost:8080/api/classification/predict', formData);
            setResult(response.data);
        } catch (error) {
            console.error("Error classifying claim", error);
            alert(`Classification failed [${error.message}]`);
        } finally {
            setLoading(false);
        }
    };

    const handleReset = () => {
        setResult(null);
        setFormData({
            claimId: '',
            claimDate: '',
            policyType: 'MOTOR',
            claimedAmount: 5000,
            weatherCondition: 'ACCIDENT'
        });
    };

    return (
        <div className="page-container glass-theme">
            <h1 className="page-title gradient-text">Claim Type Classification</h1>

            <div className="classification-layout-grid">
                <div className="controls-card glass-panel">
                    <h3 className="card-title">Claim Parameters</h3>

                    <div className="classification-form-grid">
                        <div className="form-group">
                            <label className="form-label">Claim ID (Optional)</label>
                            <input type="text" className="form-control glass-input" name="claimId" value={formData.claimId} onChange={handleChange} placeholder="CLM-2026-..." />
                        </div>

                        <div className="form-group">
                            <label className="form-label">Claim Date</label>
                            <input type="date" className="form-control glass-input" name="claimDate" value={formData.claimDate} onChange={handleChange} />
                        </div>

                        <div className="form-group">
                            <label className="form-label">Policy Classification</label>
                            <select className="form-control glass-input" name="policyType" value={formData.policyType} onChange={handleChange}>
                                <option value="MOTOR">Motor Coverage</option>
                                <option value="MOTOR 3RD PARTY">Motor 3rd Party</option>
                                <option value="NON MOTOR">Non-Motor Coverage</option>
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">Claimed Volume (LKR)</label>
                            <input type="number" className="form-control glass-input" name="claimedAmount" value={formData.claimedAmount} onChange={handleChange} />
                        </div>

                        <div className="form-group">
                            <label className="form-label">Causation / Origin</label>
                            <select className="form-control glass-input" name="weatherCondition" value={formData.weatherCondition} onChange={handleChange}>
                                <option value="ACCIDENT">ACCIDENT</option>
                                <option value="PARTIAL LOST - ACCIDENT">PARTIAL LOST - ACCIDENT</option>
                                <option value="MAJOR ILLNESS">MAJOR ILLNESS</option>
                                <option value="FLOOD">FLOOD</option>
                                <option value="FIRE">FIRE</option>
                                <option value="IMPACT DAMAGE">IMPACT DAMAGE</option>
                                <option value="ELECTRICAL SURGE">ELECTRICAL SURGE</option>
                                <option value="MEDICAL TREATMENT">MEDICAL TREATMENT</option>
                                <option value="LIGHTNING">LIGHTNING</option>
                            </select>
                        </div>
                    </div>

                    <div className="action-buttons-container">
                        <button className={`btn btn-primary glass-btn-primary ${loading ? 'loading' : ''}`} onClick={handleClassify} disabled={loading}>
                            <FaFingerprint style={{ marginRight: '0.75rem' }} /> {loading ? 'Compiling AI...' : 'Classify Claim'}
                        </button>
                        <button className="btn btn-secondary glass-btn-secondary" onClick={handleReset} disabled={loading}>
                            <FaRedo style={{ marginRight: '0.5rem' }} /> Clear
                        </button>
                    </div>
                </div>

                <div className="results-card glass-panel">
                    {result ? (
                        <div className="results-wrapper fade-in">
                            <div className="prediction-header">
                                <h3 className="card-title" style={{marginBottom: 0}}>AI Classification Profile</h3>
                                <span className="badge badge-success">✓ Random Forest Engine Synced</span>
                            </div>

                            <div className="prediction-display-card">
                                <div className="prediction-label">Structural Damage Assessment</div>
                                <div className="prediction-value gradient-text-purple">{result.predictedType}</div>
                                
                                <div className="confidence-container">
                                    <div className="confidence-header">
                                        <span className="confidence-label">Inference Confidence</span>
                                        <span className="confidence-percent">{(result.probability * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="confidence-bar-bg">
                                        <div 
                                            className="confidence-bar-fill" 
                                            style={{ width: `${Math.min(result.probability * 100, 100)}%` }}
                                        ></div>
                                    </div>
                                    <p className="confidence-subtext">Proprietary Random Forest logic executed natively over historical distribution vectors.</p>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="empty-state-container">
                            <FaFingerprint className="empty-state-icon pulse-animation" />
                            <p className="empty-state-text">Input physical parameters to synthesize AI Classification.</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default ClaimClassification;
