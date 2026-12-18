import { useEffect, useState } from "react";
import { api } from "../api";

export default function CompareTab() {
  const [symbolsInput, setSymbolsInput] = useState("TCS, INFY, WIPRO, HCLTECH");
  const [exchange, setExchange] = useState("NSE");
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runCompare = async (e) => {
    if (e) e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await api.compareStocks(symbolsInput, exchange);
      setItems(res.items);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runCompare();
  }, []);

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="card">
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>
          Compare Up to 5 NSE/BSE Stocks Side-by-Side
        </h2>
        <form
          onSubmit={runCompare}
          style={{ display: "flex", flexWrap: "wrap", gap: 10 }}
        >
          <input
            className="input"
            style={{ flex: 1, minWidth: 260 }}
            value={symbolsInput}
            onChange={(e) => setSymbolsInput(e.target.value)}
            placeholder="Comma-separated symbols, e.g. TCS, INFY, RELIANCE"
          />
          <select
            className="select"
            style={{ width: 110 }}
            value={exchange}
            onChange={(e) => setExchange(e.target.value)}
          >
            <option value="NSE">NSE</option>
            <option value="BSE">BSE</option>
          </select>
          <button className="btn btn-primary" disabled={loading}>
            {loading ? "Comparing..." : "Compare"}
          </button>
        </form>
      </div>

      {error ? <div className="error-banner">{error}</div> : null}

      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Stock</th>
              <th>Price</th>
              <th>Day %</th>
              <th>52W Low</th>
              <th>52W High</th>
              <th>Ideal Buy Zone</th>
              <th>RSI (14)</th>
              <th>P/E</th>
              <th>Score & Verdict</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.symbol}>
                <td>
                  <strong>{item.symbol}</strong>
                  <div className="muted" style={{ fontSize: "0.76rem" }}>
                    {item.company_name}
                  </div>
                </td>
                <td>₹{item.current_price.toLocaleString("en-IN")}</td>
                <td className={item.day_change_pct >= 0 ? "text-green" : "text-red"}>
                  {item.day_change_pct >= 0 ? "+" : ""}
                  {item.day_change_pct}%
                </td>
                <td>₹{item.low_52w.toLocaleString("en-IN")}</td>
                <td>₹{item.high_52w.toLocaleString("en-IN")}</td>
                <td className="text-green">
                  ₹{item.ideal_buy_low} – ₹{item.ideal_buy_high}
                </td>
                <td>{item.rsi_14 ?? "N/A"}</td>
                <td>{item.pe_ratio ?? "N/A"}</td>
                <td>
                  <strong>{item.score}/100</strong>{" "}
                  <span className="badge badge-blue">{item.verdict}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
