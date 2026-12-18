from fastapi.testclient import TestClient
import numpy as np
import pandas as pd
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db, normalize_database_url
from app.main import app
from app.services import market_data


@pytest.fixture()
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Mock Yahoo Finance network call for deterministic, offline API tests
    def fake_fetch(yahoo_ticker: str, period: str):
        prices = list(np.linspace(2400, 2800, 210))
        dates = pd.date_range("2025-01-01", periods=len(prices), freq="B")
        df = pd.DataFrame(
            {
                "Open": [p * 0.995 for p in prices],
                "High": [p * 1.015 for p in prices],
                "Low": [p * 0.985 for p in prices],
                "Close": prices,
                "Volume": [500_000 for _ in prices],
            },
            index=dates,
        )
        info = {
            "longName": f"{yahoo_ticker} Test Ltd",
            "currency": "INR",
            "trailingPE": 21.4,
            "priceToBook": 3.1,
            "marketCap": 1_500_000_000_000,
            "dividendYield": 0.012,
            "trailingEps": 120.5,
            "sector": "IT",
            "industry": "IT Services",
            "fiftyTwoWeekLow": 2200.0,
            "fiftyTwoWeekHigh": 2950.0,
        }
        return df, info

    monkeypatch.setattr(market_data, "_fetch_from_yfinance", fake_fetch)

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health_and_stock_search(client: TestClient):
    assert (
        normalize_database_url("postgres://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert normalize_database_url("sqlite:///./stocks_api.db") == "sqlite:///./stocks_api.db"

    root_res = client.get("/")
    assert root_res.status_code == 200
    assert "Invest &amp; More" in root_res.text or "Invest & More" in root_res.text

    info_res = client.get("/api/info")
    assert info_res.status_code == 200
    assert "Invest & More" in info_res.json()["name"]

    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert "Invest & More" in res.json()["service"]

    catalog = client.get("/api/v1/stocks/catalog")
    assert catalog.status_code == 200
    cat_body = catalog.json()
    assert cat_body["total"] >= 100
    assert "Defence" in cat_body["sectors"]

    search = client.get("/api/v1/stocks/search?q=TCS")
    assert search.status_code == 200
    data = search.json()
    assert any(item["symbol"] == "TCS" and item["nse_ticker"] == "TCS.NS" for item in data)

    custom = client.get("/api/v1/stocks/search?q=BAJAJ-AUTO")
    assert custom.status_code == 200
    assert any(item["symbol"] == "BAJAJ-AUTO" for item in custom.json())


def test_stock_analysis_and_caching(client: TestClient):
    first = client.get("/api/v1/stocks/TCS/analyze?exchange=NSE&period=1y")
    assert first.status_code == 200
    body1 = first.json()
    assert body1["symbol"] == "TCS"
    assert body1["cached"] is False
    assert body1["price_range"]["low_52w"] == 2200.0
    assert body1["analysis"]["ideal_buy_low"] <= body1["analysis"]["ideal_buy_high"]

    second = client.get("/api/v1/stocks/TCS/analyze?exchange=NSE&period=1y")
    assert second.status_code == 200
    assert second.json()["cached"] is True

    compare = client.get("/api/v1/stocks/compare?symbols=TCS,INFY")
    assert compare.status_code == 200
    assert len(compare.json()["items"]) == 2


def test_auth_portfolio_and_watchlist_flow(client: TestClient):
    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Aarav", "email": "aarav@example.com", "password": "secret123"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Add holding below current price (2800) with brokerage_pct so gross & net P&L are calculated
    add_res = client.post(
        "/api/v1/portfolio/holdings",
        headers=headers,
        json={
            "symbol": "TCS",
            "exchange": "NSE",
            "quantity": 10,
            "avg_buy_price": 2500.0,
            "brokerage_pct": 0.1,
            "buy_date": "2026-01-15",
            "notes": "Core IT holding",
        },
    )
    assert add_res.status_code == 201
    holding = add_res.json()
    assert holding["pnl"] == 3000.0
    assert holding["pnl_pct"] == 12.0
    assert holding["estimated_charges"]["total_charges"] > 0
    assert holding["net_pnl"] < holding["pnl"]

    # Edit holding quantity, price, date, and brokerage
    upd_res = client.put(
        f"/api/v1/portfolio/holdings/{holding['id']}",
        headers=headers,
        json={
            "quantity": 12,
            "avg_buy_price": 2400.0,
            "brokerage_pct": 0.0,
            "buy_date": "2026-02-01",
            "notes": "Averaged down",
        },
    )
    assert upd_res.status_code == 200
    updated = upd_res.json()
    assert updated["quantity"] == 12.0
    assert updated["buy_date"] == "2026-02-01"
    assert updated["estimated_charges"]["brokerage"] == 0.0

    port_res = client.get("/api/v1/portfolio", headers=headers)
    assert port_res.status_code == 200
    port = port_res.json()
    assert port["total_invested"] == 28800.0
    assert port["total_current_value"] == 33600.0
    assert port["total_estimated_charges"] > 0
    assert port["total_net_pnl"] < port["total_pnl"]
    assert port["holdings_count"] == 1

    # Add watchlist item with target above current price -> target_reached should be True
    wl_res = client.post(
        "/api/v1/watchlist",
        headers=headers,
        json={"symbol": "INFY", "exchange": "NSE", "target_buy_price": 2900.0},
    )
    assert wl_res.status_code == 201
    assert wl_res.json()["target_reached"] is True

    # Delete holding & watchlist item
    del_h = client.delete(f"/api/v1/portfolio/holdings/{holding['id']}", headers=headers)
    assert del_h.status_code == 204
    del_w = client.delete(f"/api/v1/watchlist/{wl_res.json()['id']}", headers=headers)
    assert del_w.status_code == 204
