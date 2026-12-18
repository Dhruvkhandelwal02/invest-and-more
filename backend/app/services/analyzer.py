import math
from typing import Any
import numpy as np
import pandas as pd

from app.schemas.stock import (
    BuyZoneVerdict,
    FundamentalMetrics,
    PricePoint,
    PriceRangeSummary,
    TechnicalIndicators,
)


def _safe_round(val: float | int | None, digits: int = 2) -> float | None:
    if val is None:
        return None
    try:
        num = float(val)
        if math.isnan(num) or math.isinf(num):
            return None
        return round(num, digits)
    except (TypeError, ValueError):
        return None


def compute_rsi(closes: pd.Series, period: int = 14) -> float | None:
    """Calculate 14-day Wilder RSI from a closing price series."""
    if len(closes) < period + 1:
        return None
    delta = closes.diff()
    gains = delta.clip(lower=0.0)
    losses = -delta.clip(upper=0.0)

    avg_gain = gains.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = losses.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    last_loss = float(avg_loss.iloc[-1])
    last_gain = float(avg_gain.iloc[-1])
    if last_loss == 0:
        return 100.0 if last_gain > 0 else 50.0
    rs = last_gain / last_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return _safe_round(rsi, 2)


def compute_technicals(df: pd.DataFrame) -> TechnicalIndicators:
    """Compute SMAs, 14-day RSI, support/resistance zone, and annualized volatility."""
    closes = df["Close"].dropna()
    if closes.empty:
        return TechnicalIndicators()

    sma_20 = _safe_round(closes.rolling(20).mean().iloc[-1]) if len(closes) >= 20 else None
    sma_50 = _safe_round(closes.rolling(50).mean().iloc[-1]) if len(closes) >= 50 else None
    sma_200 = _safe_round(closes.rolling(200).mean().iloc[-1]) if len(closes) >= 200 else None
    rsi_14 = compute_rsi(closes, 14)

    recent_window = df.tail(min(60, len(df)))
    support_level = _safe_round(recent_window["Low"].quantile(0.15))
    resistance_level = _safe_round(recent_window["High"].quantile(0.85))

    daily_returns = closes.pct_change().dropna()
    volatility_pct = None
    if len(daily_returns) >= 10:
        volatility_pct = _safe_round(float(daily_returns.std() * np.sqrt(252) * 100), 2)

    return TechnicalIndicators(
        sma_20=sma_20,
        sma_50=sma_50,
        sma_200=sma_200,
        rsi_14=rsi_14,
        support_level=support_level,
        resistance_level=resistance_level,
        volatility_pct=volatility_pct,
    )


def build_price_range(
    current_price: float,
    df: pd.DataFrame,
    info: dict[str, Any],
) -> PriceRangeSummary:
    """Compute 52-week and selected-period low/high metrics."""
    period_low = float(df["Low"].min())
    period_high = float(df["High"].max())

    low_52w_raw = info.get("fiftyTwoWeekLow")
    high_52w_raw = info.get("fiftyTwoWeekHigh")

    low_52w = float(low_52w_raw) if low_52w_raw else period_low
    high_52w = float(high_52w_raw) if high_52w_raw else period_high

    pct_above_low = ((current_price - low_52w) / low_52w * 100.0) if low_52w > 0 else 0.0
    pct_below_high = ((high_52w - current_price) / high_52w * 100.0) if high_52w > 0 else 0.0

    return PriceRangeSummary(
        low_52w=round(low_52w, 2),
        high_52w=round(high_52w, 2),
        period_low=round(period_low, 2),
        period_high=round(period_high, 2),
        pct_above_52w_low=round(pct_above_low, 2),
        pct_below_52w_high=round(pct_below_high, 2),
    )


def _to_pct(raw: float | int | None) -> float | None:
    if raw is None:
        return None
    try:
        val = float(raw)
        if math.isnan(val) or math.isinf(val):
            return None
        return _safe_round(val if abs(val) > 1.5 else val * 100, 2)
    except (TypeError, ValueError):
        return None


def build_fundamentals(info: dict[str, Any], fallback_sector: str | None = None) -> FundamentalMetrics:
    """Extract clean fundamental valuation fields from Yahoo Finance metadata."""
    market_cap = info.get("marketCap")
    market_cap_cr = _safe_round(market_cap / 1e7, 2) if market_cap else None

    div_yield = info.get("dividendYield")
    div_yield_pct = None
    if div_yield is not None:
        div_val = float(div_yield)
        div_yield_pct = _safe_round(div_val if div_val > 1 else div_val * 100, 2)

    return FundamentalMetrics(
        pe_ratio=_safe_round(info.get("trailingPE")),
        pb_ratio=_safe_round(info.get("priceToBook")),
        market_cap_cr=market_cap_cr,
        dividend_yield_pct=div_yield_pct,
        eps=_safe_round(info.get("trailingEps")),
        book_value=_safe_round(info.get("bookValue")),
        roe_pct=_to_pct(info.get("returnOnEquity")),
        profit_margin_pct=_to_pct(info.get("profitMargins")),
        debt_to_equity=_safe_round(info.get("debtToEquity")),
        revenue_growth_pct=_to_pct(info.get("revenueGrowth")),
        sector=info.get("sector") or fallback_sector,
        industry=info.get("industry"),
    )


