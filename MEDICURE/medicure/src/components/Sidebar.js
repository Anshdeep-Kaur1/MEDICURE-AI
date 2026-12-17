import React from "react";

const items = [
  ["Dashboard", "⌂"],
  ["Medicines", "💊"],
  ["Scanner", "▣"],
  ["Warnings", "⚠"],
  ["Reminders", "◷"],
  ["History", "↺"],
  ["Interaction Graph", "⌁"],
  ["AI Assistant", "✦"]
];

function Sidebar({ activePage, setActivePage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">M</div>
        <div>
          <h2>MEDIGUARD</h2>
          <span>AI Safety Assistant</span>
        </div>
      </div>

      <nav className="side-nav">
        <p className="nav-label">MAIN MENU</p>
        {items.map(([name, icon]) => (
          <button
            key={name}
            className={activePage === name ? "nav-item active" : "nav-item"}
            onClick={() => setActivePage(name)}
          >
            <span className="nav-icon">{icon}</span>
            <span>{name}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="trust-card">
          <div className="trust-icon">✓</div>
          <div>
            <strong>Safety first</strong>
            <span>Review important alerts with a healthcare professional.</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
