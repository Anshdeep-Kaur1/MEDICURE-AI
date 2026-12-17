import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { Loading, ErrorNote } from "../components/Status";

const inputStyle = {
  border: "1px solid #dfe5ed",
  borderRadius: 10,
  padding: 10,
  fontSize: 11,
  background: "#fff",
  color: "#4a566b",
};

function Reminders() {
  const [data, setData] = useState(null);
  const [meds, setMeds] = useState([]);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ medicine_id: "", time: "" });

  const load = useCallback(() => {
    api.reminders().then(setData).catch((e) => setError(e.message));
    api
      .medicines()
      .then((l) => setMeds(l.filter((m) => m.status === "Active")))
      .catch(() => {});
  }, []);

  useEffect(load, [load]);

  const act = async (fn) => {
    setError("");
    try {
      await fn();
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const addReminder = (e) => {
    e.preventDefault();
    if (!form.medicine_id || !form.time) {
      setError("Choose a medicine and a time.");
      return;
    }
    act(async () => {
      await api.addReminder(Number(form.medicine_id), form.time);
      setForm({ medicine_id: "", time: "" });
      setShowForm(false);
    });
  };

  if (!data && !error) return <Loading />;

  return (
    <section className="page">
      <div className="page-intro-row">
        <div className="page-intro">
          <p className="eyebrow">SMART SCHEDULE</p>
          <h2>Medication timeline</h2>
          <p>
            Track scheduled doses and surface timing-related safety information
            alongside reminders.
          </p>
        </div>
        <button className="primary-button" onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "+ Add Reminder"}
        </button>
      </div>

      {error && <ErrorNote message={error} />}

      {showForm && (
        <form className="panel" onSubmit={addReminder} style={{ marginBottom: 18, display: "flex", gap: 10 }}>
          <select
            style={{ ...inputStyle, flex: 1 }}
            value={form.medicine_id}
            onChange={(e) => setForm({ ...form, medicine_id: e.target.value })}
          >
            <option value="">Select medicine</option>
            {meds.map((m) => (
              <option key={m.id} value={m.id}>{m.name}</option>
            ))}
          </select>
          <input
            style={inputStyle}
            type="time"
            value={form.time}
            onChange={(e) => setForm({ ...form, time: e.target.value })}
          />
          <button className="primary-button">Save reminder</button>
        </form>
      )}

      <div className="timeline-large">
        {data && data.items.length === 0 && (
          <p style={{ padding: 24, textAlign: "center", color: "#8992a3", fontSize: 12 }}>
            No reminders yet. Add a medicine with a time, or create a reminder above.
          </p>
        )}
        {data &&
          data.items.map((r) => {
            const isTaken = r.status === "Taken";
            const review = r.timing_review && !isTaken;
            return (
              <div className={`reminder-row ${isTaken ? "taken" : ""}`} key={r.id}>
                <div className="reminder-time">{r.time_display}</div>
                <div className="reminder-line"><span></span></div>
                <div className="reminder-main">
                  <div className="reminder-icon">💊</div>
                  <div>
                    <h3>{r.medicine_name}</h3>
                    <p>{r.dose || "Dose not set"} · Scheduled dose</p>
                  </div>
                </div>
                <div className="reminder-status">
                  <span className={`status-label ${review ? "review" : isTaken ? "done" : "upcoming"}`}>
                    {review ? "Timing review" : r.status}
                  </span>
                  {!isTaken && (
                    <button className="secondary-button small" onClick={() => act(() => api.markTaken(r.id))}>
                      Mark taken
                    </button>
                  )}
                  {isTaken && (
                    <button className="secondary-button small" onClick={() => act(() => api.undoTaken(r.id))}>
                      Undo
                    </button>
                  )}
                </div>
              </div>
            );
          })}
      </div>

      <div className="info-strip">
        <span>!</span>
        <div>
          <strong>Safety-aware reminders</strong>
          <p>{(data && data.note) || "Reminders organize the schedule but do not change prescribed doses or instructions."}</p>
        </div>
      </div>
    </section>
  );
}

export default Reminders;
