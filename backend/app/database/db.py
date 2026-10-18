"""
Database engine and session management.

Works with BOTH SQLite (used automatically in dev/sandbox testing) and
MySQL (used when you set DATABASE_URL to a mysql+pymysql:// string in
your local .env). No code changes are needed to switch — SQLAlchemy
handles the dialect differences.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import DATABASE_URL

# SQLite needs this connect_arg when used with FastAPI's threaded
# request handling; MySQL does not, so we only add it conditionally.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables. Call once on app startup."""
    # Import models here so they're registered on Base before create_all
    from app.models import stock, prediction, alert  # noqa: F401
    Base.metadata.create_all(bind=engine)
