import React, { useCallback, useEffect, useState } from "react";
import { api, fmtDate } from "../api";
import { Loading, ErrorNote } from "../components/Status";

const TAG = {
  "Dose changed": "dose",
  "Schedule changed": "dose",
  "No change": "same",
  Added: "added",
  Removed: "removed",
};

function History() {
  const [cmp, setCmp] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [msg, setMsg] = useState("");
  const [report, setReport] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const snaps = await api.snapshots();
      setCmp(snaps.length ? await api.compare() : null);
    } catch (e) {
      setError(e.message);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const saveSnapshot = async () => {
    setError("");
    setMsg("");
    try {
      await api.saveSnapshot();
      setMsg("Snapshot saved from your current medicines.");
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const generateReport = async () => {
    setError("");
    try {
      setReport(await api.report());
    } catch (e) {
      setError(e.message);
    }
  };

  if (loading) return <Loading />;

  return (
    <section className="page">
      <div className="page-intro-row">
        <div className="page-intro">
          <p className="eyebrow">PRESCRIPTION HISTORY</p>
          <h2>Compare prescription changes</h2>
          <p>
            Review what changed between prescriptions and whether any new safety
            considerations appeared.
          </p>
        </div>
        <button className="primary-button" onClick={saveSnapshot}>
          Save current medicines as snapshot
        </button>
      </div>

      {error && <ErrorNote message={error} />}
      {msg && <p style={{ fontSize: 12, color: "#16834a" }}>{msg}</p>}

      {!cmp && (
        <div className="panel" style={{ textAlign: "center", color: "#8992a3", fontSize: 12 }}>
          No prescription snapshots yet. Add your medicines, then click “Save
          current medicines as snapshot”. After your prescription changes, save
          another one to compare.
        </div>
      )}

      {cmp && (
        <>
          <div className="comparison-header">
            <div className="prescription-card">
              <span>Previous prescription</span>
              <strong>{cmp.previous.label}</strong>
              <p>{cmp.previous.count} medicines · {fmtDate(cmp.previous.date)}</p>
            </div>
            <div className="compare-arrow">→</div>
            <div className="prescription-card current">
              <span>Current prescription</span>
              <strong>{cmp.current.label}</strong>
              <p>{cmp.current.count} medicines · {fmtDate(cmp.current.date)}</p>
            </div>
          </div>

          <div className="change-summary">
            <div><span className="change-icon add">+</span><strong>{cmp.summary.added}</strong><p>Added</p></div>
            <div><span className="change-icon remove">−</span><strong>{cmp.summary.removed}</strong><p>Removed</p></div>
            <div><span className="change-icon change">↕</span><strong>{cmp.summary.dose_changed + cmp.summary.schedule_changed}</strong><p>Changed</p></div>
            <div><span className="change-icon alert">!</span><strong>{cmp.summary.new_safety_flags}</strong><p>New safety flags</p></div>
          </div>

          <div className="panel">
            <div className="panel-heading"><h2>Detailed changes</h2></div>
            <div className="change-table">
              <div className="change-row header">
                <span>Medicine</span><span>Previous</span><span>Current</span><span>Change</span>
              </div>
              {cmp.changes.map((r) => (
                <div className="change-row" key={r.medicine}>
                  <span>{r.medicine}</span>
                  <span>{r.previous || "—"}</span>
                  <span>{r.current || "—"}</span>
                  <span className={`change-tag ${TAG[r.change] || "same"}`}>{r.change}</span>
                </div>
              ))}
            </div>

            {cmp.new_safety_flags.map((w) => (
              <div className="new-alert" key={w.id}>
                <span>⚠️</span>
                <div>
                  <strong>New safety consideration</strong>
                  <p>{w.title} — {w.pair}. {w.effect}</p>
                  <p><em>{w.action}</em></p>
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      <button className="primary-button report-button" onClick={generateReport}>
        Generate Safety Report
      </button>

      {report && (
        <div className="panel" style={{ marginTop: 16 }}>
          <div className="panel-heading">
            <h2>Safety report</h2>
            <button className="secondary-button small" onClick={() => window.print()}>Print</button>
          </div>
          <p className="panel-description">
            Generated {fmtDate(report.generated_at)} for {report.patient.name}. Score{" "}
            <strong>{report.summary.score}/100</strong> — {report.summary.status}. {report.summary.message}
          </p>
          <p style={{ fontSize: 11 }}>
            <strong>Medicines:</strong>{" "}
            {report.medicines.map((m) => `${m.name}${m.dose ? ` (${m.dose})` : ""}`).join(", ") || "None"}
          </p>
          {report.warnings.length === 0 && <p style={{ fontSize: 11 }}>No findings in the checked rules.</p>}
          {report.warnings.map((w) => (
            <p style={{ fontSize: 11 }} key={w.id}>
              <strong>[{w.level}] {w.title}</strong> ({w.pair}): {w.effect} {w.action}
            </p>
          ))}
          {report.summary.coverage_note && (
            <p style={{ fontSize: 10, color: "#a36d00" }}>{report.summary.coverage_note}</p>
          )}
          <p className="disclaimer">{report.disclaimer}</p>
        </div>
      )}
    </section>
  );
}

export default History;
