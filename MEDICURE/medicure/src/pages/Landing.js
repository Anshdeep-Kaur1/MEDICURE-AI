import React from "react";
import { useNavigate } from "react-router-dom";

function Landing() {
  const navigate = useNavigate();

  return (
    <div className="landing-page">

      <nav className="landing-navbar">

        <div className="brand">
          <div className="brand-icon">✚</div>

          <div>
            <h2>MediGuard</h2>
            <span>Medication Safety Assistant</span>
          </div>
        </div>

        <div className="nav-buttons">

          <button
            className="nav-login"
            onClick={() => navigate("/login")}
          >
            Login
          </button>

          <button
            className="nav-signup"
            onClick={() => navigate("/signup")}
          >
            Get Started
          </button>

        </div>

      </nav>


      {/* HERO SECTION */}
      <section className="hero">

        <div className="hero-content">

          <div className="hero-badge">
            🛡️ AI-Powered Medication Safety
          </div>

          <h1>
            Your Medicines.
            <br />
            <span>Safer Together.</span>
          </h1>

          <p>
            MediGuard helps you identify medicines, detect
            potential medication conflicts and understand
            safety warnings in simple language.
          </p>

          <div className="hero-buttons">

            <button
              className="primary-btn"
              onClick={() => navigate("/signup")}
            >
              Get Started →
            </button>

            <button
              className="secondary-btn"
              onClick={() => navigate("/login")}
            >
              I already have an account
            </button>

          </div>

          <div className="hero-note">
            ⚕️ Designed to assist — not replace — doctors
            or pharmacists.
          </div>

        </div>


        {/* MEDICINE CARD */}
        <div className="hero-visual">

          <div className="medical-card">

            <div className="medical-card-header">

              <div>
                <h3>Today's Analysis</h3>
              </div>

              <div className="safe-icon">
                ✓
              </div>

            </div>


            <div className="medicine-item">

              <div className="medicine-icon">
                💊
              </div>

              <div>
                <strong>Medicine A</strong>
                <small>500 mg • Morning</small>
              </div>


            </div>


            <div className="medicine-item">

              <div className="medicine-icon">
                💊
              </div>

              <div>
                <strong>Medicine B</strong>
                <small>250 mg • Evening</small>
              </div>


            </div>




            <button
              className="view-analysis"
              onClick={() => navigate("/login")}
            >
              View Full Analysis
            </button>

          </div>

        </div>

      </section>


      {/* FEATURES */}
      <section className="features">

        <div className="section-heading">

          <span>WHY MediGuard?</span>

          <h2>
            Medication safety made simple
          </h2>

          <p>
            One platform to help you understand and manage
            your medication safely.
          </p>

        </div>


        <div className="feature-grid">

          <div className="feature-card">

            <div className="feature-icon blue">
              ⌕
            </div>

            <h3>Scan Medicines</h3>

            <p>
              Identify medicines from prescriptions,
              strips and labels using intelligent scanning.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon purple">
              ⚠
            </div>

            <h3>Detect Conflicts</h3>

            <p>
              Identify drug interactions, duplicate
              ingredients, allergies and contraindications.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon green">
              💬
            </div>

            <h3>Explainable Warnings</h3>

            <p>
              Understand what a warning means, why it
              matters and what action you should consider.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon orange">
              ⏰
            </div>

            <h3>Medication Reminders</h3>

            <p>
              Keep track of your medicines and medication
              schedules in one place.
            </p>

          </div>

        </div>

      </section>


      {/* CTA */}
      <section className="landing-cta">

        <h2>
          Take a smarter approach to medication safety.
        </h2>

        <p>
          Create your MediGuard profile and organize your
          medication information in one place.
        </p>

        <button
          className="primary-btn"
          onClick={() => navigate("/signup")}
        >
          Create Free Account →
        </button>

      </section>


      <footer>

        <strong>✚ MediGuard</strong>

        <span>
          © 2026 MediGuard. For informational purposes only.
        </span>

      </footer>

    </div>
  );
}

export default Landing;