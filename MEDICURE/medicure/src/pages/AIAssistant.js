import React, { useEffect, useRef, useState } from "react";
import { api } from "../api";

function AIAssistant({ user }) {
  const [messages, setMessages] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    api
      .chatHistory()
      .then((h) => {
        const past = h.messages.map((m) => ({ role: m.role, text: m.text, sources: m.sources }));
        setMessages([{ role: "ai", text: h.greeting }, ...past]);
        setSuggestions(h.suggestions);
      })
      .catch((e) => setMessages([{ role: "ai", text: e.message }]));
  }, []);

  useEffect(() => {
    if (endRef.current) endRef.current.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async (text) => {
    const msg = (text ?? input).trim();
    if (!msg || sending) return;
    setInput("");
    setSending(true);
    setMessages((m) => [...m, { role: "user", text: msg }]);
    try {
      const res = await api.chat(msg);
      setMessages((m) => [...m, { role: "ai", text: res.reply, sources: res.sources }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "ai", text: e.message }]);
    }
    setSending(false);
  };

  return (
    <section className="page">
      <div className="page-intro">
        <p className="eyebrow">GROUNDED AI ASSISTANT</p>
        <h2>Ask about your medication safety</h2>
        <p>
          Answers are built from your own safety findings and MEDIGUARD's
          knowledge base. This assistant does not diagnose or change treatment.
        </p>
      </div>

      <div className="assistant-layout">
        <div className="panel chat-panel">
          <div className="chat-header">
            <div className="assistant-avatar">✦</div>
            <div>
              <strong>MEDIGUARD AI</strong>
              <span>Medication information assistant</span>
            </div>
            <span className="online-pill">Online</span>
          </div>

          <div className="chat-messages">
            {messages.map((m, i) => (
              <div className={`chat-message ${m.role}`} key={i}>
                <div className="message-avatar">
                  {m.role === "ai" ? "AI" : (user && user.initials) || "ME"}
                </div>
                <div>
                  <p>{m.text}</p>
                  {m.sources && m.sources.length > 0 && (
                    <small>Source: {m.sources.join("; ")}</small>
                  )}
                </div>
              </div>
            ))}
            {sending && (
              <div className="chat-message ai">
                <div className="message-avatar">AI</div>
                <div><p>Thinking…</p></div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          <div className="suggestions">
            {suggestions.map((s) => (
              <button key={s} onClick={() => send(s)}>{s}</button>
            ))}
          </div>

          <div className="chat-input">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder="Ask about a warning, medicine or change…"
              maxLength={1000}
            />
            <button onClick={() => send()} disabled={sending}>Send</button>
          </div>
        </div>

        <div className="panel assistant-side">
          <p className="eyebrow">HOW IT STAYS RELIABLE</p>
          <h2>Grounded answers</h2>
          <div className="ai-step"><span>1</span><div><strong>Your data first</strong><p>Uses your current medicines and detected findings.</p></div></div>
          <div className="ai-step"><span>2</span><div><strong>Curated knowledge</strong><p>Explains using MEDIGUARD's interaction rules.</p></div></div>
          <div className="ai-step"><span>3</span><div><strong>Professional advice</strong><p>Always points you back to a doctor or pharmacist.</p></div></div>
        </div>
      </div>
    </section>
  );
}

export default AIAssistant;
