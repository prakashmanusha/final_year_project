import React, { useState } from 'react';
import { FaSave } from 'react-icons/fa';
import '../Forecasting/ClaimForecasting.css';

const Settings = () => {
    const [settings, setSettings] = useState({
        defaultModel: 'XGBoost',
        autoRefresh: true,
        riskThreshold: 80,
        themeMode: false // false = light, true = dark
    });

    const handleChange = (e) => {
        const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
        setSettings({
            ...settings,
            [e.target.name]: value
        });
    };

    const handleSave = () => {
        alert('Settings Saved!');
    };

    return (
        <div className="container">
            <h1 className="page-title">Settings</h1>

            <div className="controls-card" style={{ maxWidth: '600px', margin: '0 auto' }}>
                <h3 style={{ marginBottom: '1.5rem' }}>System Preferences</h3>

                <div className="form-group">
                    <label className="form-label">Default ML Model</label>
                    <select className="form-control" name="defaultModel" value={settings.defaultModel} onChange={handleChange}>
                        <option>XGBoost</option>
                        <option>CatBoost</option>
                        <option>Random Forest</option>
                    </select>
                    <small className="text-secondary">This model will be selected by default in global explanations.</small>
                </div>

                <div className="form-group">
                    <label className="radio-label">
                        <input type="checkbox" name="autoRefresh" checked={settings.autoRefresh} onChange={handleChange} />
                        Auto-Refresh Dashboard Data (Every 5 mins)
                    </label>
                </div>

                <div className="form-group">
                    <label className="form-label">Risk Alert Threshold (%)</label>
                    <div className="slider-container">
                        <input
                            type="range"
                            min="50"
                            max="99"
                            className="form-control"
                            name="riskThreshold"
                            value={settings.riskThreshold}
                            onChange={handleChange}
                        />
                        <span className="slider-value">{settings.riskThreshold}%</span>
                    </div>
                </div>

                <div className="form-group">
                    <label className="form-label">Theme Mode</label>
                    <div className="radio-group">
                        <label className="radio-label">
                            <input type="radio" name="themeMode" value={false} checked={!settings.themeMode} onChange={() => setSettings({ ...settings, themeMode: false })} />
                            Light
                        </label>
                        <label className="radio-label">
                            <input type="radio" name="themeMode" value={true} checked={settings.themeMode} onChange={() => setSettings({ ...settings, themeMode: true })} />
                            Dark
                        </label>
                    </div>
                </div>

                <button className="btn btn-primary" style={{ width: '100%', marginTop: '1rem' }} onClick={handleSave}>
                    <FaSave style={{ marginRight: '0.5rem' }} /> Save Changes
                </button>
            </div>
        </div>
    );
};

export default Settings;
