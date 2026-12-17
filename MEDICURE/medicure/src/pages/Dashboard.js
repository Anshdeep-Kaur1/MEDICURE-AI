import React, { useEffect, useState } from "react";
import { api } from "../api";
import { Loading, ErrorNote } from "../components/Status";

function Dashboard({ setActivePage }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.dashboard().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;

  const { stats, safety, medicines, reminders } = data;
  const isSafe = safety.status === "Safe";

  return (
    <div className="dashboard-page">
      <section className="dashboard-welcome">
        <div>
          <p className="eyebrow">YOUR HEALTH OVERVIEW</p>
          <h2>Welcome back, {data.user.first_name} 👋</h2>
          <p className="dashboard-subtitle">
            Keep track of your medicines, safety alerts and medication schedule
            from one place.
          </p>
        </div>
        <button
          className="primary-dashboard-btn"
          onClick={() => setActivePage("Medicines")}
        >
          + Add Medicine
        </button>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon medicine-icon">💊</div>
          <div>
            <span>Current Medicines</span>
            <strong>{stats.current_medicines.value}</strong>
            <small>{stats.current_medicines.subtitle}</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon warning-icon">⚠️</div>
          <div>
            <span>Safety Warnings</span>
            <strong>{stats.safety_warnings.value}</strong>
            <small>{stats.safety_warnings.subtitle}</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon reminder-icon">⏰</div>
          <div>
            <span>Today's Reminders</span>
            <strong>{stats.todays_reminders.value}</strong>
            <small>
              {stats.todays_reminders.taken} taken ·{" "}
              {stats.todays_reminders.subtitle}
            </small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon interaction-icon">🛡️</div>
          <div>
            <span>Interaction Status</span>
            <strong>{stats.interaction_status.value}</strong>
            <small>{stats.interaction_status.subtitle}</small>
          </div>
        </div>
      </section>

      <section className="dashboard-main-grid">
        <div className="dashboard-panel medicines-panel">
          <div className="panel-header">
            <div>
              <h3>Current Medicines</h3>
              <p>Your active medication list</p>
            </div>
            <button onClick={() => setActivePage("Medicines")}>View All →</button>
          </div>

          <div className="medicine-list">
            {medicines.length === 0 && (
              <p style={{ fontSize: 12, color: "#8992a3" }}>
                No medicines yet. Add one to start safety checks.
              </p>
            )}
            {medicines.map((m) => (
              <div className="medicine-row" key={m.id}>
                <div className="medicine-symbol">💊</div>
                <div className="medicine-info">
                  <strong>{m.name}</strong>
                  <span>
                    {m.dose || "Dose not set"} • {m.time_display || "No schedule"}
                  </span>
                </div>
                <span className="active-badge">{m.status}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="dashboard-panel safety-panel">
          <div className="panel-header">
            <div>
              <h3>Safety Overview</h3>
              <p>Medication safety status</p>
            </div>
            <span
              className="safe-label"
              style={isSafe ? undefined : { color: "#dc2626" }}
            >
              ● {safety.status}
            </span>
          </div>

          <div className="safety-score">
            <div className="score-circle">
              <strong>{safety.score}</strong>
              <span>/100</span>
            </div>
            <div>
              <h4>{safety.label}</h4>
              <p>{safety.message}</p>
            </div>
          </div>

          {safety.coverage_note && (
            <p style={{ fontSize: 10, color: "#a36d00", margin: "8px 0" }}>
              {safety.coverage_note}
            </p>
          )}

          <button
            className="warning-link"
            onClick={() => setActivePage("Warnings")}
          >
            Review Safety Warnings →
          </button>
        </div>
      </section>

      <section className="dashboard-main-grid lower-grid">
        <div className="dashboard-panel">
          <div className="panel-header">
            <div>
              <h3>Today's Reminders</h3>
              <p>Upcoming medication schedule</p>
            </div>
            <button onClick={() => setActivePage("Reminders")}>View All →</button>
          </div>

          <div className="reminder-list">
            {reminders.length === 0 && (
              <p style={{ fontSize: 12, color: "#8992a3" }}>
                No reminders for today.
              </p>
            )}
            {reminders.map((r) => (
              <div className="reminder-item" key={r.id}>
                <div className="reminder-time">{r.time_display}</div>
                <div>
                  <strong>{r.medicine_name}</strong>
                  <span>{r.dose || "Scheduled dose"}</span>
                </div>
                <span
                  className={
                    r.display_status === "Done"
                      ? "reminder-status"
                      : "pending-status"
                  }
                >
                  {r.display_status}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="dashboard-panel">
          <div className="panel-header">
            <div>
              <h3>Quick Actions</h3>
              <p>Frequently used features</p>
            </div>
          </div>

          <div className="quick-actions">
            <button onClick={() => setActivePage("Scanner")}>
              <span>📷</span>
              <div>
                <strong>Scan Medicine</strong>
                <small>Upload prescription or medicine strip</small>
              </div>
            </button>
            <button onClick={() => setActivePage("Interaction Graph")}>
              <span>🔗</span>
              <div>
                <strong>Interaction Graph</strong>
                <small>View medicine relationships</small>
              </div>
            </button>
            <button onClick={() => setActivePage("AI Assistant")}>
              <span>🤖</span>
              <div>
                <strong>AI Assistant</strong>
                <small>Get medication information</small>
              </div>
            </button>
          </div>
        </div>
      </section>

      <div className="dashboard-disclaimer">
        <span>ⓘ</span>
        <p>{data.disclaimer}</p>
      </div>
    </div>
  );
}

export default Dashboard;
