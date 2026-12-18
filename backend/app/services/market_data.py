from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, status
import pandas as pd
from sqlalchemy.orm import Session
import yfinance as yf

from app.schemas.stock import StockAnalysisResponse
from app.services.analyzer import (
    build_fundamentals,
    build_price_range,
    compute_buy_zone_and_verdict,
    compute_technicals,
    serialize_history,
)
from app.services.cache_service import get_cached, set_cached
from app.services.nse_catalog import POPULAR_STOCKS, normalize_symbol, to_yahoo_ticker

VALID_PERIODS = {"1mo", "3mo", "6mo", "1y", "2y", "5y"}


def _catalog_lookup(symbol: str) -> dict[str, str] | None:
    base = normalize_symbol(symbol)
    for item in POPULAR_STOCKS:
        if item["symbol"] == base:
            return item
    return None


def _fetch_from_yfinance(yahoo_ticker: str, period: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fetch historical OHLCV data and ticker metadata from Yahoo Finance."""
    try:
        ticker = yf.Ticker(yahoo_ticker)
        # Fetch at least 1y when calculating 52W & 200-DMA indicators, then slice for chart if shorter
        fetch_period = "1y" if period in {"1mo", "3mo", "6mo"} else period
        df = ticker.history(period=fetch_period, interval="1d", auto_adjust=True)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Upstream market data provider error for '{yahoo_ticker}': {exc}",
        ) from exc

    if df is None or df.empty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No market data found for ticker '{yahoo_ticker}'. Verify the NSE/BSE symbol.",
        )

    try:
        info = ticker.info or {}
    except Exception:
        info = {}

    return df, info


def _slice_df_for_period(df: pd.DataFrame, period: str) -> pd.DataFrame:
    days_map = {"1mo": 22, "3mo": 66, "6mo": 132}
    if period in days_map and len(df) > days_map[period]:
        return df.tail(days_map[period])
    return df


def analyze_stock(
    db: Session,
    symbol: str,
    exchange: str = "NSE",
    period: str = "1y",
    force_refresh: bool = False,
) -> StockAnalysisResponse:
    """
    Fetch (or return cached) stock OHLCV + technical/fundamental analysis for an NSE/BSE symbol.
    """
    exch = exchange.upper()
    if exch not in {"NSE", "BSE"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Exchange must be 'NSE' or 'BSE'.",
        )
    if period not in VALID_PERIODS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid period '{period}'. Choose from: {', '.join(sorted(VALID_PERIODS))}.",
        )

    base_symbol = normalize_symbol(symbol)
    yahoo_ticker = to_yahoo_ticker(base_symbol, exch)
    cache_key = f"analysis:{yahoo_ticker}:{period}"

    if not force_refresh:
        cached_payload = get_cached(db, cache_key)
        if cached_payload is not None:
            cached_payload["cached"] = True
            return StockAnalysisResponse(**cached_payload)

    df_full, info = _fetch_from_yfinance(yahoo_ticker, period)
    df_full = df_full.dropna(subset=["Close"])
    if df_full.empty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Price history unavailable for '{yahoo_ticker}'.",
        )

    current_price = round(float(df_full["Close"].iloc[-1]), 2)
    previous_close = (
        round(float(df_full["Close"].iloc[-2]), 2)
        if len(df_full) >= 2
        else round(float(info.get("previousClose") or current_price), 2)
    )
    day_change = round(current_price - previous_close, 2)
    day_change_pct = round((day_change / previous_close * 100.0) if previous_close > 0 else 0.0, 2)

    catalog_entry = _catalog_lookup(base_symbol)
    company_name = (
        info.get("longName")
        or info.get("shortName")
        or (catalog_entry["name"] if catalog_entry else base_symbol)
    )
    fallback_sector = catalog_entry["sector"] if catalog_entry else None

    price_range = build_price_range(current_price, df_full, info)
    technicals = compute_technicals(df_full)
    fundamentals = build_fundamentals(info, fallback_sector=fallback_sector)
    buy_zone = compute_buy_zone_and_verdict(
        current_price, price_range, technicals, fundamentals
    )

    chart_df = _slice_df_for_period(df_full, period)
    history = serialize_history(chart_df)

    response = StockAnalysisResponse(
        symbol=base_symbol,
        exchange=exch,
        yahoo_ticker=yahoo_ticker,
        company_name=company_name,
        currency=info.get("currency", "INR"),
        current_price=current_price,
        previous_close=previous_close,
        day_change=day_change,
        day_change_pct=day_change_pct,
        period=period,
        price_range=price_range,
        technicals=technicals,
        fundamentals=fundamentals,
        analysis=buy_zone,
        history=history,
        cached=False,
        fetched_at=datetime.now(timezone.utc).isoformat(),
    )

    set_cached(db, cache_key, response.model_dump())
    return response
