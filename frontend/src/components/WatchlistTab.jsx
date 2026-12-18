import { useEffect, useState } from "react";
import { BellRing, Trash2 } from "lucide-react";
import { api } from "../api";

export default function WatchlistTab({ user, onOpenAuth }) {
  const [items, setItems] = useState([]);
  const [symbol, setSymbol] = useState("INFY");
  const [exchange, setExchange] = useState("NSE");
  const [targetPrice, setTargetPrice] = useState("");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState("");

  const load = async () => {
    if (!user) return;
    setError("");
    try {
      setItems(await api.getWatchlist());
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    load();
  }, [user]);

  const handleAdd = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.addWatchlist({
        symbol,
        exchange,
        target_buy_price: targetPrice ? Number(targetPrice) : null,
        notes: notes || null,
      });
      setTargetPrice("");
      setNotes("");
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.deleteWatchlist(id);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  if (!user) {
    return (
      <div className="card" style={{ textAlign: "center", padding: 48 }}>
        <h2 style={{ marginTop: 0 }}>Target Buy-Price Watchlist</h2>
        <p className="muted">
          Sign in to track your target "best price" for NSE/BSE stocks and get instant
          TARGET HIT badges when prices dip into your zone.
        </p>
        <button className="btn btn-primary" onClick={onOpenAuth}>
          Sign In / Register Free
        </button>
      </div>
    );
  }

  return (
    <div style={{ display: "grid", gap: 16 }}>
      {error ? <div className="error-banner">{error}</div> : null}

      <div className="card">
        <h3 style={{ marginTop: 0, marginBottom: 12 }}>Add Target Price Alert</h3>
        <form
          onSubmit={handleAdd}
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
            gap: 10,
          }}
        >
          <input
            className="input"
            placeholder="Symbol (e.g. HDFCBANK)"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            required
          />
          <select
            className="select"
            value={exchange}
            onChange={(e) => setExchange(e.target.value)}
          >
            <option value="NSE">NSE</option>
            <option value="BSE">BSE</option>
          </select>
          <input
            className="input"
            type="number"
            min="0.01"
            step="any"
            placeholder="Target Buy Price (₹)"
            value={targetPrice}
            onChange={(e) => setTargetPrice(e.target.value)}
          />
          <input
            className="input"
            placeholder="Notes (optional)"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
          <button className="btn btn-primary" type="submit">
            + Save Alert
          </button>
        </form>
      </div>

      <div className="card table-wrap">
        <h3 style={{ marginTop: 0 }}>Watched Stocks</h3>
        {items.length > 0 ? (
          <table>
            <thead>
              <tr>
                <th>Stock</th>
                <th>Current Price</th>
                <th>52W Low</th>
                <th>Ideal Buy Zone</th>
                <th>Your Target</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>
                    <strong>{item.symbol}</strong>{" "}
                    <span className="muted" style={{ fontSize: "0.75rem" }}>
                      {item.exchange}
                    </span>
                    <div className="muted" style={{ fontSize: "0.76rem" }}>
                      {item.company_name}
                    </div>
                  </td>
                  <td>₹{item.current_price.toLocaleString("en-IN")}</td>
                  <td>₹{item.low_52w.toLocaleString("en-IN")}</td>
                  <td>
                    ₹{item.ideal_buy_low} – ₹{item.ideal_buy_high}
                  </td>
                  <td>
                    {item.target_buy_price
                      ? `₹${item.target_buy_price.toLocaleString("en-IN")}`
                      : "—"}
                  </td>
                  <td>
                    {item.target_reached ? (
                      <span className="badge badge-green">
                        <BellRing size={13} /> TARGET HIT
                      </span>
                    ) : item.distance_to_target_pct !== null ? (
                      <span className="badge badge-amber">
                        +{item.distance_to_target_pct}% above target
                      </span>
                    ) : (
                      <span className="badge badge-blue">{item.verdict}</span>
                    )}
                  </td>
                  <td>
                    <button
                      className="btn btn-danger btn-sm"
                      onClick={() => handleDelete(item.id)}
                    >
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="muted">No stocks in your watchlist yet.</p>
        )}
      </div>
    </div>
  );
}
