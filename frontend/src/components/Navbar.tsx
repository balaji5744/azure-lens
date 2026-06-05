import { useNavigate, useLocation, Link } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const email = localStorage.getItem("email");

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("email");
    navigate("/login");
  };

  const isActive = (path: string) => location.pathname === path;

  return (
    <nav className="sticky top-0 z-50 border-b border-border/60 bg-panel/80 backdrop-blur-xl">
      <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
        {/* Logo */}
        <Link to="/dashboard" className="flex items-center gap-3 group">
          <div className="relative w-8 h-8 flex items-center justify-center">
            <div className="absolute inset-0 rounded-lg bg-accent/10 border border-accent/20 group-hover:border-accent/40 transition-colors" />
            <span className="relative text-accent font-display text-xs font-bold">
              AI
            </span>
          </div>
          <span className="font-display text-sm font-semibold tracking-widest text-white/90">
            COST<span className="text-accent">DETECTIVE</span>
          </span>
        </Link>

        {/* Nav links */}
        <div className="flex items-center gap-1">
          {[
            { path: "/dashboard", label: "Dashboard" },
            { path: "/history", label: "History" },
          ].map(({ path, label }) => (
            <Link
              key={path}
              to={path}
              className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
                isActive(path)
                  ? "bg-accent/10 text-accent border border-accent/20"
                  : "text-subtle hover:text-white hover:bg-white/5"
              }`}
            >
              {label}
            </Link>
          ))}
        </div>

        {/* User */}
        <div className="flex items-center gap-3">
          {email && (
            <span className="text-xs font-mono text-muted hidden sm:block">
              {email}
            </span>
          )}
          <button
            onClick={logout}
            className="text-xs font-mono text-subtle hover:text-danger border border-border hover:border-danger/40 px-3 py-1.5 rounded-lg transition-all"
          >
            logout
          </button>
        </div>
      </div>
    </nav>
  );
}
