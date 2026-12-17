import { useEffect, useState } from "react";

import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useNavigate,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";

import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Signup from "./pages/Signup";

import Dashboard from "./pages/Dashboard";
import Medicines from "./pages/Medicines";
import Scanner from "./pages/Scanner";
import Warnings from "./pages/Warnings";
import Reminders from "./pages/Reminders";
import History from "./pages/History";
import InteractionGraph from "./pages/InteractionGraph";
import AIAssistant from "./pages/AIAssistant";

import { api, getToken } from "./api";

import "./App.css";

function DashboardApp() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [darkMode, setDarkMode] = useState(false);
  const [user, setUser] = useState(null);

  const navigate = useNavigate();

  useEffect(() => {
    if (!getToken()) {
      navigate("/login", { replace: true });
      return;
    }
    api
      .me()
      .then(setUser)
      .catch(() => navigate("/login", { replace: true }));
  }, [navigate]);

  const handleLogout = () => {
    api.logout();
    navigate("/login");
  };

  if (!user) {
    return (
      <div className="app" style={{ padding: 40 }}>
        Loading…
      </div>
    );
  }

  const renderPage = () => {
    const props = { setActivePage, user };

    switch (activePage) {
      case "Medicines":
        return <Medicines {...props} />;
      case "Scanner":
        return <Scanner {...props} />;
      case "Warnings":
        return <Warnings {...props} />;
      case "Reminders":
        return <Reminders {...props} />;
      case "History":
        return <History {...props} />;
      case "Interaction Graph":
        return <InteractionGraph {...props} />;
      case "AI Assistant":
        return <AIAssistant {...props} />;
      case "Dashboard":
      default:
        return <Dashboard {...props} />;
    }
  };

  return (
    <div className={darkMode ? "app dark-mode" : "app"}>
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        onLogout={handleLogout}
      />

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">Medication Safety Platform</p>
            <h1>{activePage}</h1>
          </div>

          <div className="top-actions">
            <button
              className="icon-button"
              onClick={() => setDarkMode(!darkMode)}
              aria-label="Toggle theme"
            >
              {darkMode ? "☀️" : "🌙"}
            </button>

            <button
              className="icon-button"
              onClick={handleLogout}
              aria-label="Logout"
              title="Logout"
            >
              ⎋
            </button>

            <div className="profile-chip">
              <div className="avatar">{user.initials}</div>
              <div>
                <strong>{user.first_name}</strong>
                <span>Patient Profile</span>
              </div>
            </div>
          </div>
        </header>

        {renderPage()}
      </main>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/dashboard" element={<DashboardApp />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
