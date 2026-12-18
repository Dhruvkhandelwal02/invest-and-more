import { useEffect, useState } from "react";
import {
  Activity,
  BarChart3,
  BookmarkCheck,
  Briefcase,
  Code2,
  LogOut,
  Moon,
  Sun,
  UserCheck,
} from "lucide-react";
import { api, getStoredToken, setStoredToken } from "./api";
import AnalyzerTab from "./components/AnalyzerTab";
import AuthModal from "./components/AuthModal";
import CompareTab from "./components/CompareTab";
import PortfolioTab from "./components/PortfolioTab";
import WatchlistTab from "./components/WatchlistTab";

function getInitialTheme() {
  return localStorage.getItem("investmore_theme") || "light";
}

export default function App() {
  const [tab, setTab] = useState("analyze");
  const [user, setUser] = useState(null);
  const [showAuth, setShowAuth] = useState(false);
  const [portfolioSignal, setPortfolioSignal] = useState(0);
  const [theme, setTheme] = useState(getInitialTheme);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("investmore_theme", theme);
  }, [theme]);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) return;
    api
      .me()
      .then(setUser)
      .catch(() => setStoredToken(""));
  }, []);

  const logout = () => {
    setStoredToken("");
    setUser(null);
  };

  const toggleTheme = () => {
    setTheme((prev) => (prev === "light" ? "dark" : "light"));
  };

  const docsUrl =
    window.location.port === "5173"
      ? `${window.location.protocol}//${window.location.hostname}:8000/docs`
      : "/docs";

  return (
    <div className="app-shell">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">₹</div>
          <div>
            <h1>Invest &amp; More</h1>
            <p>NSE &amp; BSE Stock Tracker</p>
          </div>
        </div>

        <nav className="nav-tabs">
          <button
            className={`tab-btn ${tab === "analyze" ? "active" : ""}`}
            onClick={() => setTab("analyze")}
          >
            <Activity size={16} /> Analyzer
          </button>
          <button
            className={`tab-btn ${tab === "compare" ? "active" : ""}`}
            onClick={() => setTab("compare")}
          >
            <BarChart3 size={16} /> Compare
          </button>
          <button
            className={`tab-btn ${tab === "portfolio" ? "active" : ""}`}
            onClick={() => setTab("portfolio")}
          >
            <Briefcase size={16} /> Portfolio
          </button>
          <button
            className={`tab-btn ${tab === "watchlist" ? "active" : ""}`}
            onClick={() => setTab("watchlist")}
          >
            <BookmarkCheck size={16} /> Watchlist
          </button>
          <a
            className="tab-btn"
            href={docsUrl}
            target="_blank"
            rel="noreferrer"
          >
            <Code2 size={16} /> API Docs
          </a>
        </nav>

        <div className="nav-actions">
          <button
            className="btn btn-sm"
            onClick={toggleTheme}
            title={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}
            aria-label="Toggle light or dark mode"
          >
            {theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
          </button>

          {user ? (
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span className="badge badge-green">
                <UserCheck size={13} /> {user.name}
              </span>
              <button className="btn btn-sm" onClick={logout} title="Sign Out">
                <LogOut size={14} />
              </button>
            </div>
          ) : (
            <button className="btn btn-primary btn-sm" onClick={() => setShowAuth(true)}>
              Sign In
            </button>
          )}
        </div>
      </header>

      <main>
        {tab === "analyze" ? (
          <AnalyzerTab
            user={user}
            onOpenAuth={() => setShowAuth(true)}
            onPortfolioChanged={() => setPortfolioSignal((n) => n + 1)}
          />
        ) : null}
        {tab === "compare" ? <CompareTab /> : null}
        {tab === "portfolio" ? (
          <PortfolioTab
            user={user}
            onOpenAuth={() => setShowAuth(true)}
            refreshSignal={portfolioSignal}
          />
        ) : null}
        {tab === "watchlist" ? (
          <WatchlistTab user={user} onOpenAuth={() => setShowAuth(true)} />
        ) : null}
      </main>

      {showAuth ? (
        <AuthModal onClose={() => setShowAuth(false)} onAuthSuccess={setUser} />
      ) : null}
    </div>
  );
}
