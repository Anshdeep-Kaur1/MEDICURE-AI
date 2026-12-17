import React from "react";

function StatCard({ icon, title, value, subtitle, tone = "blue" }) {
  return (
    <div className={`stat-card ${tone}`}>
      <div className="stat-icon">{icon}</div>
      <div>
        <span className="stat-title">{title}</span>
        <strong className="stat-value">{value}</strong>
        <span className="stat-subtitle">{subtitle}</span>
      </div>
    </div>
  );
}

export default StatCard;
