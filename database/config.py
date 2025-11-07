"""
Database configuration module
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


class DatabaseConfig:
    """Database configuration class"""

    def __init__(self):
        self.database_url = os.getenv(
            'DATABASE_URL',
            'sqlite:///ecommerce.db'
        )
        self.echo = os.getenv('DB_ECHO', 'False').lower() == 'true'

    @property
    def engine(self):
        """Get SQLAlchemy engine"""
        if self.database_url.startswith('sqlite'):
            return create_engine(
                self.database_url,
                echo=self.echo,
                poolclass=StaticPool,
                connect_args={
                    "check_same_thread": False,
                    "timeout": 20
                }
            )
        else:
            return create_engine(
                self.database_url,
                echo=self.echo,
                pool_pre_ping=True,
                pool_recycle=300
            )

    @property
    def session_factory(self):
        """Get session factory"""
        return sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False
        )


# Global database configuration instance
db_config = DatabaseConfig()