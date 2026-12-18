import { useEffect, useState } from "react";
import { RefreshCw, Search, ShieldCheck, TrendingDown, TrendingUp } from "lucide-react";
import { api } from "../api";
import PriceChart from "./PriceChart";

const QUICK_PICKS = [
  "RELIANCE",
  "TCS",
  "HDFCBANK",
  "INFY",
  "TATAMOTORS",
  "SBIN",
  "ITC",
  "HAL",
];

const PERIODS = ["1mo", "3mo", "6mo", "1y", "2y"];

function verdictBadgeClass(score) {
  if (score >= 70) return "badge badge-green";
  if (score >= 55) return "badge badge-blue";
  if (score >= 40) return "badge badge-amber";
  return "badge badge-red";
}

export default function AnalyzerTab({ user, onOpenAuth, onPortfolioChanged }) {
  const [query, setQuery] = useState("RELIANCE");
  const [sectorFilter, setSectorFilter] = useState("All");
  const [sectors, setSectors] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);

  const [symbol, setSymbol] = useState("RELIANCE");
  const [exchange, setExchange] = useState("NSE");
  const [period, setPeriod] = useState("1y");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [actionMsg, setActionMsg] = useState("");

  const [quickQty, setQuickQty] = useState("5");
  const [quickBuyPrice, setQuickBuyPrice] = useState("");
  const [quickBuyDate, setQuickBuyDate] = useState(
    new Date().toISOString().slice(0, 10)
  );
  const [quickBrokeragePct, setQuickBrokeragePct] = useState("0");
  const [targetPrice, setTargetPrice] = useState("");

  const loadAnalysis = async (sym, exch, per, force = false) => {
    setLoading(true);
    setError("");
    setActionMsg("");
    try {
      const res = await api.analyzeStock(sym, exch, per, force);
      setData(res);
      setQuickBuyPrice(String(res.current_price));
      setTargetPrice(String(res.analysis.ideal_buy_high));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalysis(symbol, exchange, period);
  }, [symbol, exchange, period]);

  useEffect(() => {
    api
      .getCatalog()
      .then((res) => setSectors(res.sectors || []))
      .catch(() => setSectors([]));
  }, []);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(async () => {
      try {
        const items = await api.searchStocks(query, sectorFilter);
        if (active) setSuggestions(items);
      } catch {
        if (active) setSuggestions([]);
      }
    }, 180);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [query, sectorFilter]);

  const handleSelectSymbol = (sym) => {
    setSymbol(sym);
    setQuery(sym);
    setShowDropdown(false);
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (query.trim()) {
      handleSelectSymbol(query.trim().toUpperCase());
    }
  };

  const handleAddToPortfolio = async (e) => {
    e.preventDefault();
    if (!user) {
      onOpenAuth();
      return;
    }
    try {
      await api.addHolding({
        symbol: data.symbol,
        exchange: data.exchange,
        quantity: Number(quickQty),
        avg_buy_price: Number(quickBuyPrice),
        brokerage_pct: Number(quickBrokeragePct) || 0,
        buy_date: quickBuyDate || null,
      });
      setActionMsg(`Added ${quickQty} ${data.symbol} (${data.exchange}) to your portfolio.`);
      onPortfolioChanged?.();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAddToWatchlist = async (e) => {
    e.preventDefault();
    if (!user) {
      onOpenAuth();
      return;
    }
    try {
      await api.addWatchlist({
        symbol: data.symbol,
        exchange: data.exchange,
        target_buy_price: targetPrice ? Number(targetPrice) : null,
      });
      setActionMsg(`Saved ${data.symbol} to Target Watchlist (₹${targetPrice}).`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      {/* Search & Controls */}
      <div className="card">
        <form
          onSubmit={handleSearchSubmit}
          style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}
        >
          <div className="search-bar-wrap">
            <input
              className="input"
              placeholder="Search NSE/BSE stock (e.g. RELIANCE, TCS, HDFCBANK, HAL)..."
              value={query}
              onFocus={() => setShowDropdown(true)}
              onBlur={() => setTimeout(() => setShowDropdown(false), 180)}
              onChange={(e) => {
                setQuery(e.target.value);
                setShowDropdown(true);
              }}
            />
            {showDropdown && suggestions.length > 0 ? (
              <div className="dropdown">
                {suggestions.map((item) => (
                  <button
                    key={item.symbol}
                    type="button"
                    className="dropdown-item"
                    onMouseDown={() => handleSelectSymbol(item.symbol)}
                  >
                    <div>
                      <strong>{item.symbol}</strong>{" "}
                      <span className="muted" style={{ fontSize: "0.84rem" }}>
                        {item.name}
                      </span>
                    </div>
                    <span className="badge badge-blue">{item.sector}</span>
                  </button>
                ))}
              </div>
            ) : null}
          </div>

          <select
            className="select"
            style={{ width: 145 }}
            value={sectorFilter}
            onChange={(e) => {
              setSectorFilter(e.target.value);
              setQuery("");
              setShowDropdown(true);
            }}
            title="Filter catalog by sector"
          >
            <option value="All">All Sectors</option>
            {sectors.map((sec) => (
              <option key={sec} value={sec}>
                {sec}
              </option>
            ))}
          </select>

          <select
            className="select"
            style={{ width: 105 }}
            value={exchange}
            onChange={(e) => setExchange(e.target.value)}
          >
            <option value="NSE">NSE</option>
            <option value="BSE">BSE</option>
          </select>

          <select
            className="select"
            style={{ width: 105 }}
            value={period}
            onChange={(e) => setPeriod(e.target.value)}
          >
            {PERIODS.map((p) => (
              <option key={p} value={p}>
                {p.toUpperCase()}
              </option>
            ))}
          </select>

          <button className="btn btn-primary" type="submit" disabled={loading}>
            <Search size={16} /> Analyze
          </button>

          <button
            className="btn"
            type="button"
            disabled={loading}
            onClick={() => loadAnalysis(symbol, exchange, period, true)}
            title="Bypass TTL cache and fetch fresh quote"
          >
            <RefreshCw size={15} />
          </button>
        </form>

        <div className="chip-row">
          {QUICK_PICKS.map((sym) => (
            <button
              key={sym}
              type="button"
              className={`chip ${symbol === sym ? "active" : ""}`}
              onClick={() => handleSelectSymbol(sym)}
            >
              {sym}
            </button>
          ))}
        </div>
      </div>

      {error ? <div className="error-banner">{error}</div> : null}
      {actionMsg ? (
        <div
          className="card"
          style={{
            borderColor: "rgba(16, 185, 129, 0.45)",
            background: "rgba(16, 185, 129, 0.08)",
            padding: "11px 16px",
          }}
        >
          {actionMsg}
        </div>
      ) : null}

      {loading && !data ? (
        <div className="card muted" style={{ textAlign: "center", padding: 48 }}>
          Fetching {symbol}.{exchange === "BSE" ? "BO" : "NS"} market data & computing indicators...
        </div>
      ) : null}

      {data ? (
        <>
          {/* Hero Header */}
          <div
            className="card"
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "space-between",
              gap: 16,
              alignItems: "center",
            }}
          >
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                <h2 style={{ margin: 0, fontSize: "1.45rem" }}>{data.company_name}</h2>
                <span className="badge badge-blue">{data.yahoo_ticker}</span>
                <span className="badge badge-green">
                  {data.cached ? "CACHED" : "LIVE FETCH"}
                </span>
              </div>
              <div className="muted" style={{ fontSize: "0.86rem", marginTop: 4 }}>
                {data.fundamentals.sector || "Equity"}
                {data.fundamentals.industry ? ` · ${data.fundamentals.industry}` : ""}
              </div>
            </div>

            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: "2rem", fontWeight: 800 }}>
                ₹{data.current_price.toLocaleString("en-IN")}
              </div>
              <div
                className={data.day_change >= 0 ? "text-green" : "text-red"}
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 4,
                  fontWeight: 700,
                  fontSize: "0.92rem",
                }}
              >
                {data.day_change >= 0 ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
                {data.day_change >= 0 ? "+" : ""}
                {data.day_change} ({data.day_change_pct >= 0 ? "+" : ""}
                {data.day_change_pct}%)
              </div>
            </div>
          </div>

          {/* 4 Core Answer Cards */}
          <div className="grid-4">
            <div className="card">
              <div className="kpi-label">Lowest Price (52W Low)</div>
              <div className="kpi-value">
                ₹{data.price_range.low_52w.toLocaleString("en-IN")}
              </div>
              <div className="muted" style={{ fontSize: "0.82rem" }}>
                Currently <strong>+{data.price_range.pct_above_52w_low}%</strong> above 52W low ·
                52W High: ₹{data.price_range.high_52w.toLocaleString("en-IN")}
              </div>
            </div>

            <div className="card">
              <div className="kpi-label">Best Price / Ideal Buy Zone</div>
              <div className="kpi-value text-green" style={{ fontSize: "1.35rem" }}>
                ₹{data.analysis.ideal_buy_low.toLocaleString("en-IN")} – ₹
                {data.analysis.ideal_buy_high.toLocaleString("en-IN")}
              </div>
              <div className="muted" style={{ fontSize: "0.82rem" }}>
                {data.current_price <= data.analysis.ideal_buy_high
                  ? "Current price is inside/near this value zone."
                  : `Wait for ~${(
                      ((data.current_price - data.analysis.ideal_buy_high) /
                        data.current_price) *
                      100
                    ).toFixed(1)}% dip to reach zone.`}
              </div>
            </div>

            <div className="card">
              <div className="kpi-label">Buy Signal & Value Score</div>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <div className="kpi-value">{data.analysis.score}/100</div>
                <span className={verdictBadgeClass(data.analysis.score)}>
                  {data.analysis.verdict}
                </span>
              </div>
              <div className="progress-track">
                <div
                  className="progress-fill"
                  style={{ width: `${data.analysis.score}%` }}
                />
              </div>
            </div>

            <div className="card">
              <div className="kpi-label">Technical Snapshot</div>
              <div style={{ display: "grid", gap: 4, fontSize: "0.86rem" }}>
                <div>
                  14-Day RSI:{" "}
                  <strong>{data.technicals.rsi_14 ?? "N/A"}</strong>
                </div>
                <div>
                  50-DMA: <strong>₹{data.technicals.sma_50 ?? "N/A"}</strong>
                </div>
                <div>
                  200-DMA: <strong>₹{data.technicals.sma_200 ?? "N/A"}</strong>
                </div>
                <div>
                  Support / Resist:{" "}
                  <strong>
                    ₹{data.technicals.support_level ?? "N/A"} / ₹
                    {data.technicals.resistance_level ?? "N/A"}
                  </strong>
                </div>
              </div>
            </div>
          </div>

          {/* Interactive Chart */}
          <div className="card">
            <h3 style={{ marginTop: 0, marginBottom: 12 }}>
              Price History & Ideal Entry Zone ({data.period.toUpperCase()})
            </h3>
            <PriceChart
              history={data.history}
              idealLow={data.analysis.ideal_buy_low}
              idealHigh={data.analysis.ideal_buy_high}
              low52w={data.price_range.low_52w}
            />
          </div>

          {/* Why This Verdict + Fundamentals + Quick Actions */}
          <div className="grid-2">
            <div className="card">
              <h3 style={{ marginTop: 0, display: "flex", alignItems: "center", gap: 8 }}>
                <ShieldCheck size={18} className="text-green" /> Why This Score?
              </h3>
              <ul style={{ paddingLeft: 18, margin: "10px 0", display: "grid", gap: 8 }}>
                {data.analysis.reasons.map((r, i) => (
                  <li key={i} style={{ fontSize: "0.9rem", lineHeight: 1.45 }}>
                    {r}
                  </li>
                ))}
              </ul>
              <p className="muted" style={{ fontSize: "0.76rem", marginBottom: 0 }}>
                {data.analysis.disclaimer}
              </p>
            </div>

            <div className="card" style={{ display: "grid", gap: 14 }}>
              <div>
                <h3 style={{ marginTop: 0, marginBottom: 10 }}>Fundamentals</h3>
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(2, 1fr)",
                    gap: 10,
                    fontSize: "0.88rem",
                  }}
                >
                  <div>
                    <span className="muted">P/E Ratio:</span>{" "}
                    <strong>{data.fundamentals.pe_ratio ?? "N/A"}</strong>
                  </div>
                  <div>
                    <span className="muted">P/B Ratio:</span>{" "}
                    <strong>{data.fundamentals.pb_ratio ?? "N/A"}</strong>
                  </div>
                  <div>
                    <span className="muted">Market Cap:</span>{" "}
                    <strong>
                      {data.fundamentals.market_cap_cr
                        ? `₹${data.fundamentals.market_cap_cr.toLocaleString("en-IN")} Cr`
                        : "N/A"}
                    </strong>
                  </div>
                  <div>
                    <span className="muted">Div Yield:</span>{" "}
                    <strong>
                      {data.fundamentals.dividend_yield_pct !== null
                        ? `${data.fundamentals.dividend_yield_pct}%`
                        : "N/A"}
                    </strong>
                  </div>
                  <div>
                    <span className="muted">Trailing EPS:</span>{" "}
                    <strong>{data.fundamentals.eps ?? "N/A"}</strong>
                  </div>
                  <div>
                    <span className="muted">Book Value:</span>{" "}
                    <strong>
                      {data.fundamentals.book_value !== null
                        ? `₹${data.fundamentals.book_value}`
                        : "N/A"}
                    </strong>
                  </div>
                  <div>
                    <span className="muted">ROE:</span>{" "}
                    <strong>
                      {data.fundamentals.roe_pct !== null
                        ? `${data.fundamentals.roe_pct}%`
                        : "N/A"}
                    </strong>
                  </div>
                  <div>
                    <span className="muted">Profit Margin:</span>{" "}
                    <strong>
                      {data.fundamentals.profit_margin_pct !== null
                        ? `${data.fundamentals.profit_margin_pct}%`
                        : "N/A"}
                    </strong>
                  </div>
                  <div>
                    <span className="muted">Debt / Equity:</span>{" "}
                    <strong>{data.fundamentals.debt_to_equity ?? "N/A"}</strong>
                  </div>
                  <div>
                    <span className="muted">Volatility (Ann.):</span>{" "}
                    <strong>
                      {data.technicals.volatility_pct !== null
                        ? `${data.technicals.volatility_pct}%`
                        : "N/A"}
                    </strong>
                  </div>
                </div>
              </div>

              <div
                style={{
                  borderTop: "1px solid var(--border)",
                  paddingTop: 12,
                  display: "grid",
                  gap: 10,
                }}
              >
                <strong style={{ fontSize: "0.9rem" }}>
                  Quick Actions ({data.symbol})
                </strong>
                <form
                  onSubmit={handleAddToPortfolio}
                  style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}
                >
                  <input
                    className="input"
                    style={{ width: 82 }}
                    type="number"
                    min="0.01"
                    step="any"
                    value={quickQty}
                    onChange={(e) => setQuickQty(e.target.value)}
                    placeholder="Qty"
                    required
                  />
                  <input
                    className="input"
                    style={{ width: 115 }}
                    type="number"
                    min="0.01"
                    step="any"
                    value={quickBuyPrice}
                    onChange={(e) => setQuickBuyPrice(e.target.value)}
                    placeholder="Buy ₹"
                    required
                  />
                  <input
                    className="input"
                    style={{ width: 145 }}
                    type="date"
                    value={quickBuyDate}
                    onChange={(e) => setQuickBuyDate(e.target.value)}
                  />
                  <input
                    className="input"
                    style={{ width: 95 }}
                    type="number"
                    min="0"
                    max="5"
                    step="0.01"
                    value={quickBrokeragePct}
                    onChange={(e) => setQuickBrokeragePct(e.target.value)}
                    placeholder="Brok %"
                    title="Brokerage % (0 for ₹0 delivery)"
                  />
                  <button className="btn btn-primary btn-sm" type="submit">
                    + Add Holding
                  </button>
                </form>

                <form
                  onSubmit={handleAddToWatchlist}
                  style={{ display: "flex", gap: 8, flexWrap: "wrap" }}
                >
                  <input
                    className="input"
                    style={{ width: 160 }}
                    type="number"
                    min="0.01"
                    step="any"
                    value={targetPrice}
                    onChange={(e) => setTargetPrice(e.target.value)}
                    placeholder="Target Buy ₹"
                  />
                  <button className="btn btn-sm" type="submit">
                    + Watch Target Price
                  </button>
                </form>
              </div>
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
