from collections.abc import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


def normalize_database_url(url: str) -> str:
    """Normalize PostgreSQL URLs to use SQLAlchemy's psycopg (v3) dialect."""
    cleaned = url.strip()
    if cleaned.startswith("postgres://"):
        return "postgresql+psycopg://" + cleaned[len("postgres://") :]
    if cleaned.startswith("postgresql://"):
        return "postgresql+psycopg://" + cleaned[len("postgresql://") :]
    return cleaned


DATABASE_URL = normalize_database_url(settings.DATABASE_URL)

connect_args = (
    {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def ensure_schema_updates() -> None:
    """Safely add newer columns to existing tables without losing user data."""
    if DATABASE_URL.startswith("sqlite"):
        with engine.begin() as conn:
            cols = [
                row[1]
                for row in conn.execute(text("PRAGMA table_info(holdings)")).fetchall()
            ]
            if cols and "brokerage_pct" not in cols:
                conn.execute(
                    text(
                        "ALTER TABLE holdings ADD COLUMN brokerage_pct FLOAT NOT NULL DEFAULT 0.0"
                    )
                )
        return

    if DATABASE_URL.startswith("postgresql"):
        with engine.begin() as conn:
            conn.execute(
                text(
                    "ALTER TABLE holdings ADD COLUMN IF NOT EXISTS brokerage_pct DOUBLE PRECISION NOT NULL DEFAULT 0.0"
                )
            )


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
