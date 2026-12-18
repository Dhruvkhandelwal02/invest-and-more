from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.db_models import User, WatchlistItem
from app.schemas.portfolio import WatchlistCreate, WatchlistItemOut
from app.services.nse_catalog import normalize_symbol
from app.services.portfolio_service import build_watchlist

router = APIRouter(prefix="/watchlist", tags=["Watchlist & Target Price"])


@router.get("", response_model=list[WatchlistItemOut])
def get_watchlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WatchlistItemOut]:
    """Return user's watchlist with live distance to target buy price."""
    return build_watchlist(db, current_user.id)


@router.post("", response_model=WatchlistItemOut, status_code=status.HTTP_201_CREATED)
def add_watchlist_item(
    payload: WatchlistCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WatchlistItemOut:
    """Add or update a stock and target buy price on the user's watchlist."""
    symbol = normalize_symbol(payload.symbol)
    exchange = payload.exchange.upper()

    existing = (
        db.query(WatchlistItem)
        .filter(
            WatchlistItem.user_id == current_user.id,
            WatchlistItem.symbol == symbol,
            WatchlistItem.exchange == exchange,
        )
        .first()
    )
    if existing:
        existing.target_buy_price = payload.target_buy_price
        existing.notes = payload.notes
        db.commit()
        target_id = existing.id
    else:
        item = WatchlistItem(
            user_id=current_user.id,
            symbol=symbol,
            exchange=exchange,
            target_buy_price=payload.target_buy_price,
            notes=payload.notes,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        target_id = item.id

    for out in build_watchlist(db, current_user.id):
        if out.id == target_id:
            return out
    raise HTTPException(status_code=500, detail="Failed to load watchlist item.")


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove a stock from the user's watchlist."""
    item = (
        db.query(WatchlistItem)
        .filter(WatchlistItem.id == item_id, WatchlistItem.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist item not found.",
        )
    db.delete(item)
    db.commit()
