import { useState } from "react";
import { api, setStoredToken } from "../api";

export default function AuthModal({ onClose, onAuthSuccess }) {
  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res =
        mode === "register"
          ? await api.register({ name, email, password })
          : await api.login({ email, password });
      setStoredToken(res.access_token);
      onAuthSuccess(res.user);
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 14,
          }}
        >
          <h2 style={{ margin: 0, fontSize: "1.15rem" }}>
            {mode === "login" ? "Sign In to Invest & More" : "Create Free Account"}
          </h2>
          <button className="btn btn-sm" onClick={onClose}>
            ✕
          </button>
        </div>

        {error ? <div className="error-banner">{error}</div> : null}

        <form onSubmit={submit} style={{ display: "grid", gap: 11 }}>
          {mode === "register" ? (
            <input
              className="input"
              placeholder="Your Name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          ) : null}
          <input
            className="input"
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            className="input"
            type="password"
            placeholder="Password (min 6 chars)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={6}
          />
          <button className="btn btn-primary" disabled={loading}>
            {loading
              ? "Please wait..."
              : mode === "login"
              ? "Sign In"
              : "Create Account"}
          </button>
        </form>

        <div
          className="muted"
          style={{ marginTop: 14, fontSize: "0.85rem", textAlign: "center" }}
        >
          {mode === "login" ? (
            <>
              New here?{" "}
              <button
                className="btn btn-sm"
                type="button"
                onClick={() => setMode("register")}
              >
                Register free
              </button>
            </>
          ) : (
            <>
              Already registered?{" "}
              <button
                className="btn btn-sm"
                type="button"
                onClick={() => setMode("login")}
              >
                Sign in
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
