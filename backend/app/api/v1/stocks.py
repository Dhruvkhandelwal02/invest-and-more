from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.stock import (
    StockAnalysisResponse,
    StockCatalogResponse,
    StockCompareItem,
    StockCompareResponse,
    StockSearchItem,
)
from app.services.market_data import analyze_stock
from app.services.nse_catalog import get_catalog_sectors, search_catalog

router = APIRouter(prefix="/stocks", tags=["Stocks & Analysis"])


@router.get("/catalog", response_model=StockCatalogResponse)
def list_catalog(
    sector: str | None = Query(default=None, description="Optional sector filter"),
    limit: int = Query(default=150, ge=1, le=250),
) -> StockCatalogResponse:
    """List curated NSE/BSE stocks along with available sector filters."""
    items = search_catalog("", sector=sector, limit=limit)
    return StockCatalogResponse(
        total=len(items),
        sectors=get_catalog_sectors(),
        items=items,
    )


@router.get("/search", response_model=list[StockSearchItem])
def search_stocks(
    q: str = Query(default="", description="Search by NSE/BSE symbol, company name, or sector"),
    sector: str | None = Query(default=None, description="Optional sector filter"),
    limit: int = Query(default=20, ge=1, le=50),
) -> list[StockSearchItem]:
    """Search curated NSE/BSE stocks or resolve a custom ticker symbol."""
    return search_catalog(q, sector=sector, limit=limit)


@router.get("/compare", response_model=StockCompareResponse)
def compare_stocks(
    symbols: str = Query(
        ...,
        description="Comma-separated NSE/BSE symbols (e.g. TCS,INFY,RELIANCE)",
    ),
    exchange: str = Query(default="NSE", pattern="^(NSE|BSE|nse|bse)$"),
    db: Session = Depends(get_db),
) -> StockCompareResponse:
    """Compare up to 5 NSE/BSE stocks side-by-side on price, 52W range, buy zone, and score."""
    raw_list = [s.strip() for s in symbols.split(",") if s.strip()]
    if not raw_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one stock symbol.",
        )
    if len(raw_list) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can compare up to 5 stocks at a time.",
        )

    items: list[StockCompareItem] = []
    for sym in raw_list:
        analysis = analyze_stock(db, sym, exchange=exchange.upper(), period="1y")
        items.append(
            StockCompareItem(
                symbol=analysis.symbol,
                exchange=analysis.exchange,
                company_name=analysis.company_name,
                current_price=analysis.current_price,
                day_change_pct=analysis.day_change_pct,
                low_52w=analysis.price_range.low_52w,
                high_52w=analysis.price_range.high_52w,
                ideal_buy_low=analysis.analysis.ideal_buy_low,
                ideal_buy_high=analysis.analysis.ideal_buy_high,
                rsi_14=analysis.technicals.rsi_14,
                pe_ratio=analysis.fundamentals.pe_ratio,
                score=analysis.analysis.score,
                verdict=analysis.analysis.verdict,
            )
        )
    return StockCompareResponse(items=items)


@router.get("/{symbol}/analyze", response_model=StockAnalysisResponse)
def get_stock_analysis(
    symbol: str,
    exchange: str = Query(default="NSE", pattern="^(NSE|BSE|nse|bse)$"),
    period: str = Query(default="1y", description="Chart window: 1mo, 3mo, 6mo, 1y, 2y, 5y"),
    refresh: bool = Query(default=False, description="Bypass cache and fetch fresh data"),
    db: Session = Depends(get_db),
) -> StockAnalysisResponse:
    """
    Analyze an NSE/BSE stock: returns lowest/highest prices, 50/200-DMA, RSI,
    estimated ideal buy zone, quantitative score, and historical OHLCV chart data.
    """
    return analyze_stock(
        db=db,
        symbol=symbol,
        exchange=exchange.upper(),
        period=period,
        force_refresh=refresh,
    )
