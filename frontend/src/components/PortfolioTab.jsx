import { useEffect, useState } from "react";
import { Pencil, Trash2 } from "lucide-react";
import { api } from "../api";

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

export default function PortfolioTab({ user, onOpenAuth, refreshSignal }) {
  const [portfolio, setPortfolio] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [symbol, setSymbol] = useState("TCS");
  const [exchange, setExchange] = useState("NSE");
  const [quantity, setQuantity] = useState("10");
  const [avgBuyPrice, setAvgBuyPrice] = useState("");
  const [brokeragePct, setBrokeragePct] = useState("0");
  const [buyDate, setBuyDate] = useState(todayIso);
  const [notes, setNotes] = useState("");

  const [editing, setEditing] = useState(null);
  const [savingEdit, setSavingEdit] = useState(false);

  const loadPortfolio = async () => {
    if (!user) return;
    setLoading(true);
    setError("");
    try {
      const res = await api.getPortfolio();
      setPortfolio(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPortfolio();
  }, [user, refreshSignal]);

  const handleAdd = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.addHolding({
        symbol,
        exchange,
        quantity: Number(quantity),
        avg_buy_price: Number(avgBuyPrice),
        brokerage_pct: Number(brokeragePct) || 0,
        buy_date: buyDate || null,
        notes: notes || null,
      });
      setAvgBuyPrice("");
      setNotes("");
      await loadPortfolio();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSaveEdit = async (e) => {
    e.preventDefault();
    if (!editing) return;
    setSavingEdit(true);
    setError("");
    try {
      await api.updateHolding(editing.id, {
        symbol: editing.symbol,
        exchange: editing.exchange,
        quantity: Number(editing.quantity),
        avg_buy_price: Number(editing.avg_buy_price),
        brokerage_pct: Number(editing.brokerage_pct) || 0,
        buy_date: editing.buy_date || null,
        notes: editing.notes || null,
      });
      setEditing(null);
      await loadPortfolio();
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingEdit(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.deleteHolding(id);
      await loadPortfolio();
    } catch (err) {
      setError(err.message);
    }
  };

  if (!user) {
    return (
      <div className="card" style={{ textAlign: "center", padding: 40 }}>
        <h2 style={{ marginTop: 0 }}>Track Your NSE/BSE Portfolio &amp; Net P&amp;L</h2>
        <p className="muted">
          Sign in to add your stock holdings with buy date, price, quantity, and brokerage
          charges, edit positions anytime, and monitor net P&amp;L after taxes &amp; fees.
        </p>
        <button className="btn btn-primary" onClick={onOpenAuth}>
          Sign In / Create Free Account
        </button>
      </div>
    );
  }

  return (
    <div style={{ display: "grid", gap: 16 }}>
      {error ? <div className="error-banner">{error}</div> : null}

      {portfolio ? (
        <div className="grid-4">
          <div className="card">
            <div className="kpi-label">Total Invested</div>
            <div className="kpi-value">
              ₹{portfolio.total_invested.toLocaleString("en-IN")}
            </div>
            <div className="muted" style={{ fontSize: "0.82rem" }}>
              {portfolio.holdings_count} active holdings
            </div>
          </div>

          <div className="card">
            <div className="kpi-label">Current Value</div>
            <div className="kpi-value">
              ₹{portfolio.total_current_value.toLocaleString("en-IN")}
            </div>
            <div
              className={portfolio.day_pnl >= 0 ? "text-green" : "text-red"}
              style={{ fontSize: "0.82rem", fontWeight: 700 }}
            >
              Day P&amp;L: {portfolio.day_pnl >= 0 ? "+" : ""}₹
              {portfolio.day_pnl.toLocaleString("en-IN")}
            </div>
          </div>

          <div className="card">
            <div className="kpi-label">Net P&amp;L (After Charges)</div>
            <div
              className={`kpi-value ${
                portfolio.total_net_pnl >= 0 ? "text-green" : "text-red"
              }`}
            >
              {portfolio.total_net_pnl >= 0 ? "+" : ""}₹
              {portfolio.total_net_pnl.toLocaleString("en-IN")}
            </div>
            <div className="muted" style={{ fontSize: "0.78rem" }}>
              <strong
                className={
                  portfolio.total_net_pnl_pct >= 0 ? "text-green" : "text-red"
                }
              >
                {portfolio.total_net_pnl_pct >= 0 ? "+" : ""}
                {portfolio.total_net_pnl_pct}% net
              </strong>{" "}
              · Gross: ₹{portfolio.total_pnl.toLocaleString("en-IN")} · Charges: ₹
              {portfolio.total_estimated_charges.toLocaleString("en-IN")}
            </div>
          </div>

          <div className="card">
            <div className="kpi-label">Top &amp; Bottom Mover</div>
            <div style={{ fontSize: "0.86rem", display: "grid", gap: 6 }}>
              <div>
                Best:{" "}
                <strong className="text-green">
                  {portfolio.best_performer || "—"}
                </strong>
              </div>
              <div>
                Weakest:{" "}
                <strong className="text-red">
                  {portfolio.worst_performer || "—"}
                </strong>
              </div>
            </div>
          </div>
        </div>
      ) : null}

      {/* Add Holding Form */}
      <div className="card">
        <h3 style={{ marginTop: 0, marginBottom: 12 }}>Add Stock Holding</h3>
        <form onSubmit={handleAdd} className="form-grid">
          <div>
            <label className="field-label">Symbol</label>
            <input
              className="input"
              placeholder="e.g. TCS"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value.toUpperCase())}
              required
            />
          </div>
          <div>
            <label className="field-label">Exchange</label>
            <select
              className="select"
              value={exchange}
              onChange={(e) => setExchange(e.target.value)}
            >
              <option value="NSE">NSE</option>
              <option value="BSE">BSE</option>
            </select>
          </div>
          <div>
            <label className="field-label">Quantity</label>
            <input
              className="input"
              type="number"
              min="0.01"
              step="any"
              placeholder="Qty"
              value={quantity}
              onChange={(e) => setQuantity(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="field-label">Buy Price (₹)</label>
            <input
              className="input"
              type="number"
              min="0.01"
              step="any"
              placeholder="Avg Buy ₹"
              value={avgBuyPrice}
              onChange={(e) => setAvgBuyPrice(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="field-label">Buy Date</label>
            <input
              className="input"
              type="date"
              value={buyDate}
              onChange={(e) => setBuyDate(e.target.value)}
            />
          </div>
          <div>
            <label className="field-label">Brokerage %</label>
            <input
              className="input"
              type="number"
              min="0"
              max="5"
              step="0.01"
              value={brokeragePct}
              onChange={(e) => setBrokeragePct(e.target.value)}
              title="0 for ₹0 delivery brokers, or e.g. 0.1 for 0.1%"
            />
          </div>
          <div>
            <label className="field-label">Notes</label>
            <input
              className="input"
              placeholder="Optional note"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>
          <div style={{ display: "flex", alignItems: "flex-end" }}>
            <button
              className="btn btn-primary"
              type="submit"
              disabled={loading}
              style={{ width: "100%" }}
            >
              + Add Holding
            </button>
          </div>
        </form>
        <p className="muted" style={{ fontSize: "0.75rem", marginBottom: 0, marginTop: 10 }}>
          Charges include your Brokerage % plus estimated NSE/BSE delivery STT (0.1% each side),
          stamp duty (0.015%), exchange/SEBI fees, 18% GST, and ₹15.93 DP sell charge.
        </p>
      </div>

      {/* Holdings Table + Sector Allocation */}
      <div className="grid-2">
        <div className="card table-wrap" style={{ gridColumn: "1 / -1" }}>
          <h3 style={{ marginTop: 0 }}>Your Holdings</h3>
          {portfolio && portfolio.holdings.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>Stock &amp; Date</th>
                  <th>Qty</th>
                  <th>Buy / Current</th>
                  <th>Gross P&amp;L</th>
                  <th>Est. Charges</th>
                  <th>Net P&amp;L</th>
                  <th>Action Insight</th>
                  <th>Manage</th>
                </tr>
              </thead>
              <tbody>
                {portfolio.holdings.map((h) => (
                  <tr key={h.id}>
                    <td>
                      <strong>{h.symbol}</strong>{" "}
                      <span className="muted" style={{ fontSize: "0.75rem" }}>
                        {h.exchange}
                      </span>
                      <div className="muted" style={{ fontSize: "0.75rem" }}>
                        {h.sector}
                        {h.buy_date ? ` · ${h.buy_date}` : ""}
                      </div>
                      {h.notes ? (
                        <div className="muted" style={{ fontSize: "0.73rem" }}>
                          {h.notes}
                        </div>
                      ) : null}
                    </td>
                    <td>{h.quantity}</td>
                    <td>
                      <div>Buy: ₹{h.avg_buy_price.toLocaleString("en-IN")}</div>
                      <div>
                        Now: <strong>₹{h.current_price.toLocaleString("en-IN")}</strong>{" "}
                        <span
                          className={h.day_change_pct >= 0 ? "text-green" : "text-red"}
                          style={{ fontSize: "0.74rem" }}
                        >
                          ({h.day_change_pct >= 0 ? "+" : ""}
                          {h.day_change_pct}%)
                        </span>
                      </div>
                    </td>
                    <td className={h.pnl >= 0 ? "text-green" : "text-red"}>
                      {h.pnl >= 0 ? "+" : ""}₹{h.pnl.toLocaleString("en-IN")}
                      <div style={{ fontSize: "0.75rem" }}>
                        ({h.pnl_pct >= 0 ? "+" : ""}
                        {h.pnl_pct}%)
                      </div>
                    </td>
                    <td>
                      <strong>₹{h.estimated_charges.total_charges.toLocaleString("en-IN")}</strong>
                      <div className="muted" style={{ fontSize: "0.72rem" }}>
                        Brok ₹{h.estimated_charges.brokerage} · STT ₹{h.estimated_charges.stt}
                      </div>
                      <div className="muted" style={{ fontSize: "0.72rem" }}>
                        Tax/DP ₹
                        {(
                          h.estimated_charges.stamp_duty +
                          h.estimated_charges.exchange_sebi_gst +
                          h.estimated_charges.dp_charge
                        ).toFixed(2)}
                      </div>
                    </td>
                    <td className={h.net_pnl >= 0 ? "text-green" : "text-red"}>
                      <strong>
                        {h.net_pnl >= 0 ? "+" : ""}₹{h.net_pnl.toLocaleString("en-IN")}
                      </strong>
                      <div style={{ fontSize: "0.75rem" }}>
                        ({h.net_pnl_pct >= 0 ? "+" : ""}
                        {h.net_pnl_pct}%)
                      </div>
                    </td>
                    <td className="muted" style={{ fontSize: "0.78rem", maxWidth: 210 }}>
                      <span className="badge badge-blue" style={{ marginBottom: 4 }}>
                        {h.verdict}
                      </span>
                      <div>{h.action_hint}</div>
                    </td>
                    <td>
                      <div style={{ display: "flex", gap: 6 }}>
                        <button
                          className="btn btn-sm"
                          onClick={() =>
                            setEditing({
                              id: h.id,
                              symbol: h.symbol,
                              exchange: h.exchange,
                              quantity: String(h.quantity),
                              avg_buy_price: String(h.avg_buy_price),
                              brokerage_pct: String(h.brokerage_pct ?? 0),
                              buy_date: h.buy_date || "",
                              notes: h.notes || "",
                            })
                          }
                          title="Edit holding"
                        >
                          <Pencil size={14} />
                        </button>
                        <button
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDelete(h.id)}
                          title="Delete holding"
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="muted">No holdings yet. Add your first NSE/BSE stock above!</p>
          )}
        </div>

        {portfolio && portfolio.sector_allocation.length > 0 ? (
          <div className="card">
            <h3 style={{ marginTop: 0 }}>Sector Allocation</h3>
            <div style={{ display: "grid", gap: 10 }}>
              {portfolio.sector_allocation.map((sec) => (
                <div key={sec.sector}>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      fontSize: "0.86rem",
                    }}
                  >
                    <strong>{sec.sector}</strong>
                    <span className="muted">
                      ₹{sec.value.toLocaleString("en-IN")} ({sec.percentage}%)
                    </span>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{ width: `${sec.percentage}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </div>

      {/* Edit Holding Modal */}
      {editing ? (
        <div className="modal-backdrop" onClick={() => setEditing(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 14,
              }}
            >
              <h2 style={{ margin: 0, fontSize: "1.12rem" }}>
                Edit Holding ({editing.symbol})
              </h2>
              <button className="btn btn-sm" onClick={() => setEditing(null)}>
                ✕
              </button>
            </div>

            <form onSubmit={handleSaveEdit} style={{ display: "grid", gap: 10 }}>
              <div className="form-grid">
                <div>
                  <label className="field-label">Symbol</label>
                  <input
                    className="input"
                    value={editing.symbol}
                    onChange={(e) =>
                      setEditing({ ...editing, symbol: e.target.value.toUpperCase() })
                    }
                    required
                  />
                </div>
                <div>
                  <label className="field-label">Exchange</label>
                  <select
                    className="select"
                    value={editing.exchange}
                    onChange={(e) =>
                      setEditing({ ...editing, exchange: e.target.value })
                    }
                  >
                    <option value="NSE">NSE</option>
                    <option value="BSE">BSE</option>
                  </select>
                </div>
              </div>

              <div className="form-grid">
                <div>
                  <label className="field-label">Quantity</label>
                  <input
                    className="input"
                    type="number"
                    min="0.01"
                    step="any"
                    value={editing.quantity}
                    onChange={(e) =>
                      setEditing({ ...editing, quantity: e.target.value })
                    }
                    required
                  />
                </div>
                <div>
                  <label className="field-label">Avg Buy Price (₹)</label>
                  <input
                    className="input"
                    type="number"
                    min="0.01"
                    step="any"
                    value={editing.avg_buy_price}
                    onChange={(e) =>
                      setEditing({ ...editing, avg_buy_price: e.target.value })
                    }
                    required
                  />
                </div>
              </div>

              <div className="form-grid">
                <div>
                  <label className="field-label">Buy Date</label>
                  <input
                    className="input"
                    type="date"
                    value={editing.buy_date}
                    onChange={(e) =>
                      setEditing({ ...editing, buy_date: e.target.value })
                    }
                  />
                </div>
                <div>
                  <label className="field-label">Brokerage %</label>
                  <input
                    className="input"
                    type="number"
                    min="0"
                    max="5"
                    step="0.01"
                    value={editing.brokerage_pct}
                    onChange={(e) =>
                      setEditing({ ...editing, brokerage_pct: e.target.value })
                    }
                  />
                </div>
              </div>

              <div>
                <label className="field-label">Notes</label>
                <input
                  className="input"
                  value={editing.notes}
                  onChange={(e) => setEditing({ ...editing, notes: e.target.value })}
                  placeholder="Optional note"
                />
              </div>

              <div style={{ display: "flex", gap: 8, justifyContent: "flex-end", marginTop: 6 }}>
                <button
                  type="button"
                  className="btn"
                  onClick={() => setEditing(null)}
                >
                  Cancel
                </button>
                <button className="btn btn-primary" disabled={savingEdit}>
                  {savingEdit ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        </div>
      ) : null}
    </div>
  );
}
