import numpy as np
import pandas as pd

from app.schemas.stock import FundamentalMetrics
from app.services.analyzer import (
    build_price_range,
    compute_buy_zone_and_verdict,
    compute_rsi,
    compute_technicals,
)


def _make_sample_df(prices: list[float]) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", periods=len(prices), freq="B")
    return pd.DataFrame(
        {
            "Open": [p * 0.99 for p in prices],
            "High": [p * 1.02 for p in prices],
            "Low": [p * 0.98 for p in prices],
            "Close": prices,
            "Volume": [100_000 for _ in prices],
        },
        index=dates,
    )


def test_compute_rsi_oversold_and_overbought():
    falling = pd.Series(np.linspace(200, 100, 40))
    rising = pd.Series(np.linspace(100, 200, 40))

    rsi_low = compute_rsi(falling)
    rsi_high = compute_rsi(rising)

    assert rsi_low is not None and rsi_low < 25
    assert rsi_high is not None and rsi_high > 75


def test_technicals_and_buy_zone_scoring():
    # Uptrend followed by healthy pullback -> should compute SMAs, RSI, and valid buy zone
    up = np.linspace(1000, 1400, 180)
    pullback = np.linspace(1395, 1240, 40)
    df = _make_sample_df(list(up) + list(pullback))
    current_price = float(df["Close"].iloc[-1])

    technicals = compute_technicals(df)
    assert technicals.sma_20 is not None
    assert technicals.sma_50 is not None
    assert technicals.sma_200 is not None
    assert technicals.rsi_14 is not None
    assert technicals.support_level is not None
    assert technicals.resistance_level is not None

    price_range = build_price_range(current_price, df, {})
    assert price_range.low_52w <= current_price <= price_range.high_52w

    fundamentals = FundamentalMetrics(pe_ratio=18.5, sector="IT")
    verdict = compute_buy_zone_and_verdict(
        current_price, price_range, technicals, fundamentals
    )

    assert 0 <= verdict.score <= 100
    assert verdict.ideal_buy_low <= verdict.ideal_buy_high
    assert len(verdict.reasons) >= 2
