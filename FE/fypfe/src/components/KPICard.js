import React from 'react';
import './KPICard.css';

const KPICard = ({ title, value, icon, trend, trendValue, color }) => {
    return (
        <div className="kpi-card">
            <div className="kpi-header">
                <span className="kpi-title">{title}</span>
                {icon && <div className={`kpi-icon ${color}`}>{icon}</div>}
            </div>
            <div className="kpi-body">
                <h3 className="kpi-value">{value}</h3>
            </div>
            {trend && (
                <div className="kpi-footer">
                    <span className={`kpi-trend ${trend === 'up' ? 'trend-up' : 'trend-down'}`}>
                        {trend === 'up' ? '↑' : '↓'} {trendValue}
                    </span>
                    <span className="kpi-trend-label">vs last month</span>
                </div>
            )}
        </div>
    );
};

export default KPICard;
