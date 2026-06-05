import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { api, connectProgressWs } from "../api";
import ProgressTracker from "../components/ProgressTracker";

export default function Dashboard() {
  const [resourceGroups, setResourceGroups] = useState<string[]>([]);
  const [selectedRG, setSelectedRG] = useState("");
  const [loading, setLoading] = useState(false);
  const [rgLoading, setRgLoading] = useState(true);
  const [messages, setMessages] = useState<string[]>([]);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    api
      .getResourceGroups()
      .then((res) => {
        setResourceGroups(res.resource_groups);
        if (res.resource_groups.length > 0)
          setSelectedRG(res.resource_groups[0]);
      })
      .catch((err) => setError(err.message))
      .finally(() => setRgLoading(false));
  }, []);

  const runAnalysis = async () => {
    if (!selectedRG) return;
    setLoading(true);
    setMessages([]);
    setDone(false);
    setError("");
    try {
      const res = await api.analyze(selectedRG);
      const analysisId: number = res.analysis_id;
      const ws = connectProgressWs(
        analysisId,
        (msg) => setMessages((prev) => [...prev, msg]),
        () => {
          setDone(true);
          setLoading(false);
          setTimeout(() => navigate(`/report/${analysisId}`), 800);
        },
      );
    } catch (err: any) {
      setError(err.message);
      setLoading(false);
    }
  };

  const features = [
    {
      icon: "◈",
      label: "Over-provisioned",
      desc: "VMs & services sized larger than needed",
      color: "text-accent",
    },
    {
      icon: "⬡",
      label: "Unused Resources",
      desc: "Orphaned disks, idle load balancers, static IPs",
      color: "text-violet",
    },
    {
      icon: "⚙",
      label: "Misconfigurations",
      desc: "Wrong tiers, permissive NSGs, GRS overkill",
      color: "text-warn",
    },
  ];

  return (
    <div className="min-h-screen bg-grid">
      <div className="scan-line" />
      <div className="max-w-3xl mx-auto px-4 py-12 space-y-8">
        {/* Header */}
        <div className="fade-up">
          <p className="text-xs font-mono text-accent/60 uppercase tracking-widest mb-1">
            // analysis console
          </p>
          <h1 className="font-display text-2xl font-bold text-white tracking-wide">
            Run Cost Analysis
          </h1>
          <p className="text-subtle text-sm mt-1">
            Select a resource group and let AI + rule-based detectors find your
            cost issues.
          </p>
        </div>

        {/* Main card */}
        <div className="glass-card p-8 fade-up-1">
          <div className="space-y-6">
            <div className="space-y-2">
              <label className="text-xs font-mono text-subtle uppercase tracking-wider">
                Azure Resource Group
              </label>
              {rgLoading ? (
                <div className="h-12 rounded-lg bg-white/3 animate-pulse" />
              ) : resourceGroups.length === 0 ? (
                <div className="px-4 py-3 rounded-lg bg-danger/8 border border-danger/20 text-danger text-sm font-mono">
                  ✕{" "}
                  {error ||
                    "No resource groups found. Ensure Azure CLI is logged in."}
                </div>
              ) : (
                <div className="relative">
                  <select
                    value={selectedRG}
                    onChange={(e) => setSelectedRG(e.target.value)}
                    className="select-neon"
                  >
                    {resourceGroups.map((rg) => (
                      <option
                        key={rg}
                        value={rg}
                        style={{ background: "#080c14" }}
                      >
                        {rg}
                      </option>
                    ))}
                  </select>
                  <div className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 text-accent text-xs">
                    ▾
                  </div>
                </div>
              )}
            </div>

            {error && resourceGroups.length > 0 && (
              <div className="px-4 py-3 rounded-lg bg-danger/8 border border-danger/20 text-danger text-sm font-mono">
                ✕ {error}
              </div>
            )}

            <button
              onClick={runAnalysis}
              disabled={loading || !selectedRG || rgLoading}
              className="btn-neon w-full py-3.5 flex items-center justify-center gap-3"
            >
              {loading ? (
                <>
                  <div className="spinner-neon" />
                  <span>Analyzing resources...</span>
                </>
              ) : (
                <span>⬡ Run Analysis</span>
              )}
            </button>
          </div>
        </div>

        {/* Progress */}
        {messages.length > 0 && (
          <ProgressTracker messages={messages} done={done} />
        )}

        {/* Feature cards */}
        <div className="grid grid-cols-3 gap-4 fade-up-2">
          {features.map((f) => (
            <div key={f.label} className="stat-card group">
              <div className={`text-2xl mb-3 ${f.color}`}>{f.icon}</div>
              <div className="text-xs font-display font-semibold text-white/80 uppercase tracking-wider mb-1">
                {f.label}
              </div>
              <div className="text-xs text-subtle leading-relaxed">
                {f.desc}
              </div>
            </div>
          ))}
        </div>

        {/* Info strip */}
        <div className="flex items-center gap-4 px-5 py-3 rounded-xl bg-accent/5 border border-accent/10 fade-up-3">
          <span className="text-accent text-lg">◈</span>
          <p className="text-xs text-subtle">
            Analysis runs{" "}
            <span className="text-white/70">rule-based detectors</span> first,
            then enriches with <span className="text-accent">GPT-4o</span> for
            deeper insights and fix commands.
          </p>
        </div>
      </div>
    </div>
  );
}
