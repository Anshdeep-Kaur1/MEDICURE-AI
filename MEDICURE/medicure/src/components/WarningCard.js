import React from "react";

function WarningCard({ level, title, medicines, text, action }) {
  return (
    <div className={`warning-card ${level.toLowerCase()}`}>
      <div className="warning-top">
        <span className="risk-pill">{level}</span>
        <span className="warning-arrow">→</span>
      </div>
      <h3>{title}</h3>
      <p className="medicine-pair">{medicines}</p>
      <p>{text}</p>
      {action && <button className="text-button">{action}</button>}
    </div>
  );
}

export default WarningCard;
