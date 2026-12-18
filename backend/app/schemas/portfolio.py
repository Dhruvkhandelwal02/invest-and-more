from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


ExchangeType = Literal["NSE", "BSE"]


class ChargesBreakdown(BaseModel):
    brokerage: float
    stt: float
    stamp_duty: float
    exchange_sebi_gst: float
    dp_charge: float
    total_charges: float


class HoldingCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=24)
    exchange: ExchangeType = "NSE"
    quantity: float = Field(..., gt=0)
    avg_buy_price: float = Field(..., gt=0)
    brokerage_pct: float = Field(default=0.0, ge=0.0, le=5.0)
    buy_date: str | None = Field(default=None, max_length=32)
    notes: str | None = Field(default=None, max_length=255)


class HoldingUpdate(BaseModel):
    symbol: str | None = Field(default=None, min_length=1, max_length=24)
    exchange: ExchangeType | None = None
    quantity: float | None = Field(default=None, gt=0)
    avg_buy_price: float | None = Field(default=None, gt=0)
    brokerage_pct: float | None = Field(default=None, ge=0.0, le=5.0)
    buy_date: str | None = Field(default=None, max_length=32)
    notes: str | None = Field(default=None, max_length=255)


class HoldingAnalysisOut(BaseModel):
    id: int
    symbol: str
    exchange: str
    company_name: str
    sector: str
    quantity: float
    avg_buy_price: float
    brokerage_pct: float
    buy_date: str | None
    notes: str | None
    current_price: float
    day_change_pct: float
    invested_value: float
    current_value: float
    pnl: float
    pnl_pct: float
    estimated_charges: ChargesBreakdown
    net_pnl: float
    net_pnl_pct: float
    ideal_buy_low: float
    ideal_buy_high: float
    verdict: str
    score: int
    action_hint: str
    created_at: datetime


class SectorAllocation(BaseModel):
    sector: str
    value: float
    percentage: float


class PortfolioSummaryOut(BaseModel):
    total_invested: float
    total_current_value: float
    total_pnl: float
    total_pnl_pct: float
    total_estimated_charges: float
    total_net_pnl: float
    total_net_pnl_pct: float
    day_pnl: float
    holdings_count: int
    best_performer: str | None = None
    worst_performer: str | None = None
    sector_allocation: list[SectorAllocation]
    holdings: list[HoldingAnalysisOut]


class WatchlistCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=24)
    exchange: ExchangeType = "NSE"
    target_buy_price: float | None = Field(default=None, gt=0)
    notes: str | None = Field(default=None, max_length=255)


class WatchlistItemOut(BaseModel):
    id: int
    symbol: str
    exchange: str
    company_name: str
    current_price: float
    day_change_pct: float
    low_52w: float
    ideal_buy_low: float
    ideal_buy_high: float
    target_buy_price: float | None
    distance_to_target_pct: float | None
    target_reached: bool
    verdict: str
    score: int
    notes: str | None
    created_at: datetime
