"""
Database connection management module.
Provides connection pooling and session management for SQL Server.
"""

import os
from typing import Optional
from contextlib import contextmanager
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from loguru import logger

# Load environment variables
load_dotenv()


class DatabaseConfig:
    """Database configuration from environment variables."""

    def __init__(self):
        # Option 1: Use individual parameters
        self.server = os.getenv("DB_SERVER", "localhost")
        self.database = os.getenv("DB_NAME", "PurchaseRequisitionDB")
        self.username = os.getenv("DB_USERNAME")
        self.password = os.getenv("DB_PASSWORD")
        self.driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

        # Option 2: Use connection string directly
        self.connection_string = os.getenv("DB_CONNECTION_STRING")

    def get_connection_string(self) -> str:
        """Build SQLAlchemy connection string."""
        if self.connection_string:
            return self.connection_string

        # Build from individual parameters
        if not all([self.server, self.database, self.username, self.password]):
            raise ValueError(
                "Database configuration incomplete. Set either DB_CONNECTION_STRING "
                "or all of: DB_SERVER, DB_NAME, DB_USERNAME, DB_PASSWORD"
            )

        # URL encode the driver name
        driver_encoded = self.driver.replace(" ", "+")

        connection_string = (
            f"mssql+pyodbc://{self.username}:{self.password}@"
            f"{self.server}/{self.database}?driver={driver_encoded}"
        )

        return connection_string


class DatabaseManager:
    """Manages database connections and sessions."""

    _instance: Optional["DatabaseManager"] = None
    _engine = None
    _session_factory = None

    def __new__(cls):
        """Singleton pattern to ensure single connection pool."""
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize database connection pool."""
        if self._engine is None:
            self._initialize_engine()

    def _initialize_engine(self):
        """Create SQLAlchemy engine with connection pooling."""
        try:
            config = DatabaseConfig()
            connection_string = config.get_connection_string()

            # Create engine with connection pooling
            self._engine = create_engine(
                connection_string,
                poolclass=QueuePool,
                pool_size=5,  # Number of connections to maintain
                max_overflow=10,  # Additional connections when pool is full
                pool_pre_ping=True,  # Verify connections before using
                pool_recycle=3600,  # Recycle connections after 1 hour
                echo=os.getenv("ENABLE_DEBUG", "False").lower() == "true",
            )

            # Create session factory
            self._session_factory = sessionmaker(bind=self._engine)

            logger.info("Database engine initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize database engine: {e}")
            raise

    def get_engine(self):
        """Get the SQLAlchemy engine."""
        return self._engine

    def get_session(self) -> Session:
        """Get a new database session."""
        if self._session_factory is None:
            raise RuntimeError("Database not initialized")
        return self._session_factory()

    @contextmanager
    def session_scope(self):
        """
        Provide a transactional scope for database operations.

        Usage:
            with db_manager.session_scope() as session:
                session.execute(...)
        """
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database transaction failed: {e}")
            raise
        finally:
            session.close()

    def test_connection(self) -> bool:
        """
        Test database connectivity.

        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            with self.session_scope() as session:
                result = session.execute(text("SELECT 1"))
                logger.info("Database connection test successful")
                return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

    def close(self):
        """Close all database connections."""
        if self._engine:
            self._engine.dispose()
            logger.info("Database connections closed")


# Singleton instance
db_manager = DatabaseManager()


def get_db_session() -> Session:
    """
    Convenience function to get a database session.

    Returns:
        Session: SQLAlchemy session
    """
    return db_manager.get_session()


# If run directly, test the connection
if __name__ == "__main__":
    import sys

    logger.info("Testing database connection...")

    # Test connection
    if db_manager.test_connection():
        print("✓ Database connection successful!")
        print(f"  Server: {DatabaseConfig().server}")
        print(f"  Database: {DatabaseConfig().database}")
        sys.exit(0)
    else:
        print("✗ Database connection failed!")
        print("  Check your .env configuration and ensure SQL Server is running.")
        sys.exit(1)
