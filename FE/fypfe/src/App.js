import React from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard/Dashboard';
import ClaimForecasting from './pages/Forecasting/ClaimForecasting';
import ClaimClassification from './pages/Classification/ClaimClassification';
import CostEstimation from './pages/CostEstimation/CostEstimation';
import XAI from './pages/XAI/XAI';
import Reports from './pages/Reports/Reports';
import Settings from './pages/Settings/Settings';
import Login from './pages/Login/Login';
import './App.css';

const Layout = ({ children }) => {
  const location = useLocation();
  // Don't show navbar on login page
  const showNavbar = location.pathname !== '/login';

  return (
    <div className="app-container">
      {showNavbar && <Navbar />}
      <div className={showNavbar ? "main-content" : "main-content-full"}>
        {children}
      </div>
    </div>
  );
};

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/forecasting" element={<ClaimForecasting />} />
          <Route path="/classification" element={<ClaimClassification />} />
          <Route path="/cost-estimation" element={<CostEstimation />} />
          <Route path="/xai" element={<XAI />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/login" element={<Login />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
