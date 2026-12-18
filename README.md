# Invest & More — NSE & BSE Stock Tracker & Portfolio API

A completely free, full-stack **NSE/BSE Stock Analysis REST API & React Dashboard** built with **FastAPI**, **SQLAlchemy (SQLite)**, **Pandas/NumPy**, and **React (Vite)**.

## Key Features
- **Curated 120+ Stock NSE/BSE Catalog (`GET /api/v1/stocks/catalog`)**
  - Browse Nifty 50, PSU, Defence, Railways, Banking, IT, Pharma, Auto, and New-Age Tech stocks by sector or query any custom NSE/BSE ticker.
- **NSE/BSE Stock Analyzer (`GET /api/v1/stocks/{symbol}/analyze`)**
  - Supports both **NSE (`.NS`)** and **BSE (`.BO`)** tickers via Yahoo Finance (`yfinance`) with zero paid API keys.
  - Reports **Lowest Price (52-Week Low)**, **52-Week High**, and percentage distance from lows/highs.
  - Computes **20-DMA, 50-DMA, 200-DMA, 14-Day Wilder RSI, Support/Resistance levels, and Annualized Volatility**.
  - Generates an **Ideal Buy Zone (`₹low – ₹high`)** and an explainable **0–100 Value & Technical Score** with clear bullet-point reasons.
- **Persistent SQLite TTL Cache**
  - Caches market responses for 5 minutes (configurable) to prevent upstream rate-limiting and speed up repeat queries (`cached: true/false`).
- **Side-by-Side Comparison (`GET /api/v1/stocks/compare`)**
  - Compare up to 5 Indian equities simultaneously on price, 52W low, ideal buy zone, RSI, P/E, and score.
- **JWT-Authenticated Portfolio & Holdings (`/api/v1/portfolio`)**
  - Add, update, and delete holdings (`symbol`, `exchange`, `quantity`, `avg_buy_price`, `buy_date`).
  - Computes live **Invested Value, Current Value, Overall P&L, Day P&L, Sector Allocation**, and automated **Action Hints**.
- **Target Buy-Price Watchlist (`/api/v1/watchlist`)**
  - Set your desired "best price" target for any stock and see automatic **`TARGET HIT`** flags when price dips to or below target.
- **Interactive OpenAPI / Swagger Docs**
  - Available out of the box at `/docs` and `/redoc`.

---

## Project Structure

```text
StocksApi/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API endpoints (health, auth, stocks, portfolio, watchlist)
│   │   ├── core/            # Config, SQLAlchemy DB setup, PBKDF2 + JWT security
│   │   ├── models/          # SQLAlchemy ORM models (User, Holding, WatchlistItem, StockCache)
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # NSE/BSE catalog, TTL cache, quantitative analyzer, portfolio engine
│   │   └── main.py          # FastAPI entrypoint
│   ├── tests/               # Unit & integration tests (pytest)
│   └── requirements.txt
└── frontend/
    ├── src/components/      # AnalyzerTab, CompareTab, PortfolioTab, WatchlistTab, PriceChart, AuthModal
    ├── src/api.js           # REST API client
    └── package.json
```

---

## Quick Start (Local Development)

- **Brokerage & Statutory Charges Engine**
  - Estimates NSE/BSE equity delivery charges (customizable brokerage %, STT, stamp duty, exchange/SEBI fees + GST, and DP charge) and shows both **Gross P&L** and **Net P&L after charges**.
- **Phone-Ready Responsive UI & LAN API Access**
  - Built mobile-first with Light/Dark mode toggle and LAN-friendly CORS + Vite `host: true`.

### Start Backend (Phone / Wi-Fi Ready)

```powershell
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

* API Base URL: `http://127.0.0.1:8000/api/v1`
* Interactive Swagger UI: `http://127.0.0.1:8000/docs`
* Single-Port App (serves built `frontend/dist` + API together): `http://127.0.0.1:8000/`

### Share Publicly on Any Network (Different Wi-Fi / Mobile Data)

* **Instant link from VS Code:** Run the backend above (port `8000`), open the **Ports** tab in VS Code, forward port `8000`, right-click its **Visibility** → **Public**, and share the generated `https://...devtunnels.ms` URL.
* **Permanent 24/7 free hosting:** Push this repo to GitHub and deploy via the included [render.yaml](render.yaml) blueprint on Render.com (automatically provisions a PostgreSQL database and injects `DATABASE_URL`).

### 2. Start the React Frontend
In a second terminal:

```powershell
npm.cmd --prefix frontend run dev
```

* Dashboard URL: `http://localhost:5173`

### 3. Run Backend Tests

```powershell
backend\.venv\Scripts\pytest.exe backend\tests -v
```

---

## Sample API Usage (curl / PowerShell)

```bash
# Search NSE/BSE stocks
curl "http://127.0.0.1:8000/api/v1/stocks/search?q=RELIANCE"

# Analyze Reliance Industries (NSE)
curl "http://127.0.0.1:8000/api/v1/stocks/RELIANCE/analyze?exchange=NSE&period=1y"

# Compare IT stocks
curl "http://127.0.0.1:8000/api/v1/stocks/compare?symbols=TCS,INFY,WIPRO&exchange=NSE"
```

---

> **Disclaimer:** This project is built for educational and portfolio-tracking purposes only and does not constitute SEBI-registered investment advice.
