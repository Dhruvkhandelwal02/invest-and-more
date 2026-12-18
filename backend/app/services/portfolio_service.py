from collections import defaultdict
from sqlalchemy.orm import Session

from app.models.db_models import Holding, WatchlistItem
from app.schemas.portfolio import (
    ChargesBreakdown,
    HoldingAnalysisOut,
    PortfolioSummaryOut,
    SectorAllocation,
    WatchlistItemOut,
)
from app.services.market_data import analyze_stock

# Standard Indian NSE/BSE equity delivery statutory rates (approximate)
STT_DELIVERY_RATE = 0.001  # 0.1% on buy + 0.1% on sell
EXCHANGE_TXN_RATE_NSE = 0.0000297  # ~0.00297% NSE cash
EXCHANGE_TXN_RATE_BSE = 0.0000375  # ~0.00375% BSE cash
SEBI_FEE_RATE = 0.000001  # ₹10 per crore
STAMP_DUTY_BUY_RATE = 0.00015  # 0.015% on buy value
GST_RATE = 0.18  # 18% GST on brokerage + exchange txn + SEBI fees
DP_SELL_CHARGE = 15.93  # Typical CDSL/NSDL DP charge on sell


def compute_delivery_charges(
    invested: float,
    current_val: float,
    exchange: str = "NSE",
    brokerage_pct: float = 0.0,
) -> ChargesBreakdown:
    """
    Estimate round-trip Indian equity delivery charges (buy + exit at current value):
    Brokerage, STT, Stamp Duty, Exchange/SEBI fees + GST, and DP sell charge.
    """
    turnover = invested + current_val
    rate = brokerage_pct / 100.0
    brokerage = turnover * rate

    stt = (invested * STT_DELIVERY_RATE) + (current_val * STT_DELIVERY_RATE)
    stamp_duty = invested * STAMP_DUTY_BUY_RATE

    exch_rate = EXCHANGE_TXN_RATE_BSE if exchange.upper() == "BSE" else EXCHANGE_TXN_RATE_NSE
    exch_and_sebi = turnover * (exch_rate + SEBI_FEE_RATE)
    gst = (brokerage + exch_and_sebi) * GST_RATE
    exchange_sebi_gst = exch_and_sebi + gst

    dp_charge = DP_SELL_CHARGE if current_val > 0 else 0.0
    total = brokerage + stt + stamp_duty + exchange_sebi_gst + dp_charge

    return ChargesBreakdown(
        brokerage=round(brokerage, 2),
        stt=round(stt, 2),
        stamp_duty=round(stamp_duty, 2),
        exchange_sebi_gst=round(exchange_sebi_gst, 2),
        dp_charge=round(dp_charge, 2),
        total_charges=round(total, 2),
    )


def _derive_action_hint(
    current_price: float,
    avg_buy_price: float,
    net_pnl_pct: float,
    is_good_entry: bool,
    rsi_14: float | None,
) -> str:
    if current_price < avg_buy_price and is_good_entry:
        return "Below your buy price & in a value zone — good averaging candidate."
    if net_pnl_pct >= 20 and rsi_14 is not None and rsi_14 >= 70:
        return f"Up {net_pnl_pct:.1f}% net with overbought RSI ({rsi_14}) — consider trailing stop."
    if is_good_entry:
        return "Trading near attractive technical/value levels — hold or accumulate."
    if net_pnl_pct < -15:
        return "Drawdown >15% — review fundamentals before adding more."
    return "Hold & track support/resistance levels."


