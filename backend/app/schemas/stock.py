from pydantic import BaseModel


class StockSearchItem(BaseModel):
    symbol: str
    name: str
    sector: str
    nse_ticker: str
    bse_ticker: str


class PricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class PriceRangeSummary(BaseModel):
    low_52w: float
    high_52w: float
    period_low: float
    period_high: float
    pct_above_52w_low: float
    pct_below_52w_high: float


class TechnicalIndicators(BaseModel):
    sma_20: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    rsi_14: float | None = None
    support_level: float | None = None
    resistance_level: float | None = None
    volatility_pct: float | None = None


class FundamentalMetrics(BaseModel):
    pe_ratio: float | None = None
    pb_ratio: float | None = None
    market_cap_cr: float | None = None
    dividend_yield_pct: float | None = None
    eps: float | None = None
    book_value: float | None = None
    roe_pct: float | None = None
    profit_margin_pct: float | None = None
    debt_to_equity: float | None = None
    revenue_growth_pct: float | None = None
    sector: str | None = None
    industry: str | None = None


class StockCatalogResponse(BaseModel):
    total: int
    sectors: list[str]
    items: list[StockSearchItem]


class BuyZoneVerdict(BaseModel):
    ideal_buy_low: float
    ideal_buy_high: float
    score: int
    verdict: str
    is_good_entry: bool
    reasons: list[str]
    disclaimer: str = (
        "For educational and informational purposes only. Not SEBI-registered investment advice."
    )


class StockAnalysisResponse(BaseModel):
    symbol: str
    exchange: str
    yahoo_ticker: str
    company_name: str
    currency: str = "INR"
    current_price: float
    previous_close: float
    day_change: float
    day_change_pct: float
    period: str
    price_range: PriceRangeSummary
    technicals: TechnicalIndicators
    fundamentals: FundamentalMetrics
    analysis: BuyZoneVerdict
    history: list[PricePoint]
    cached: bool = False
    fetched_at: str


class StockCompareItem(BaseModel):
    symbol: str
    exchange: str
    company_name: str
    current_price: float
    day_change_pct: float
    low_52w: float
    high_52w: float
    ideal_buy_low: float
    ideal_buy_high: float
    rsi_14: float | None = None
    pe_ratio: float | None = None
    score: int
    verdict: str


class StockCompareResponse(BaseModel):
    items: list[StockCompareItem]
