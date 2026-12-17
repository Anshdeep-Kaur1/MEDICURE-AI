// Drop into medicure/src/api.js. Set REACT_APP_API_URL in .env if the backend is not on localhost:8000.
const BASE = process.env.REACT_APP_API_URL || "http://localhost:8000/api/v1";
const TOKEN_KEY = "MediGuardToken";

export const getToken = () =>
  localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY);
export const setToken = (token, remember) => {
  localStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(TOKEN_KEY);
  (remember ? localStorage : sessionStorage).setItem(TOKEN_KEY, token);
};
export const clearToken = () => {
  localStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(TOKEN_KEY);
};

// Turns FastAPI errors into { message, fields: {email: "...", password: "..."} } for your setErrors().
function parseError(status, data) {
  const err = new Error("Something went wrong. Please try again.");
  err.status = status;
  err.fields = {};
  if (data && Array.isArray(data.detail)) {
    data.detail.forEach((d) => {
      const field = d.loc[d.loc.length - 1];
      const msg = String(d.msg).replace(/^Value error,\s*/, "");
      err.fields[field] = msg;
    });
    err.message = Object.values(err.fields)[0] || err.message;
  } else if (data && typeof data.detail === "string") {
    err.message = data.detail;
  }
  return err;
}

async function request(path, { method = "GET", body, form, auth = true } = {}) {
  const headers = {};
  if (auth && getToken()) headers.Authorization = `Bearer ${getToken()}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";
  let res;
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      headers,
      body: form || (body !== undefined ? JSON.stringify(body) : undefined),
    });
  } catch (e) {
    throw new Error("Cannot reach the server. Is the backend running on port 8000?");
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && auth) {
      clearToken(); // expired/invalid token -> back to login
      window.location.assign("/login");
    }
    throw parseError(res.status, data);
  }
  return data;
}

export const api = {
  // auth
  signup: (f) => request("/auth/signup", { method: "POST", auth: false, body: {
    name: f.name, email: f.email, phone: f.phone, password: f.password,
    confirm_password: f.confirmPassword, terms: f.terms } }),
  login: async (email, password, remember = false) => {
    const data = await request("/auth/login", { method: "POST", auth: false,
      body: { email, password, remember_me: remember } });
    setToken(data.access_token, remember);
    return data.user;
  },
  logout: () => clearToken(),
  me: () => request("/auth/me"),
  forgotPassword: (email) => request("/auth/forgot-password", { method: "POST", auth: false, body: { email } }),
  resetPassword: (token, new_password) => request("/auth/reset-password", { method: "POST", auth: false, body: { token, new_password } }),
  // pages
  dashboard: () => request("/dashboard"),
  medicines: () => request("/medicines"),
  addMedicine: (m) => request("/medicines", { method: "POST", body: m }),
  updateMedicine: (id, patch) => request(`/medicines/${id}`, { method: "PATCH", body: patch }),
  deleteMedicine: (id) => request(`/medicines/${id}`, { method: "DELETE" }),
  catalog: (q = "") => request(`/medicines/catalog?q=${encodeURIComponent(q)}`),
  simulate: (m) => request("/medicines/simulate", { method: "POST", body: m }),
  reminders: (date) => request(`/reminders${date ? `?date=${date}` : ""}`),
  addReminder: (medicine_id, time) => request("/reminders", { method: "POST", body: { medicine_id, time } }),
  markTaken: (id) => request(`/reminders/${id}/taken`, { method: "POST" }),
  undoTaken: (id) => request(`/reminders/${id}/taken`, { method: "DELETE" }),
  warnings: () => request("/warnings"),
  graph: () => request("/graph"),
  snapshots: () => request("/history/snapshots"),
  saveSnapshot: (label) => request("/history/snapshots", { method: "POST", body: { label } }),
  compare: (prev, cur) => request(`/history/compare${prev ? `?previous_id=${prev}${cur ? `&current_id=${cur}` : ""}` : ""}`),
  report: () => request("/history/report"),
  scanImage: (file) => { const f = new FormData(); f.append("file", file); return request("/scanner/analyze", { method: "POST", form: f }); },
  matchText: (lines) => request("/scanner/match-text", { method: "POST", body: { lines } }),
  confirmScan: (items) => request("/scanner/confirm", { method: "POST", body: { items } }),
  chat: (message) => request("/assistant/chat", { method: "POST", body: { message } }),
  chatHistory: () => request("/assistant/history"),
};

export const fmtDate = (d) =>
  d ? new Date(d).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" }) : "";
