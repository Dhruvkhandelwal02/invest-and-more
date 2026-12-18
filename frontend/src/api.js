const API_BASE = "/api/v1";

export function getStoredToken() {
  return localStorage.getItem("investmore_token") || "";
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem("investmore_token", token);
  } else {
    localStorage.removeItem("investmore_token");
  }
}

async function request(path, options = {}) {
  const token = getStoredToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 204) {
    return null;
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  health: () => request("/health"),
  getCatalog: (sector = "") =>
    request(`/stocks/catalog${sector && sector !== "All" ? `?sector=${encodeURIComponent(sector)}` : ""}`),
  searchStocks: (q, sector = "") =>
    request(
      `/stocks/search?q=${encodeURIComponent(q)}&limit=25${
        sector && sector !== "All" ? `&sector=${encodeURIComponent(sector)}` : ""
      }`
    ),
  analyzeStock: (symbol, exchange = "NSE", period = "1y", refresh = false) =>
    request(
      `/stocks/${encodeURIComponent(symbol)}/analyze?exchange=${exchange}&period=${period}&refresh=${refresh}`
    ),
  compareStocks: (symbols, exchange = "NSE") =>
    request(
      `/stocks/compare?symbols=${encodeURIComponent(symbols)}&exchange=${exchange}`
    ),
  register: (payload) =>
    request("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me"),
  getPortfolio: () => request("/portfolio"),
  addHolding: (payload) =>
    request("/portfolio/holdings", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateHolding: (id, payload) =>
    request(`/portfolio/holdings/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  deleteHolding: (id) =>
    request(`/portfolio/holdings/${id}`, { method: "DELETE" }),
  getWatchlist: () => request("/watchlist"),
  addWatchlist: (payload) =>
    request("/watchlist", { method: "POST", body: JSON.stringify(payload) }),
  deleteWatchlist: (id) =>
    request(`/watchlist/${id}`, { method: "DELETE" }),
};
