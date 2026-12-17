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

const emptyForm = { name: "", ingredient: "", dose: "", time: "", food: "any" };

function Medicines({ setActivePage }) {
  const [medicines, setMedicines] = useState(null);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");

  const [simName, setSimName] = useState("");
  const [options, setOptions] = useState([]);
  const [simulation, setSimulation] = useState(null);
  const [simLoading, setSimLoading] = useState(false);

  const load = useCallback(() => {
    api
      .medicines()
      .then((list) => setMedicines(list.filter((m) => m.status === "Active")))
      .catch((e) => setError(e.message));
  }, []);

  useEffect(load, [load]);

  const setField = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const addMedicine = async (e) => {
    e.preventDefault();
    setError("");
    setNotice("");
    if (!form.name.trim()) {
      setError("Medicine name is required.");
      return;
    }
    setSaving(true);
    try {
      const res = await api.addMedicine({
        name: form.name.trim(),
        ingredient: form.ingredient.trim() || null,
        dose: form.dose.trim() || null,
        time: form.time || null,
        food_instruction: form.food,
      });
      const n = res.new_warnings.length;
      setNotice(
        n
          ? `${res.medicine.name} added. ${n} new safety finding(s): ${res.new_warnings
              .map((w) => `[${w.level}] ${w.title}`)
              .join("; ")}`
          : `${res.medicine.name} added. No new safety findings in the checked rules.`
      );
      setForm(emptyForm);
      setShowForm(false);
      load();
    } catch (err) {
      setError(err.fields && Object.values(err.fields)[0] ? Object.values(err.fields)[0] : err.message);
    }
    setSaving(false);
  };

  const stopMedicine = async (m) => {
    try {
      await api.updateMedicine(m.id, { status: "Stopped" });
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const deleteMedicine = async (m) => {
    if (!window.confirm(`Delete ${m.name} permanently?`)) return;
    try {
      await api.deleteMedicine(m.id);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const onSimChange = (value) => {
    setSimName(value);
    setSimulation(null);
    if (value.trim()) {
      api.catalog(value.trim()).then((r) => setOptions(r.items)).catch(() => {});
    }
  };

  const runSimulation = async () => {
    if (!simName.trim()) return;
    setSimLoading(true);
    setError("");
    try {
      setSimulation(await api.simulate({ name: simName.trim() }));
    } catch (err) {
      setError(err.message);
    }
    setSimLoading(false);
  };

  if (!medicines && !error) return <Loading />;

  return (
    <section className="page">
      <div className="page-intro-row">
        <div className="page-intro">
          <p className="eyebrow">MEDICATION PROFILE</p>
          <h2>Your medicines</h2>
          <p>
            Manage your current medication profile and preview safety
            implications before adding a new medicine.
          </p>
        </div>
        <button className="primary-button" onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "+ Add Medicine"}
        </button>
      </div>

      {error && <ErrorNote message={error} />}
      {notice && (
        <div className="info-strip" style={{ marginBottom: 16 }}>
          <span>!</span>
          <div>
            <strong>Saved</strong>
            <p>{notice}</p>
            <button className="text-button" onClick={() => setActivePage("Warnings")}>
              Review warnings →
            </button>
          </div>
        </div>
      )}

      {showForm && (
        <form className="panel" onSubmit={addMedicine} style={{ marginBottom: 18 }}>
          <div className="panel-heading">
            <h2>Add a medicine</h2>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10 }}>
            <input style={inputStyle} name="name" placeholder="Medicine name (e.g. Dolo 650)" value={form.name} onChange={setField} />
            <input style={inputStyle} name="ingredient" placeholder="Active ingredient (optional)" value={form.ingredient} onChange={setField} />
            <input style={inputStyle} name="dose" placeholder="Dose (e.g. 500 mg)" value={form.dose} onChange={setField} />
            <input style={inputStyle} type="time" name="time" value={form.time} onChange={setField} title="Scheduled time" />
            <select style={inputStyle} name="food" value={form.food} onChange={setField}>
              <option value="any">Food: any</option>
              <option value="before_food">Before food</option>
              <option value="after_food">After food</option>
              <option value="with_food">With food</option>
              <option value="empty_stomach">Empty stomach</option>
            </select>
            <button className="primary-button" disabled={saving}>
              {saving ? "Saving…" : "Save medicine"}
            </button>
          </div>
        </form>
      )}

      {medicines && medicines.length === 0 && (
        <div className="panel" style={{ marginBottom: 18, textAlign: "center", color: "#8992a3", fontSize: 12 }}>
          No medicines yet. Click “+ Add Medicine” to start.
        </div>
      )}

      <div className="medicine-grid">
        {(medicines || []).map((m) => (
          <div className="medicine-card" key={m.id}>
            <div className="medicine-card-top">
              <div className="pill-icon">💊</div>
              <span className="active-pill">{m.status}</span>
            </div>
            <h3>{m.name}</h3>
            <p>
              {m.resolved_ingredients.length
                ? m.resolved_ingredients.join(", ")
                : "Ingredient not recognised"}
            </p>
            <div className="medicine-details">
              <span>Dosage <strong>{m.dose || "—"}</strong></span>
              <span>Schedule <strong>{m.time_display || "Not set"}</strong></span>
            </div>
            <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
              <button className="secondary-button small" onClick={() => stopMedicine(m)}>Stop</button>
              <button className="secondary-button small" onClick={() => deleteMedicine(m)}>Delete</button>
            </div>
          </div>
        ))}
      </div>

      <div className="panel what-if-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">UNIQUE FEATURE</p>
            <h2>What-If Safety Simulation</h2>
          </div>
          <span className="ai-badge">AI Simulation</span>
        </div>
        <p className="panel-description">
          Preview possible conflicts before adding a new medicine. This is a
          simulation only and does not recommend taking or stopping medication.
        </p>

        <div className="simulation-controls">
          <input
            style={{ ...inputStyle, flex: 1 }}
            list="med-catalog"
            placeholder="Type a medicine to simulate (e.g. Aspirin)"
            value={simName}
            onChange={(e) => onSimChange(e.target.value)}
          />
          <datalist id="med-catalog">
            {options.map((o) => (
              <option key={o} value={o} />
            ))}
          </datalist>
          <button className="primary-button" onClick={runSimulation} disabled={simLoading}>
            {simLoading ? "Checking…" : "Run Safety Simulation"}
          </button>
        </div>

        {simulation && (
          <div className="simulation-result">
            <div className="simulation-header">
              <div>
                <span className="eyebrow">SIMULATION RESULT</span>
                <h3>If {simulation.medicine} is added</h3>
              </div>
              <span className="caution-pill">{simulation.result}</span>
            </div>
            <div className="simulation-grid">
              <div><strong>{simulation.potential_interactions}</strong><span>Potential interaction</span></div>
              <div><strong>{simulation.duplicate_ingredients}</strong><span>Duplicate ingredients</span></div>
              <div><strong>{simulation.timing_considerations}</strong><span>Timing consideration</span></div>
              <div><strong>{simulation.items_to_review}</strong><span>Items to review</span></div>
            </div>
            <div className="explanation-box">
              <strong>MEDIGUARD explanation</strong>
              <p>{simulation.explanation}</p>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}

export default Medicines;
