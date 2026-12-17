import React from "react";

export function Loading({ text = "Loading…" }) {
  return (
    <div className="empty-state">
      <div>⏳</div>
      <p>{text}</p>
    </div>
  );
}

export function ErrorNote({ message }) {
  return <div className="error-box">{message}</div>;
}
