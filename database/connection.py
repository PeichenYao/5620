"""
Database connection management
"""
from contextlib import contextmanager
from typing import Generator
from sqlalchemy.orm import Session

from .config import db_config


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions

    Yields:
        Session: SQLAlchemy database session
    """
    session = db_config.session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Initialize database engine"""
    return db_config.engine