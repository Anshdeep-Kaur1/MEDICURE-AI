import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";


function Login() {

  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    email: "",
    password: ""
  });

  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });

    setErrors({
      ...errors,
      [e.target.name]: ""
    });
  };

  const validate = () => {

    const newErrors = {};

    if (!formData.email.trim()) {
      newErrors.email = "Email is required.";
    } else if (
      !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)
    ) {
      newErrors.email = "Enter a valid email address.";
    }

    if (!formData.password) {
      newErrors.password = "Password is required.";
    } else if (formData.password.length < 6) {
      newErrors.password =
        "Password must contain at least 6 characters.";
    }

    return newErrors;
  };

  const [remember, setRemember] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const newErrors = validate();

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setLoading(true);
    setErrors({});
    try {
      await api.login(formData.email.trim(), formData.password, remember);
      navigate("/dashboard");
    } catch (err) {
      const f = err.fields || {};
      if (f.email || f.password) {
        setErrors({ email: f.email, password: f.password });
      } else {
        setErrors({ general: err.message });
      }
    }
    setLoading(false);
  };

  const handleForgot = async () => {
    if (!formData.email.trim()) {
      setErrors({ email: "Enter your email first." });
      return;
    }
    try {
      const res = await api.forgotPassword(formData.email.trim());
      alert(res.message);
    } catch (err) {
      setErrors({ general: err.message });
    }
  };

  return (
    <div className="auth-page">

      <div className="auth-left">

        <div className="auth-brand">
          <div className="brand-icon">✚</div>

          <div>
            <h2>MediGuard</h2>
            <span>Medication Safety Assistant</span>
          </div>
        </div>

        <div className="auth-left-content">

          <div className="hero-badge">
            🛡️ Medication Safety
          </div>

          <h1>
            Welcome back to
            <span> MediGuard.</span>
          </h1>

          <p>
            Manage your medicines, review safety warnings
            and keep your medication information organized.
          </p>

          <div className="auth-benefit">
            ✓ Personalized medication profile
          </div>

          <div className="auth-benefit">
            ✓ Interaction and safety checks
          </div>

          <div className="auth-benefit">
            ✓ Medication reminders
          </div>

        </div>

      </div>

      <div className="auth-right">

        <div className="auth-card">

          <div className="auth-heading">
            <h1>Login</h1>
            <p>Sign in to continue to your MediGuard account.</p>
          </div>

          {errors.general && (
            <div className="error-box">
              {errors.general}
            </div>
          )}

          <form onSubmit={handleSubmit}>

            <div className="input-group">

              <label>Email Address</label>

              <input
                type="email"
                name="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleChange}
              />

              {errors.email && (
                <small className="field-error">
                  {errors.email}
                </small>
              )}

            </div>

            <div className="input-group">

              <label>Password</label>

              <div className="password-wrapper">

                <input
                  type={showPassword ? "text" : "password"}
                  name="password"
                  placeholder="Enter your password"
                  value={formData.password}
                  onChange={handleChange}
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() =>
                    setShowPassword(!showPassword)
                  }
                >
                  {showPassword ? "Hide" : "Show"}
                </button>

              </div>

              {errors.password && (
                <small className="field-error">
                  {errors.password}
                </small>
              )}

            </div>

            <div className="form-options">

              <label>
                <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
                Remember me
              </label>

              <button
                type="button"
                className="forgot-btn"
                onClick={handleForgot}
              >
                Forgot password?
              </button>

            </div>

            <button
              type="submit"
              className="auth-submit" disabled={loading}
            >
              Login to MediGuard →
            </button>

          </form>

          <div className="auth-switch">

            Don't have an account?

            <button
              onClick={() => navigate("/signup")}
            >
              Create account
            </button>

          </div>

          <button
            className="back-home"
            onClick={() => navigate("/")}
          >
            ← Back to home
          </button>

        </div>

      </div>

    </div>
  );
}

export default Login;