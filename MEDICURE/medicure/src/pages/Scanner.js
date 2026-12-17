import React, { useState } from "react";
import { api } from "../api";
import { ErrorNote } from "../components/Status";

const SKIP = "__skip__";

function Scanner({ setActivePage }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [results, setResults] = useState(null);
  const [choices, setChoices] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [manual, setManual] = useState("");
  const [done, setDone] = useState(null);

  const reset = () => {
    setResults(null);
    setChoices({});
    setError("");
    setDone(null);
  };

  const handleFile = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      setFile(selected);
      setPreview(URL.createObjectURL(selected));
      reset();
    }
  };

  const run = async (fn) => {
    reset();
    setBusy(true);
    try {
      const res = await fn();
      setResults(res.results);
      if (res.results.length === 0) setError("No known medicine names were found. Try a clearer image or type the names below.");
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  };

  const analyzeImage = () => run(() => api.scanImage(file));
  const analyzeText = () =>
    run(() => api.matchText(manual.split("\n").map((l) => l.trim()).filter(Boolean)));

  const pending = (results || [])
    .map((r, i) => ({ r, i }))
    .filter(({ r, i }) => r.needs_verification && choices[i] === undefined);

  const canContinue = results && results.length > 0 && pending.length === 0;

  const confirm = async () => {
    const items = results
      .map((r, i) => {
        if (!r.needs_verification) return { name: r.matched_name, dose: r.dose };
        return choices[i] && choices[i] !== SKIP ? { name: choices[i], dose: r.dose } : null;
      })
      .filter(Boolean);
    if (items.length === 0) {
      setError("No verified medicines to add.");
      return;
    }
    setBusy(true);
    try {
      setDone(await api.confirmScan(items));
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  };

  const firstPending = pending[0];

  return (
    <section className="page">
      <div className="page-intro">
        <p className="eyebrow">SMART SCANNER</p>
        <h2>Scan and verify medicines</h2>
        <p>
          Upload a prescription, medicine strip or label. Names are extracted with
          OCR, matched to the knowledge base, and uncertain results must be verified
          before being added.
        </p>
      </div>

      <div className="scanner-layout">
        <div className="panel upload-panel">
          {!file ? (
            <label className="dropzone">
              <input type="file" accept="image/png,image/jpeg,image/webp" onChange={handleFile} />
              <div className="upload-icon">↑</div>
              <h3>Upload medicine image</h3>
              <p>PNG, JPG or WEBP (max 5 MB)</p>
              <span className="primary-button">Choose Image</span>
            </label>
          ) : (
            <div className="preview-box">
              <img src={preview} alt="Uploaded medicine" />
              <label className="secondary-button upload-again">
                Replace image
                <input type="file" accept="image/png,image/jpeg,image/webp" onChange={handleFile} />
              </label>
              <button className="primary-button" onClick={analyzeImage} disabled={busy}>
                {busy ? "Analyzing…" : "Analyze Image"}
              </button>
            </div>
          )}

          <div style={{ marginTop: 16 }}>
            <p className="eyebrow">OR TYPE THE LABEL TEXT</p>
            <textarea
              value={manual}
              onChange={(e) => setManual(e.target.value)}
              placeholder={"One medicine per line, e.g.\nAmlodipin 5 mg tablets\nMetformin 500 mg"}
              rows={4}
              style={{ width: "100%", border: "1px solid #dfe5ed", borderRadius: 10, padding: 10, fontSize: 11, margin: "8px 0" }}
            />
            <button className="secondary-button" onClick={analyzeText} disabled={busy || !manual.trim()}>
              Match names
            </button>
          </div>
        </div>

        <div className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">OCR + MATCHING</p>
              <h2>Identification results</h2>
            </div>
            {results && results.length > 0 && <span className="success-pill">Analysis complete</span>}
          </div>

          {error && <ErrorNote message={error} />}

          {!results ? (
            <div className="empty-state">
              <div>◎</div>
              <h3>Waiting for an image</h3>
              <p>Upload an image and select Analyze Image, or type the names to match.</p>
            </div>
          ) : (
            <div className="verification-list">
              {results.map((r, i) => (
                <div className={`medicine-result ${r.needs_verification ? "uncertain" : ""}`} key={i}>
                  <div>
                    <strong>{r.needs_verification ? r.detected_word : r.matched_name}</strong>
                    <span>
                      {r.needs_verification
                        ? "OCR result needs verification"
                        : [r.dose, r.form].filter(Boolean).join(" · ") || "Recognised"}
                    </span>
                  </div>
                  <span className={`confidence ${r.confidence >= 0.85 && !r.needs_verification ? "high" : "medium"}`}>
                    {Math.round(r.confidence * 100)}%
                  </span>
                </div>
              ))}

              {firstPending && (
                <div className="verification-box">
                  <p className="eyebrow">VERIFY BEFORE SAFETY CHECK</p>
                  <h3>What did you mean by “{firstPending.r.detected_word}”?</h3>
                  <div className="choice-list">
                    {firstPending.r.alternatives.map((alt) => (
                      <button
                        key={alt}
                        className="choice"
                        onClick={() => setChoices({ ...choices, [firstPending.i]: alt })}
                      >
                        <span>○</span> {alt}
                        {firstPending.r.dose ? ` ${firstPending.r.dose}` : ""}
                      </button>
                    ))}
                    <button
                      className="choice"
                      onClick={() => setChoices({ ...choices, [firstPending.i]: SKIP })}
                    >
                      <span>○</span> Another medicine (skip)
                    </button>
                  </div>
                </div>
              )}

              {results.length > 0 && !done && (
                <button className="primary-button" disabled={!canContinue || busy} onClick={confirm}>
                  {busy ? "Adding…" : "Add verified medicines & run safety analysis"}
                </button>
              )}

              {done && (
                <div className="verification-box">
                  <p className="eyebrow">DONE</p>
                  <h3>
                    {done.created.length} medicine(s) added
                    {done.skipped_duplicates.length ? `, ${done.skipped_duplicates.length} already in your list` : ""}
                  </h3>
                  <p className="panel-description">
                    Safety analysis found {done.warnings.length} item(s) to review across your medicines.
                  </p>
                  <button className="primary-button" onClick={() => setActivePage("Warnings")}>
                    View warnings →
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <div className="info-strip">
        <span>✓</span>
        <div>
          <strong>Why verification matters</strong>
          <p>Uncertain OCR results should be confirmed before medication safety checks are treated as reliable.</p>
        </div>
      </div>
    </section>
  );
}

export default Scanner;
