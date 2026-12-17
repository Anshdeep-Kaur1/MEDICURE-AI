import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

function Signup() {

  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    name: "",
    email: "",
    phone: "",
    password: "",
    confirmPassword: "",
    terms: false
  });

  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);

  const handleChange = (e) => {

    const { name, value, type, checked } = e.target;

    setFormData({
      ...formData,
      [name]: type === "checkbox" ? checked : value
    });

    setErrors({
      ...errors,
      [name]: ""
    });
  };

  const validate = () => {

    const newErrors = {};


    if (!formData.name.trim()) {

      newErrors.name = "Full name is required.";

    } else if (formData.name.trim().length < 3) {

      newErrors.name =
        "Name must contain at least 3 characters.";

    } else if (!/^[a-zA-Z\s]+$/.test(formData.name)) {

      newErrors.name =
        "Name should contain only letters.";
    }

    if (!formData.email.trim()) {

      newErrors.email = "Email is required.";

    } else if (
      !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)
    ) {

      newErrors.email =
        "Enter a valid email address.";
    }


    if (!formData.phone.trim()) {

      newErrors.phone = "Phone number is required.";

    } else if (!/^[6-9]\d{9}$/.test(formData.phone)) {

      newErrors.phone =
        "Enter a valid 10-digit Indian mobile number.";
    }


    if (!formData.password) {

      newErrors.password =
        "Password is required.";

    } else if (formData.password.length < 8) {

      newErrors.password =
        "Password must contain at least 8 characters.";

    } else if (!/[A-Z]/.test(formData.password)) {

      newErrors.password =
        "Password must contain at least one uppercase letter.";

    } else if (!/[a-z]/.test(formData.password)) {

      newErrors.password =
        "Password must contain at least one lowercase letter.";

    } else if (!/[0-9]/.test(formData.password)) {

      newErrors.password =
        "Password must contain at least one number.";

    } else if (!/[!@#$%^&*]/.test(formData.password)) {

      newErrors.password =
        "Password must contain at least one special character.";
    }


    if (!formData.confirmPassword) {

      newErrors.confirmPassword =
        "Please confirm your password.";

    } else if (
      formData.password !== formData.confirmPassword
    ) {

      newErrors.confirmPassword =
        "Passwords do not match.";
    }


    if (!formData.terms) {

      newErrors.terms =
        "You must agree to the terms and privacy policy.";
    }

    return newErrors;
  };


  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const validationErrors = validate();

    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    setLoading(true);
    try {
      await api.signup({
        name: formData.name.trim(),
        email: formData.email.trim(),
        phone: formData.phone,
        password: formData.password,
        confirmPassword: formData.confirmPassword,
        terms: formData.terms,
      });

      alert("Account created successfully! Please login.");
      navigate("/login");
    } catch (err) {
      const f = err.fields || {};
      const mapped = {};
      ["name", "email", "phone", "password", "terms"].forEach((k) => {
        if (f[k]) mapped[k] = f[k];
      });
      if (f.confirm_password) mapped.confirmPassword = f.confirm_password;
      if (f.body) mapped.general = f.body;
      if (Object.keys(mapped).length === 0) mapped.general = err.message;
      setErrors(mapped);
    }
    setLoading(false);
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
            🛡️ Welcome to MediGuard
          </div>

          <h1>
            Start your journey
            <span> toward safer medication.</span>
          </h1>

          <p>
            Create your personalized medication profile
            and keep your medicines organized.
          </p>

          <div className="auth-benefit">
            ✓ Scan and identify medicines
          </div>

          <div className="auth-benefit">
            ✓ Detect potential interactions
          </div>

          <div className="auth-benefit">
            ✓ Receive explainable safety warnings
          </div>

          <div className="auth-benefit">
            ✓ Manage reminders and medication history
          </div>

        </div>

      </div>


      <div className="auth-right">

        <div className="auth-card signup-card">

          <div className="auth-heading">

            <h1>Create Account</h1>

            <p>
              Create your MediGuard account to get started.
            </p>

          </div>


          {errors.general && (
            <div className="error-box">{errors.general}</div>
          )}

          <form onSubmit={handleSubmit}>


            <div className="input-group">

              <label>Full Name</label>

              <input
                type="text"
                name="name"
                placeholder="Enter your full name"
                value={formData.name}
                onChange={handleChange}
              />

              {errors.name && (
                <small className="field-error">
                  {errors.name}
                </small>
              )}

            </div>


            <div className="input-group">

              <label>Email Address</label>

              <input
                type="email"
                name="email"
                placeholder="example@email.com"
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

              <label>Mobile Number</label>

              <input
                type="tel"
                name="phone"
                placeholder="10-digit mobile number"
                maxLength="10"
                value={formData.phone}
                onChange={handleChange}
              />

              {errors.phone && (
                <small className="field-error">
                  {errors.phone}
                </small>
              )}

            </div>


            <div className="input-group">

              <label>Password</label>

              <div className="password-wrapper">

                <input
                  type={showPassword ? "text" : "password"}
                  name="password"
                  placeholder="Create a strong password"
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

              <small className="password-hint">
                8+ characters, uppercase, lowercase,
                number and special character.
              </small>

              {errors.password && (
                <small className="field-error">
                  {errors.password}
                </small>
              )}

            </div>


            <div className="input-group">

              <label>Confirm Password</label>

              <input
                type="password"
                name="confirmPassword"
                placeholder="Re-enter your password"
                value={formData.confirmPassword}
                onChange={handleChange}
              />

              {errors.confirmPassword && (
                <small className="field-error">
                  {errors.confirmPassword}
                </small>
              )}

            </div>


            <div className="terms">

              <label>

                <input
                  type="checkbox"
                  name="terms"
                  checked={formData.terms}
                  onChange={handleChange}
                />

                <span>
                  I agree to the Terms of Service and
                  Privacy Policy.
                </span>

              </label>

              {errors.terms && (
                <small className="field-error">
                  {errors.terms}
                </small>
              )}

            </div>


            <button
              type="submit"
              className="auth-submit" disabled={loading}
            >
              Create Account →
            </button>

          </form>


          <div className="auth-switch">

            Already have an account?

            <button
              onClick={() => navigate("/login")}
            >
              Login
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

export default Signup;