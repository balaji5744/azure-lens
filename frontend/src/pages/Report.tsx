import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";

interface Issue {
  resource_name: string;
  resource_type: string;
  issue_type: string;
  severity: "high" | "medium" | "low";
  explanation: string;
  estimated_monthly_savings: string;
  fix_command: string;
}

interface Analysis {
  id: number;
  resource_group: string;
  resources_scanned: number;
  issues_found: number;
  estimated_savings: string;
  status: string;
  created_at: string;
  analysis_result: {
    summary: string;
    issues: Issue[];
    total_estimated_savings: string;
    quick_wins: string[];
    pre_detected_count?: number;
  };
}

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <button
      onClick={() => {
        navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
      }}
      className={`absolute top-3 right-3 text-xs font-mono px-2.5 py-1 rounded-md border transition-all ${
        copied
          ? "border-success/40 text-success bg-success/10"
          : "border-border text-subtle hover:border-accent/40 hover:text-accent"
      }`}
    >
      {copied ? "✓ copied" : "copy"}
    </button>
  );
}

export default function Report() {
  const { id } = useParams<{ id: string }>();
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getAnalysis(Number(id));
        if (data.status === "pending") {
          setTimeout(load, 1500);
          return;
        }
        setAnalysis(data);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  if (loading)
    return (
      <div className="min-h-screen bg-grid flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="w-10 h-10 border-2 border-border border-t-accent rounded-full animate-spin mx-auto" />
          <p className="text-subtle text-sm font-mono">// loading report...</p>
        </div>
      </div>
    );

  if (error)
    return (
      <div className="max-w-2xl mx-auto px-4 py-10">
        <div className="px-4 py-3 rounded-lg bg-danger/8 border border-danger/20 text-danger font-mono text-sm">
          ✕ {error}
        </div>
      </div>
    );

  if (!analysis) return null;

  const result = analysis.analysis_result || {};
  const issues: Issue[] = result.issues || [];
  const highCount = issues.filter((i) => i.severity === "high").length;
  const medCount = issues.filter((i) => i.severity === "medium").length;
  const lowCount = issues.filter((i) => i.severity === "low").length;

  return (
    <div className="min-h-screen bg-grid">
      <div className="scan-line" />
      <div className="max-w-3xl mx-auto px-4 py-10 space-y-8">
        {/* Header */}
        <div className="flex items-start justify-between fade-up">
          <div>
            <p className="text-xs font-mono text-accent/60 uppercase tracking-widest mb-1">
              // cost analysis report
            </p>
            <h1 className="font-display text-2xl font-bold text-white tracking-wide">
              {analysis.resource_group}
            </h1>
            {analysis.created_at && (
              <p className="text-xs text-subtle font-mono mt-1">
                {new Date(analysis.created_at).toLocaleString()}
              </p>
            )}
          </div>
          <button
            onClick={() => navigate("/dashboard")}
            className="text-xs font-mono text-subtle hover:text-accent border border-border hover:border-accent/40 rounded-lg px-3 py-1.5 transition-all flex-shrink-0"
          >
            ← New Analysis
          </button>
        </div>

        {/* Stats row */}
        <div className="grid grid-cols-4 gap-3 fade-up-1">
          {[
            {
              label: "Scanned",
              value: analysis.resources_scanned,
              color: "text-accent",
              glow: "#00d4ff",
            },
            {
              label: "Issues",
              value: analysis.issues_found,
              color: "text-warn",
              glow: "#f59e0b",
            },
            {
              label: "Pre-detected",
              value: result.pre_detected_count ?? "—",
              color: "text-violet",
              glow: "#7c3aed",
            },
            {
              label: "Est. Savings",
              value: analysis.estimated_savings || "—",
              color: "text-success",
              glow: "#10b981",
            },
          ].map((s) => (
            <div
              key={s.label}
              className="stat-card text-center"
              style={{ "--card-color": s.glow } as any}
            >
              <div
                className={`text-xl font-display font-bold ${s.color} mb-1 leading-tight`}
              >
                {s.value}
              </div>
              <div className="text-xs text-subtle uppercase tracking-wider font-mono">
                {s.label}
              </div>
            </div>
          ))}
        </div>

        {/* Severity breakdown */}
        <div className="glass-card p-5 fade-up-2">
          <p className="text-xs font-mono text-subtle uppercase tracking-widest mb-4">
            // severity breakdown
          </p>
          <div className="flex gap-3">
            {[
              {
                label: "High",
                count: highCount,
                cls: "badge-high",
                bar: "bg-danger",
              },
              {
                label: "Medium",
                count: medCount,
                cls: "badge-medium",
                bar: "bg-warn",
              },
              {
                label: "Low",
                count: lowCount,
                cls: "badge-low",
                bar: "bg-success",
              },
            ].map((s) => (
              <div key={s.label} className="flex-1 flex items-center gap-3">
                <span className={s.cls}>{s.label}</span>
                <div className="flex-1 h-1.5 bg-white/5 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${s.bar} rounded-full transition-all duration-700`}
                    style={{
                      width: issues.length
                        ? `${(s.count / issues.length) * 100}%`
                        : "0%",
                    }}
                  />
                </div>
                <span className="text-xs font-mono text-subtle w-4 text-right">
                  {s.count}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Summary */}
        {result.summary && (
          <div className="glass-card p-6 fade-up-2">
            <p className="text-xs font-mono text-subtle uppercase tracking-widest mb-3">
              // summary
            </p>
            <p className="text-white/80 text-sm leading-relaxed">
              {result.summary}
            </p>
          </div>
        )}

        {/* Quick wins */}
        {result.quick_wins && result.quick_wins.length > 0 && (
          <div className="rounded-xl border border-success/15 bg-success/5 p-6 fade-up-2">
            <p className="text-xs font-mono text-success/70 uppercase tracking-widest mb-4">
              ⚡ quick wins
            </p>
            <ul className="space-y-2">
              {result.quick_wins.map((w, i) => (
                <li key={i} className="flex gap-3 text-sm text-white/75">
                  <span className="text-success mt-0.5 flex-shrink-0">›</span>
                  {w}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Issues */}
        <div className="space-y-4 fade-up-3">
          <p className="text-xs font-mono text-subtle uppercase tracking-widest">
            // detected issues
          </p>
          {issues.length === 0 ? (
            <div className="rounded-xl border border-success/15 bg-success/5 p-10 text-center">
              <div className="text-3xl mb-3">✓</div>
              <p className="text-success text-sm">
                No issues found — resources look well-optimized!
              </p>
            </div>
          ) : (
            issues.map((issue, i) => (
              <div
                key={i}
                className="glass-card p-6 space-y-4 fade-up"
                style={{ animationDelay: `${i * 0.05}s` }}
              >
                {/* Issue header */}
                <div className="flex items-start justify-between gap-4">
                  <div className="min-w-0">
                    <div className="font-semibold text-white truncate">
                      {issue.resource_name}
                    </div>
                    <div className="text-xs text-subtle font-mono mt-0.5 truncate">
                      {issue.resource_type}
                    </div>
                  </div>
                  <div className="flex gap-2 flex-shrink-0 flex-wrap justify-end">
                    <span className={`badge-${issue.severity}`}>
                      {issue.severity}
                    </span>
                    <span className="text-xs font-mono px-2.5 py-1 rounded border border-border text-subtle bg-white/3">
                      {issue.issue_type}
                    </span>
                  </div>
                </div>

                {/* Explanation */}
                <p className="text-sm text-white/70 leading-relaxed">
                  {issue.explanation}
                </p>

                {/* Savings */}
                {issue.estimated_monthly_savings && (
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-subtle font-mono">
                      est. savings:
                    </span>
                    <span className="text-success font-mono text-sm font-semibold">
                      {issue.estimated_monthly_savings}/mo
                    </span>
                  </div>
                )}

                {/* Fix command */}
                {issue.fix_command && (
                  <div>
                    <p className="text-xs font-mono text-subtle uppercase tracking-wider mb-2">
                      fix command
                    </p>
                    <div className="code-block">
                      <CopyButton text={issue.fix_command} />
                      <pre className="text-accent/90 pr-20 whitespace-pre-wrap break-all">
                        {issue.fix_command}
                      </pre>
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
