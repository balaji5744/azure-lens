interface Props {
  messages: string[];
  done: boolean;
}

const steps = [
  { key: "Fetching", label: "Fetching resource groups", icon: "☁" },
  { key: "Scanning", label: "Scanning resources", icon: "⬡" },
  { key: "Analyzing", label: "AI cost analysis", icon: "◈" },
  { key: "Storing", label: "Storing results", icon: "⬡" },
  { key: "Analysis complete", label: "Complete", icon: "✓" },
];

function matchStep(msg: string) {
  if (msg.startsWith("Fetching")) return 0;
  if (msg.startsWith("Scanning")) return 1;
  if (msg.startsWith("Analyzing")) return 2;
  if (msg.startsWith("Storing")) return 3;
  if (msg === "Analysis complete") return 4;
  return -1;
}

export default function ProgressTracker({ messages, done }: Props) {
  if (messages.length === 0) return null;

  const latestMsg = messages[messages.length - 1];
  const currentStep = matchStep(latestMsg);
  const isError = latestMsg.startsWith("Error:");

  return (
    <div className="glass-card p-6 fade-up">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <span className="text-xs font-mono text-subtle uppercase tracking-widest">
          {done
            ? "// analysis complete"
            : isError
              ? "// error occurred"
              : "// running analysis"}
        </span>
        {!done && !isError && (
          <div className="flex gap-1">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className="w-1.5 h-1.5 rounded-full bg-accent pulse-dot"
                style={{ animationDelay: `${i * 0.2}s` }}
              />
            ))}
          </div>
        )}
      </div>

      {/* Step track */}
      <div className="space-y-3">
        {steps.map((step, i) => {
          const isCompleted = done ? i <= 4 : i < currentStep;
          const isActive = !done && i === currentStep;
          const isPending = !done && i > currentStep;

          return (
            <div
              key={i}
              className={`flex items-center gap-4 transition-all duration-500 ${
                isPending ? "opacity-25" : "opacity-100"
              }`}
            >
              {/* Icon */}
              <div
                className={`w-8 h-8 flex items-center justify-center rounded-lg border text-sm transition-all duration-500 ${
                  isCompleted
                    ? "bg-success/10 border-success/30 text-success"
                    : isActive
                      ? "bg-accent/10 border-accent/40 text-accent animate-pulse"
                      : isError && i === currentStep
                        ? "bg-danger/10 border-danger/30 text-danger"
                        : "bg-white/3 border-white/8 text-subtle"
                }`}
              >
                {isCompleted
                  ? "✓"
                  : isError && i === currentStep
                    ? "✕"
                    : step.icon}
              </div>

              {/* Label */}
              <div className="flex-1">
                <span
                  className={`text-sm font-medium ${
                    isCompleted
                      ? "text-white/70"
                      : isActive
                        ? "text-accent"
                        : isError && i === currentStep
                          ? "text-danger"
                          : "text-muted"
                  }`}
                >
                  {step.label}
                </span>
                {isActive &&
                  messages.filter((_, mi) => matchStep(messages[mi]) === i)
                    .length > 0 && (
                    <p className="text-xs text-subtle font-mono mt-0.5 truncate">
                      {latestMsg}
                    </p>
                  )}
              </div>

              {/* Progress line */}
              {isCompleted && (
                <div className="w-2 h-2 rounded-full bg-success/60" />
              )}
              {isActive && (
                <div className="w-2 h-2 rounded-full bg-accent animate-pulse" />
              )}
            </div>
          );
        })}
      </div>

      {isError && (
        <div className="mt-4 px-4 py-3 rounded-lg bg-danger/8 border border-danger/20 text-danger text-sm font-mono">
          {latestMsg}
        </div>
      )}
    </div>
  );
}
