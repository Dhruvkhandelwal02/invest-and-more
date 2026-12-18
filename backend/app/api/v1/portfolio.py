from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.db_models import Holding, User
from app.schemas.portfolio import (
    HoldingAnalysisOut,
    HoldingCreate,
    HoldingUpdate,
    PortfolioSummaryOut,
)
from app.services.nse_catalog import normalize_symbol
from app.services.portfolio_service import build_portfolio_summary

router = APIRouter(prefix="/portfolio", tags=["Portfolio & Holdings"])


@router.get("", response_model=PortfolioSummaryOut)
def get_portfolio(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PortfolioSummaryOut:
    """Return full portfolio valuation, P&L, sector allocation, and holding insights."""
    return build_portfolio_summary(db, current_user.id)


@router.post(
    "/holdings",
    response_model=HoldingAnalysisOut,
    status_code=status.HTTP_201_CREATED,
)
def add_holding(
    payload: HoldingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HoldingAnalysisOut:
    """Add a new NSE/BSE stock holding to the user's portfolio."""
    holding = Holding(
        user_id=current_user.id,
        symbol=normalize_symbol(payload.symbol),
        exchange=payload.exchange.upper(),
        quantity=payload.quantity,
        avg_buy_price=payload.avg_buy_price,
        brokerage_pct=payload.brokerage_pct,
        buy_date=payload.buy_date,
        notes=payload.notes,
    )
    db.add(holding)
    db.commit()
    db.refresh(holding)

    summary = build_portfolio_summary(db, current_user.id)
    for item in summary.holdings:
        if item.id == holding.id:
            return item
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Failed to compute created holding analysis.",
    )


@router.put("/holdings/{holding_id}", response_model=HoldingAnalysisOut)
def update_holding(
    holding_id: int,
    payload: HoldingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HoldingAnalysisOut:
    """Update quantity, average buy price, or notes for an existing holding."""
    holding = (
        db.query(Holding)
        .filter(Holding.id == holding_id, Holding.user_id == current_user.id)
        .first()
    )
    if not holding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Holding not found.",
        )

    if payload.symbol is not None:
        holding.symbol = normalize_symbol(payload.symbol)
    if payload.exchange is not None:
        holding.exchange = payload.exchange.upper()
    if payload.quantity is not None:
        holding.quantity = payload.quantity
    if payload.avg_buy_price is not None:
        holding.avg_buy_price = payload.avg_buy_price
    if payload.brokerage_pct is not None:
        holding.brokerage_pct = payload.brokerage_pct
    if payload.buy_date is not None:
        holding.buy_date = payload.buy_date
    if payload.notes is not None:
        holding.notes = payload.notes

    db.commit()
    summary = build_portfolio_summary(db, current_user.id)
    for item in summary.holdings:
        if item.id == holding.id:
            return item
    raise HTTPException(status_code=404, detail="Holding not found after update.")


@router.delete("/holdings/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_holding(
    holding_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove a holding from the authenticated user's portfolio."""
    holding = (
        db.query(Holding)
        .filter(Holding.id == holding_id, Holding.user_id == current_user.id)
        .first()
    )
    if not holding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Holding not found.",
        )
    db.delete(holding)
    db.commit()
