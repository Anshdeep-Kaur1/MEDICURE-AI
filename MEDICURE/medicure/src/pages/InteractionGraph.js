import React, { useEffect, useState } from "react";
import { api } from "../api";
import { Loading, ErrorNote } from "../components/Status";

const EDGE_COLOR = { interaction: "#2563eb", ingredient: "#8b5cf6", timing: "#f59e0b" };

function InteractionGraph({ setActivePage }) {
  const [graph, setGraph] = useState(null);
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState(null);

  useEffect(() => {
    api
      .graph()
      .then((g) => {
        setGraph(g);
        if (g.nodes.length) setSelectedId(g.nodes[0].id);
      })
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <ErrorNote message={error} />;
  if (!graph) return <Loading />;

  const n = graph.nodes.length;
  const pos = {};
  graph.nodes.forEach((node, i) => {
    const angle = (2 * Math.PI * i) / Math.max(n, 1) - Math.PI / 2;
    pos[node.id] = { x: 50 + 34 * Math.cos(angle), y: 50 + 34 * Math.sin(angle) };
  });

  const selected = graph.nodes.find((x) => x.id === selectedId) || null;
  const flagged = selected && (selected.relationship_count > 0 || selected.notes.length > 0);

  return (
    <section className="page">
      <div className="page-intro">
        <p className="eyebrow">MEDICINE RELATIONSHIPS</p>
        <h2>Interaction graph</h2>
        <p>
          Visualize how your medicines relate to each other. Select a medicine
          to see its connections.
        </p>
      </div>

      <div className="graph-layout">
        <div className="panel">
          <div className="graph-canvas">
            <svg className="graph-lines">
              {graph.edges.map((e) => (
                <line
                  key={e.warning_id}
                  x1={`${pos[e.source].x}%`}
                  y1={`${pos[e.source].y}%`}
                  x2={`${pos[e.target].x}%`}
                  y2={`${pos[e.target].y}%`}
                  style={{ stroke: EDGE_COLOR[e.type] || "#cbd7e8", strokeWidth: 3 }}
                />
              ))}
            </svg>

            <div className="graph-center">
              Patient
              <br />
              Profile
            </div>

            {graph.nodes.map((node) => (
              <button
                key={node.id}
                className={`graph-node ${selectedId === node.id ? "selected" : ""}`}
                style={{
                  left: `${pos[node.id].x}%`,
                  top: `${pos[node.id].y}%`,
                  transform: "translate(-50%, -50%)",
                }}
                onClick={() => setSelectedId(node.id)}
              >
                {node.name}
              </button>
            ))}

            {n === 0 && (
              <p style={{ position: "absolute", bottom: 20, width: "100%", textAlign: "center", fontSize: 11, color: "#8992a3" }}>
                Add medicines to see the graph.
              </p>
            )}
          </div>

          <div className="graph-legend">
            <span><i className="legend-dot"></i> Interaction ({graph.legend.interaction})</span>
            <span><i className="legend-dot ingredient"></i> Same ingredient ({graph.legend.ingredient})</span>
            <span><i className="legend-dot timing"></i> Timing ({graph.legend.timing})</span>
          </div>
        </div>

        <div className="panel">
          <p className="eyebrow">SELECTED MEDICINE</p>
          {selected ? (
            <>
              <h2>{selected.name}</h2>
              <div className="graph-score">
                <strong>{selected.relationship_count}</strong>
                <span>relationships found</span>
              </div>
              <div className="detail-alert">
                <span>{flagged ? "⚠️" : "✅"}</span>
                <div>
                  <strong>{flagged ? "Review recommended" : "Nothing to review"}</strong>
                  <p>{selected.explanation}</p>
                </div>
              </div>
              <button className="primary-button" onClick={() => setActivePage("Warnings")}>
                View explanation
              </button>
            </>
          ) : (
            <p className="panel-description">No medicine selected.</p>
          )}
        </div>
      </div>
    </section>
  );
}

export default InteractionGraph;
