"""
Database connection manager to handle SQLite locking issues
"""

import sqlite3
import threading
import time
from contextlib import contextmanager
from typing import Optional

class DatabaseManager:
    """Manages SQLite database connections with proper locking and timeout handling"""

    def __init__(self, db_path: str, timeout: float = 30.0):
        self.db_path = db_path
        self.timeout = timeout
        self._local = threading.local()

    def get_connection(self) -> sqlite3.Connection:
        """Get a database connection for the current thread"""
        if not hasattr(self._local, 'connection') or self._local.connection is None:
            self._local.connection = sqlite3.connect(
                self.db_path,
                timeout=self.timeout,
                check_same_thread=False
            )
            # Enable WAL mode for better concurrency
            self._local.connection.execute('PRAGMA journal_mode=WAL')
            # Set busy timeout to handle locks gracefully
            self._local.connection.execute(f'PRAGMA busy_timeout={int(self.timeout * 1000)}')
            # Optimize for our use case
            self._local.connection.execute('PRAGMA synchronous=NORMAL')
            self._local.connection.execute('PRAGMA cache_size=10000')
            self._local.connection.execute('PRAGMA temp_store=MEMORY')

        return self._local.connection

    @contextmanager
    def get_cursor(self, commit: bool = True):
        """Context manager for database operations with automatic cleanup"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            yield cursor
            if commit:
                conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            # Don't close connection here, reuse it for the thread

    def close_connection(self):
        """Close the current thread's database connection"""
        if hasattr(self._local, 'connection') and self._local.connection:
            self._local.connection.close()
            self._local.connection = None

    def execute_query(self, query: str, params: tuple = (), fetch: str = None, commit: bool = True):
        """Execute a database query with proper error handling"""
        try:
            with self.get_cursor(commit=commit) as cursor:
                cursor.execute(query, params)

                if fetch == 'one':
                    return cursor.fetchone()
                elif fetch == 'all':
                    return cursor.fetchall()
                elif fetch == 'many':
                    return cursor.fetchmany()
                else:
                    return cursor.lastrowid if cursor.lastrowid else cursor.rowcount

        except sqlite3.OperationalError as e:
            if "database is locked" in str(e).lower():
                # Retry after a short delay
                time.sleep(0.1)
                return self.execute_query(query, params, fetch, commit)
            else:
                raise e
        except Exception as e:
            raise e

# Global database manager instance
db_manager = DatabaseManager('ecommerce.db', timeout=30.0)

def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance"""
    return db_manager