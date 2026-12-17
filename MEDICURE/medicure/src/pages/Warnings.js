import React, { useEffect, useState } from "react";
import { api } from "../api";
import { Loading, ErrorNote } from "../components/Status";

function Warnings() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(0);

  useEffect(() => {
    api.warnings().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;

  const { summary, warnings } = data;

  return (
    <section className="page">
      <div className="page-intro">
        <p className="eyebrow">EXPLAINABLE SAFETY</p>
        <h2>Warnings with reasons</h2>
        <p>
          MEDIGUARD does not only show an alert. It presents the detected
          relationship, possible significance and supporting information.
        </p>
      </div>

      <div className="risk-summary">
        <div><span>High Risk</span><strong>{summary.high}</strong></div>
        <div><span>Caution</span><strong>{summary.caution}</strong></div>
        <div><span>Informational</span><strong>{summary.info}</strong></div>
        <div><span>Total Flags</span><strong>{summary.total}</strong></div>
      </div>

      {summary.coverage_note && (
        <div className="info-strip" style={{ marginBottom: 16 }}>
          <span>!</span>
          <div>
            <strong>Incomplete check</strong>
            <p>{summary.coverage_note}</p>
          </div>
        </div>
      )}

      {warnings.length === 0 && (
        <div className="panel" style={{ textAlign: "center", color: "#8992a3", fontSize: 12 }}>
          No warnings found for your current medicines in the checked rules.
        </div>
      )}

      <div className="warning-list">
        {warnings.map((item, index) => (
          <div className={`explain-warning ${item.level.toLowerCase()}`} key={item.id}>
            <button
              className="warning-summary"
              onClick={() => setOpen(open === index ? -1 : index)}
            >
              <div className="warning-summary-left">
                <span className="risk-pill">{item.level}</span>
                <div>
                  <h3>{item.title}</h3>
                  <p>{item.pair}</p>
                </div>
              </div>
              <span>{open === index ? "−" : "+"}</span>
            </button>

            {open === index && (
              <div className="warning-explanation">
                <div className="reason-chain">
                  <div><span>1</span><strong>What was detected?</strong><p>{item.reason}</p></div>
                  <div><span>2</span><strong>Why might it matter?</strong><p>{item.effect}</p></div>
                  <div><span>3</span><strong>What should be considered?</strong><p>{item.action}</p></div>
                </div>
                <div className="source-card">
                  <div>
                    <span className="source-icon">✓</span>
                    <div>
                      <strong>Evidence / Source</strong>
                      <p>{item.source}</p>
                    </div>
                  </div>
                  <span className="verified-label">Grounded information</span>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="disclaimer">{data.disclaimer}</div>
    </section>
  );
}

export default Warnings;
