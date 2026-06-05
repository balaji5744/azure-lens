import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { api } from "../api";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.login(email, password);
      localStorage.setItem("token", res.token);
      localStorage.setItem("email", res.email);
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-grid flex items-center justify-center p-4 relative">
      {/* Scan line */}
      <div className="scan-line" />

      {/* Ambient glow */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-accent/5 rounded-full blur-3xl pointer-events-none" />

      <div className="w-full max-w-md relative z-10">
        {/* Logo */}
        <div className="text-center mb-10 fade-up">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-accent/10 border border-accent/20 mb-4 relative">
            <span className="font-display text-xl font-bold text-accent">
              AI
            </span>
            <div className="absolute -top-1 -right-1 w-3 h-3 bg-accent rounded-full animate-pulse" />
          </div>
          <h1 className="font-display text-xl font-bold tracking-widest text-white">
            COST<span className="text-accent">DETECTIVE</span>
          </h1>
          <p className="text-subtle text-sm mt-2">
            AI-powered Azure cost intelligence
          </p>
        </div>

        {/* Card */}
        <div className="glass-card p-8 fade-up-1">
          <h2 className="font-display text-sm font-semibold tracking-widest text-white/80 mb-6 uppercase">
            // Sign In
          </h2>

          {error && (
            <div className="mb-5 px-4 py-3 rounded-lg bg-danger/8 border border-danger/25 text-danger text-sm font-mono">
              ✕ {error}
            </div>
          )}

          <form onSubmit={submit} className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-mono text-subtle uppercase tracking-wider">
                Email address
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="you@company.com"
                className="input-neon"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-mono text-subtle uppercase tracking-wider">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="••••••••"
                className="input-neon"
              />
            </div>

            <div className="pt-2">
              <button
                type="submit"
                disabled={loading}
                className="btn-neon w-full py-3 flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="spinner-neon" />
                    <span>Authenticating...</span>
                  </>
                ) : (
                  <span>Sign In →</span>
                )}
              </button>
            </div>
          </form>

          <p className="text-center text-sm text-subtle mt-6">
            No account?{" "}
            <Link
              to="/signup"
              className="text-accent hover:text-white transition-colors"
            >
              Create one
            </Link>
          </p>
        </div>

        <p className="text-center text-xs text-muted mt-6 font-mono fade-up-2">
          Secured with JWT · Powered by GPT-4o
        </p>
      </div>
    </div>
  );
}
