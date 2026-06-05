/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        mono: ['"Fira Code"', '"JetBrains Mono"', "monospace"],
        sans: ['"Syne"', "sans-serif"],
        display: ['"Orbitron"', "sans-serif"],
      },
      colors: {
        surface: "#03050a",
        panel: "#080c14",
        glass: "rgba(8,12,20,0.7)",
        border: "#0f1928",
        "border-glow": "#00d4ff33",
        accent: "#00d4ff",
        "accent-dim": "#0088aa",
        "accent-glow": "#00d4ff22",
        violet: "#7c3aed",
        "violet-glow": "#7c3aed22",
        warn: "#f59e0b",
        danger: "#ef4444",
        "danger-glow": "#ef444422",
        success: "#10b981",
        "success-glow": "#10b98122",
        muted: "#334155",
        subtle: "#64748b",
      },
      boxShadow: {
        "glow-accent": "0 0 20px #00d4ff33, 0 0 60px #00d4ff11",
        "glow-sm": "0 0 10px #00d4ff22",
        "glow-danger": "0 0 20px #ef444433",
        "glow-success": "0 0 20px #10b98133",
        "glow-violet": "0 0 20px #7c3aed33",
        card: "0 4px 32px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.03)",
      },
      backgroundImage: {
        grid: "linear-gradient(rgba(0,212,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,212,255,0.03) 1px, transparent 1px)",
        "gradient-radial": "radial-gradient(var(--tw-gradient-stops))",
      },
      backgroundSize: {
        grid: "40px 40px",
      },
      animation: {
        "glow-pulse": "glow-pulse 2s ease-in-out infinite",
        scan: "scan 3s linear infinite",
        float: "float 6s ease-in-out infinite",
        shimmer: "shimmer 2s linear infinite",
        "border-spin": "border-spin 4s linear infinite",
        "fade-up": "fade-up 0.5s ease forwards",
      },
      keyframes: {
        "glow-pulse": {
          "0%, 100%": { boxShadow: "0 0 20px #00d4ff33" },
          "50%": { boxShadow: "0 0 40px #00d4ff66, 0 0 80px #00d4ff22" },
        },
        scan: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100vh)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-8px)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        "border-spin": {
          "0%": { "--angle": "0deg" },
          "100%": { "--angle": "360deg" },
        },
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};
