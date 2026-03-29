import React from 'react';
import { NavLink } from 'react-router-dom';
import { FaChartLine, FaChartPie, FaFileInvoiceDollar, FaBrain, FaFileAlt, FaCog, FaSignOutAlt, FaHome } from 'react-icons/fa';
import './Navbar.css';

const Navbar = () => {
  return (
    <nav className="navbar">
      <div className="navbar-logo">
        <h2>Hybrid AI <span className="logo-accent">Insurance</span></h2>
      </div>
      <ul className="navbar-links">
        <li>
          <NavLink to="/dashboard" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaHome /> <span>Dashboard</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/forecasting" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaChartLine /> <span>Forecasting</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/classification" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaChartPie /> <span>Classification</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/cost-estimation" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaFileInvoiceDollar /> <span>Cost Est.</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/xai" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaBrain /> <span>Explainable AI</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/reports" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaFileAlt /> <span>Reports</span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/settings" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            <FaCog /> <span>Settings</span>
          </NavLink>
        </li>
      </ul>
      <div className="navbar-user">
        <NavLink to="/login" className="nav-link logout">
          <FaSignOutAlt /> <span>Logout</span>
        </NavLink>
      </div>
    </nav>
  );
};

export default Navbar;
