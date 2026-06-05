import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

interface HistoryItem {
  id: number;
  resource_group: string;
  resources_scanned: number;
  issues_found: number;
  estimated_savings: string;
  status: string;
  created_at: string;
}

const statusConfig: Record<
  string,
  { label: string; cls: string; dot: string }
> = {
  complete: { label: "complete", cls: "text-success", dot: "bg-success" },
  pending: { label: "running", cls: "text-warn", dot: "bg-warn animate-pulse" },
  failed: { label: "failed", cls: "text-danger", dot: "bg-danger" },
};

export default function History() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    api
      .getHistory()
      .then((res) => setHistory(res.analyses))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="min-h-screen bg-grid">
      <div className="scan-line" />
      <div className="max-w-3xl mx-auto px-4 py-10 space-y-6">
        {/* Header */}
        <div className="fade-up">
          <p className="text-xs font-mono text-accent/60 uppercase tracking-widest mb-1">
            // analysis history
          </p>
          <h1 className="font-display text-2xl font-bold text-white tracking-wide">
            Past Analyses
          </h1>
          <p className="text-subtle text-sm mt-1">
            All previous cost scans for your account.
          </p>
        </div>

        {loading ? (
          <div className="space-y-3">
            {[...Array(4)].map((_, i) => (
              <div
                key={i}
                className="h-20 glass-card animate-pulse"
                style={{ animationDelay: `${i * 0.1}s` }}
              />
            ))}
          </div>
        ) : history.length === 0 ? (
          <div className="glass-card p-14 text-center fade-up-1">
            <div className="text-4xl mb-4 opacity-30">⬡</div>
            <p className="text-subtle text-sm">No analyses yet.</p>
            <button
              onClick={() => navigate("/dashboard")}
              className="mt-4 text-accent text-sm font-mono hover:text-white transition-colors"
            >
              Run your first analysis →
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            {history.map((item, i) => {
              const st = statusConfig[item.status] || statusConfig.failed;
              return (
                <div
                  key={item.id}
                  onClick={() =>
                    item.status === "complete" && navigate(`/report/${item.id}`)
                  }
                  className={`glass-card px-6 py-5 flex items-center gap-6 transition-all duration-200 fade-up ${
                    item.status === "complete"
                      ? "hover:border-accent/25 hover:shadow-glow-sm cursor-pointer"
                      : "opacity-70"
                  }`}
                  style={{ animationDelay: `${i * 0.06}s` }}
                >
                  {/* Status dot */}
                  <div
                    className={`w-2 h-2 rounded-full flex-shrink-0 ${st.dot}`}
                  />

                  {/* Main info */}
                  <div className="flex-1 min-w-0">
                    <div className="font-semibold text-white/90 truncate">
                      {item.resource_group}
                    </div>
                    <div className="text-xs text-subtle font-mono mt-0.5">
                      {new Date(item.created_at).toLocaleString()}
                    </div>
                  </div>

                  {/* Stats */}
                  <div className="flex items-center gap-6 flex-shrink-0">
                    <div className="text-center hidden sm:block">
                      <div className="text-sm font-display font-bold text-accent">
                        {item.resources_scanned}
                      </div>
                      <div className="text-xs text-subtle">resources</div>
                    </div>
                    <div className="text-center hidden sm:block">
                      <div className="text-sm font-display font-bold text-warn">
                        {item.issues_found}
                      </div>
                      <div className="text-xs text-subtle">issues</div>
                    </div>
                    {item.estimated_savings && (
                      <div className="text-center hidden md:block">
                        <div className="text-xs font-mono font-semibold text-success leading-tight">
                          {item.estimated_savings}
                        </div>
                        <div className="text-xs text-subtle">savings</div>
                      </div>
                    )}
                    <span className={`text-xs font-mono ${st.cls}`}>
                      {st.label}
                    </span>
                    {item.status === "complete" && (
                      <span className="text-subtle text-sm">→</span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