def build_portfolio_summary(db: Session, user_id: int) -> PortfolioSummaryOut:
    """Calculate live portfolio gross/net P&L after charges, sector allocation, and hints."""
    rows = (
        db.query(Holding)
        .filter(Holding.user_id == user_id)
        .order_by(Holding.created_at.desc())
        .all()
    )

    analyzed_holdings: list[HoldingAnalysisOut] = []
    sector_totals: dict[str, float] = defaultdict(float)
    total_invested = 0.0
    total_current = 0.0
    total_charges = 0.0
    total_day_pnl = 0.0

    for h in rows:
        invested = round(h.quantity * h.avg_buy_price, 2)
        try:
            stock = analyze_stock(db, h.symbol, h.exchange, period="1y")
            cur_price = stock.current_price
            day_change = stock.day_change
            day_change_pct = stock.day_change_pct
            company_name = stock.company_name
            sector = stock.fundamentals.sector or "Other"
            ideal_low = stock.analysis.ideal_buy_low
            ideal_high = stock.analysis.ideal_buy_high
            verdict = stock.analysis.verdict
            score = stock.analysis.score
            is_good = stock.analysis.is_good_entry
            rsi_14 = stock.technicals.rsi_14
        except Exception:
            cur_price = h.avg_buy_price
            day_change = 0.0
            day_change_pct = 0.0
            company_name = h.symbol
            sector = "Other"
            ideal_low = h.avg_buy_price
            ideal_high = h.avg_buy_price
            verdict = "Unavailable"
            score = 50
            is_good = False
            rsi_14 = None

        current_val = round(h.quantity * cur_price, 2)
        pnl = round(current_val - invested, 2)
        pnl_pct = round((pnl / invested * 100.0) if invested > 0 else 0.0, 2)

        charges = compute_delivery_charges(
            invested=invested,
            current_val=current_val,
            exchange=h.exchange,
            brokerage_pct=h.brokerage_pct,
        )
        net_pnl = round(pnl - charges.total_charges, 2)
        net_pnl_pct = round((net_pnl / invested * 100.0) if invested > 0 else 0.0, 2)

        total_invested += invested
        total_current += current_val
        total_charges += charges.total_charges
        total_day_pnl += h.quantity * day_change
        sector_totals[sector] += current_val

        analyzed_holdings.append(
            HoldingAnalysisOut(
                id=h.id,
                symbol=h.symbol,
                exchange=h.exchange,
                company_name=company_name,
                sector=sector,
                quantity=h.quantity,
                avg_buy_price=h.avg_buy_price,
                brokerage_pct=h.brokerage_pct,
                buy_date=h.buy_date,
                notes=h.notes,
                current_price=cur_price,
                day_change_pct=day_change_pct,
                invested_value=invested,
                current_value=current_val,
                pnl=pnl,
                pnl_pct=pnl_pct,
                estimated_charges=charges,
                net_pnl=net_pnl,
                net_pnl_pct=net_pnl_pct,
                ideal_buy_low=ideal_low,
                ideal_buy_high=ideal_high,
                verdict=verdict,
                score=score,
                action_hint=_derive_action_hint(
                    cur_price, h.avg_buy_price, net_pnl_pct, is_good, rsi_14
                ),
                created_at=h.created_at,
            )
        )

    total_invested = round(total_invested, 2)
    total_current = round(total_current, 2)
    total_pnl = round(total_current - total_invested, 2)
    total_pnl_pct = round(
        (total_pnl / total_invested * 100.0) if total_invested > 0 else 0.0, 2
    )
    total_charges = round(total_charges, 2)
    total_net_pnl = round(total_pnl - total_charges, 2)
    total_net_pnl_pct = round(
        (total_net_pnl / total_invested * 100.0) if total_invested > 0 else 0.0, 2
    )
    total_day_pnl = round(total_day_pnl, 2)

    best_performer = None
    worst_performer = None
    if analyzed_holdings:
        best = max(analyzed_holdings, key=lambda x: x.net_pnl_pct)
        worst = min(analyzed_holdings, key=lambda x: x.net_pnl_pct)
        best_performer = f"{best.symbol} ({best.net_pnl_pct:+.2f}%)"
        worst_performer = f"{worst.symbol} ({worst.net_pnl_pct:+.2f}%)"

    sector_allocation = [
        SectorAllocation(
            sector=sec,
            value=round(val, 2),
            percentage=round((val / total_current * 100.0) if total_current > 0 else 0.0, 2),
        )
        for sec, val in sorted(sector_totals.items(), key=lambda kv: kv[1], reverse=True)
    ]

    return PortfolioSummaryOut(
        total_invested=total_invested,
        total_current_value=total_current,
        total_pnl=total_pnl,
        total_pnl_pct=total_pnl_pct,
        total_estimated_charges=total_charges,
        total_net_pnl=total_net_pnl,
        total_net_pnl_pct=total_net_pnl_pct,
        day_pnl=total_day_pnl,
        holdings_count=len(analyzed_holdings),
        best_performer=best_performer,
        worst_performer=worst_performer,
        sector_allocation=sector_allocation,
        holdings=analyzed_holdings,
    )


def build_watchlist(db: Session, user_id: int) -> list[WatchlistItemOut]:
    """Evaluate watchlist items against target buy prices and computed buy zones."""
    items = (
        db.query(WatchlistItem)
        .filter(WatchlistItem.user_id == user_id)
        .order_by(WatchlistItem.created_at.desc())
        .all()
    )

    result: list[WatchlistItemOut] = []
    for item in items:
        try:
            stock = analyze_stock(db, item.symbol, item.exchange, period="1y")
            cur_price = stock.current_price
            day_change_pct = stock.day_change_pct
            low_52w = stock.price_range.low_52w
            ideal_low = stock.analysis.ideal_buy_low
            ideal_high = stock.analysis.ideal_buy_high
            verdict = stock.analysis.verdict
            score = stock.analysis.score
            company_name = stock.company_name
        except Exception:
            cur_price = 0.0
            day_change_pct = 0.0
            low_52w = 0.0
            ideal_low = 0.0
            ideal_high = 0.0
            verdict = "Unavailable"
            score = 50
            company_name = item.symbol

        target = item.target_buy_price
        distance_pct = None
        target_reached = False
        if target and cur_price > 0:
            distance_pct = round((cur_price - target) / target * 100.0, 2)
            target_reached = cur_price <= target

        result.append(
            WatchlistItemOut(
                id=item.id,
                symbol=item.symbol,
                exchange=item.exchange,
                company_name=company_name,
                current_price=cur_price,
                day_change_pct=day_change_pct,
                low_52w=low_52w,
                ideal_buy_low=ideal_low,
                ideal_buy_high=ideal_high,
                target_buy_price=target,
                distance_to_target_pct=distance_pct,
                target_reached=target_reached,
                verdict=verdict,
                score=score,
                notes=item.notes,
                created_at=item.created_at,
            )
        )

    return result
