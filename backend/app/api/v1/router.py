from fastapi import APIRouter

from app.api.v1 import auth, health, portfolio, stocks, watchlist

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(stocks.router)
api_router.include_router(portfolio.router)
api_router.include_router(watchlist.router)
