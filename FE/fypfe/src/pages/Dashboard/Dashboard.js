import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts';
import { FaMoneyBillWave, FaChartLine, FaExclamationTriangle, FaCheckCircle, FaSpinner } from 'react-icons/fa';
import KPICard from '../../components/KPICard';
import './Dashboard.css';

// Premium Color Palette for the Pie Chart
const COLORS = ['#6366f1', '#14b8a6', '#f43f5e', '#f59e0b', '#8b5cf6'];

const Dashboard = () => {
    const [stats, setStats] = useState({
        totalPredictedClaims: null,
        estTotalClaimCost: null,
        highRiskClaims: null,
        modelAccuracy: null
    });
    const [dataForecast, setDataForecast] = useState([]);
    const [dataDistribution, setDataDistribution] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filterClaimType, setFilterClaimType] = useState('All Types');
    const [filterYear, setFilterYear] = useState('All Time');

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const params = `?claimType=${filterClaimType}&year=${filterYear}`;
                // Fetch stats concurrently to reduce loading time
                const [statsRes, forecastRes, distRes] = await Promise.all([
                    axios.get(`http://localhost:8080/api/dashboard/stats${params}`),
                    axios.get(`http://localhost:8080/api/dashboard/chart/forecast${params}`),
                    axios.get(`http://localhost:8080/api/dashboard/chart/distribution${params}`)
                ]);
                
                setStats(statsRes.data);
                setDataForecast(forecastRes.data);
                setDataDistribution(distRes.data);
            } catch (error) {
                console.error("Error fetching dashboard data", error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [filterClaimType, filterYear]);

    // Custom Tooltip for Line Chart
    const CustomTooltip = ({ active, payload, label }) => {
        if (active && payload && payload.length) {
            return (
                <div style={{ background: 'rgba(255, 255, 255, 0.9)', padding: '10px', borderRadius: '8px', boxShadow: '0 4px 6px rgba(0,0,0,0.1)', border: '1px solid #e2e8f0' }}>
                    <p style={{ margin: 0, fontWeight: 700, color: '#1e293b' }}>{label}</p>
                    <p style={{ margin: 0, color: '#3b82f6', fontWeight: 600 }}>Claims: {payload[0].value}</p>
                </div>
            );
        }
        return null;
    };

    return (
        <div className="dashboard-container">
            <div className="dashboard-header">
                <div>
                    <h1 className="page-title">Dashboard Overview</h1>
                    <p className="text-secondary">Welcome back, here's what's happening today.</p>
                </div>
                <div className="dashboard-filters">
                    <select className="form-control filter-select">
                        <option>All Time</option>
                        <option>Last 30 Days</option>
                        <option>This Month</option>
                    </select>
                    <button className="btn btn-primary">Export Report</button>
                </div>
            </div>

            <div className="filters-bar card">
                <div className="filter-group">
                    <label>Date Range (Year)</label>
                    <select className="filter-select" value={filterYear} onChange={(e) => setFilterYear(e.target.value)}>
                        <option value="All Time">All Time</option>
                        <option value="2023">2023</option>
                        <option value="2024">2024</option>
                        <option value="2025">2025</option>
                        <option value="2026">2026</option>
                        <option value="2027">2027</option>
                        <option value="2028">2028</option>
                    </select>
                </div>
                <div className="filter-group">
                    <label>Claim Type</label>
                    <select className="filter-select" value={filterClaimType} onChange={(e) => setFilterClaimType(e.target.value)}>
                        <option value="All Types">All Types</option>
                        <option value="Motor">Motor</option>
                        <option value="Non Motor">Non Motor</option>
                    </select>
                </div>
            </div>

            <div className="kpi-grid">
                <KPICard
                    title="Total Processed Claims"
                    value={loading ? 'Loading...' : stats.totalPredictedClaims}
                    icon={loading ? <FaSpinner className="fa-spin" /> : <FaChartLine />}
                    color="blue"
                    trend="up"
                    trendValue="12%"
                />
                <KPICard
                    title="Est. Total Claim Cost"
                    value={loading ? 'Loading...' : stats.estTotalClaimCost}
                    icon={loading ? <FaSpinner className="fa-spin" /> : <FaMoneyBillWave />}
                    color="green"
                    trend="up"
                    trendValue="8%"
                />
                <KPICard
                    title="High-Risk Claims (>1M)"
                    value={loading ? 'Loading...' : stats.highRiskClaims}
                    icon={loading ? <FaSpinner className="fa-spin" /> : <FaExclamationTriangle />}
                    color="red"
                    trend="down"
                    trendValue="2%"
                />
                <KPICard
                    title="Pipeline Accuracy"
                    value={loading ? 'Loading...' : stats.modelAccuracy}
                    icon={loading ? <FaSpinner className="fa-spin" /> : <FaCheckCircle />}
                    color="yellow"
                    trend="up"
                    trendValue="0.5%"
                />
            </div>

            <div className="charts-grid">
                <div className="chart-card">
                    <h3 className="chart-title">Yearly Claim Volume Forecast (Until 2028)</h3>
                    <div className="chart-wrapper">
                        {loading ? (
                            <div className="skeleton-loader"></div>
                        ) : (
                            <ResponsiveContainer width="100%" height={300}>
                                <LineChart data={dataForecast} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                                    <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#64748b', fontWeight: 500}} dy={10} />
                                    <YAxis axisLine={false} tickLine={false} tick={{fill: '#64748b'}} dx={-10} />
                                    <Tooltip content={<CustomTooltip />} />
                                    <Legend iconType="circle" wrapperStyle={{ paddingTop: '20px' }} />
                                    <Line type="monotone" name="Predicted Claims" dataKey="claims" stroke="#3b82f6" strokeWidth={4} dot={{ r: 5, strokeWidth: 2 }} activeDot={{ r: 8, strokeWidth: 0, fill: '#6366f1' }} />
                                </LineChart>
                            </ResponsiveContainer>
                        )}
                    </div>
                </div>

                <div className="chart-card">
                    <h3 className="chart-title">Historical Claims by Cause</h3>
                    <div className="chart-wrapper">
                        {loading ? (
                            <div className="skeleton-loader"></div>
                        ) : (
                            <ResponsiveContainer width="100%" height={300}>
                                <PieChart>
                                    <Pie
                                        data={dataDistribution}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={70}
                                        outerRadius={110}
                                        paddingAngle={4}
                                        dataKey="value"
                                        stroke="none"
                                        cornerRadius={5}
                                    >
                                        {dataDistribution.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip itemStyle={{ fontWeight: 600 }} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }} />
                                    <Legend verticalAlign="bottom" height={36} iconType="circle" wrapperStyle={{ paddingTop: '20px' }} />
                                </PieChart>
                            </ResponsiveContainer>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
