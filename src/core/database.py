"""Database connection manager for ARCHER"""

import sqlite3
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager


class Database:
    """SQLite database manager with connection pooling and schema initialization"""
    
    def __init__(self, db_path: str):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        
        # Ensure parent directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize connection
        self._connect()
    
    def _connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        
        # Enable foreign keys
        self.conn.execute("PRAGMA foreign_keys = ON")
        
    def initialize_schema(self, schema_path: str):
        """
        Initialize database schema from SQL file
        
        Args:
            schema_path: Path to schema.sql file
        """
        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"Schema file not found: {schema_path}")
        
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # Execute schema (split by semicolons and execute each statement)
        cursor = self.conn.cursor()
        cursor.executescript(schema_sql)
        self.conn.commit()
        
        print(f"✓ Database schema initialized from {schema_path}")
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        Execute a single query
        
        Args:
            query: SQL query string
            params: Query parameters (prevents SQL injection)
            
        Returns:
            Cursor object with results
        """
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        self.conn.commit()
        return cursor
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """
        Fetch single row
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Single row as dictionary, or None
        """
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def fetchall(self, query: str, params: tuple = ()) -> List[Dict]:
        """
        Fetch all rows
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of rows as dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    @contextmanager
    def transaction(self):
        """
        Context manager for database transactions
        
        Usage:
            with db.transaction():
                db.execute("INSERT INTO ...")
                db.execute("UPDATE ...")
        """
        try:
            yield self
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Singleton instance (shared across modules)
_db_instance: Optional[Database] = None


def get_database(db_path: str = None) -> Database:
    """
    Get or create database singleton instance
    
    Args:
        db_path: Path to database file (required on first call)
        
    Returns:
        Database instance
    """
    global _db_instance
    
    if _db_instance is None:
        if db_path is None:
            raise ValueError("db_path required when creating database instance")
        _db_instance = Database(db_path)
    
    return _db_instance