def compute_buy_zone_and_verdict(
    current_price: float,
    price_range: PriceRangeSummary,
    technicals: TechnicalIndicators,
    fundamentals: FundamentalMetrics,
) -> BuyZoneVerdict:
    """
    Score a stock (0-100) and derive an explainable Ideal Entry Zone using
    52-week range position, moving averages, RSI momentum, and P/E sanity checks.
    """
    score = 50
    reasons: list[str] = []

    # 1. RSI momentum check
    rsi = technicals.rsi_14
    if rsi is not None:
        if rsi <= 32:
            score += 18
            reasons.append(f"RSI ({rsi}) is oversold — strong dip-buying zone.")
        elif rsi <= 45:
            score += 10
            reasons.append(f"RSI ({rsi}) is cool — healthy entry momentum.")
        elif rsi >= 72:
            score -= 18
            reasons.append(f"RSI ({rsi}) is overbought — high risk of short-term pullback.")
        elif rsi >= 62:
            score -= 6
            reasons.append(f"RSI ({rsi}) is slightly elevated.")
        else:
            reasons.append(f"RSI ({rsi}) is in a neutral zone.")

    # 2. Moving average trend & discount check
    if technicals.sma_50 is not None and technicals.sma_50 > 0:
        diff_50 = (current_price - technicals.sma_50) / technicals.sma_50 * 100
        if -8 <= diff_50 <= 1:
            score += 10
            reasons.append(f"Trading near/slightly below 50-DMA (₹{technicals.sma_50}).")
        elif diff_50 < -8:
            score += 4
            reasons.append(f"Trading {abs(diff_50):.1f}% below 50-DMA — watch for trend stabilization.")
        elif diff_50 > 12:
            score -= 8
            reasons.append(f"Stretched {diff_50:.1f}% above 50-DMA — consider waiting for a pullback.")

    if technicals.sma_200 is not None and technicals.sma_200 > 0:
        if current_price >= technicals.sma_200:
            score += 6
            reasons.append(f"Above 200-DMA (₹{technicals.sma_200}) — primary long-term uptrend intact.")
        else:
            score -= 4
            reasons.append(f"Below 200-DMA (₹{technicals.sma_200}) — weaker long-term trend.")

    # 3. 52-week range position
    span = price_range.high_52w - price_range.low_52w
    if span > 0:
        pos_in_range = (current_price - price_range.low_52w) / span
        if pos_in_range <= 0.30:
            score += 12
            reasons.append(
                f"Trading in the lower 30% of its 52-week range (52W Low: ₹{price_range.low_52w})."
            )
        elif pos_in_range >= 0.88:
            score -= 10
            reasons.append(
                f"Near 52-week high (₹{price_range.high_52w}) — limited margin of safety."
            )

    # 4. P/E sanity check
    pe = fundamentals.pe_ratio
    if pe is not None:
        if 0 < pe <= 22:
            score += 8
            reasons.append(f"Reasonable P/E ratio ({pe}) relative to earnings.")
        elif pe > 55:
            score -= 10
            reasons.append(f"Rich valuation at P/E {pe} — priced for high growth.")
        elif pe < 0:
            score -= 12
            reasons.append("Negative trailing earnings (negative P/E) — higher fundamental risk.")

    # Clamp score 0..100
    score = max(0, min(100, score))

    # Compute Ideal Buy Zone anchored around support, 50-DMA, 200-DMA, and 52W low
    anchors = [
        val
        for val in (
            technicals.support_level,
            technicals.sma_50,
            technicals.sma_200,
        )
        if val is not None and val > 0
    ]
    if anchors:
        # Blend structural supports, keeping below extreme highs
        anchor_mid = float(np.median(anchors))
        ideal_low = round(max(price_range.low_52w, min(anchor_mid * 0.96, current_price * 0.97)), 2)
        ideal_high = round(max(ideal_low * 1.02, min(anchor_mid * 1.02, price_range.high_52w * 0.92)), 2)
    else:
        ideal_low = round(price_range.low_52w * 1.02, 2)
        ideal_high = round(price_range.low_52w * 1.12, 2)

    if ideal_high < ideal_low:
        ideal_low, ideal_high = ideal_high, ideal_low

    if score >= 70:
        verdict = "Strong Value Zone"
        is_good_entry = True
    elif score >= 55:
        verdict = "Accumulate / Fair Entry"
        is_good_entry = True
    elif score >= 40:
        verdict = "Neutral / Hold"
        is_good_entry = False
    else:
        verdict = "Overheated / Wait for Dip"
        is_good_entry = False

    if current_price <= ideal_high and not is_good_entry and score >= 48:
        reasons.append(f"Price is inside your estimated value zone (₹{ideal_low}–₹{ideal_high}).")

    return BuyZoneVerdict(
        ideal_buy_low=ideal_low,
        ideal_buy_high=ideal_high,
        score=score,
        verdict=verdict,
        is_good_entry=is_good_entry,
        reasons=reasons,
    )


def serialize_history(df: pd.DataFrame) -> list[PricePoint]:
    """Convert OHLCV DataFrame rows into clean PricePoint objects."""
    points: list[PricePoint] = []
    for idx, row in df.iterrows():
        date_str = idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx)[:10]
        close_val = _safe_round(row.get("Close"))
        if close_val is None:
            continue
        open_val = _safe_round(row.get("Open")) or close_val
        high_val = _safe_round(row.get("High")) or close_val
        low_val = _safe_round(row.get("Low")) or close_val
        vol_raw = row.get("Volume", 0)
        vol_val = 0 if pd.isna(vol_raw) else int(vol_raw)
        points.append(
            PricePoint(
                date=date_str,
                open=open_val,
                high=high_val,
                low=low_val,
                close=close_val,
                volume=vol_val,
            )
        )
    return points
