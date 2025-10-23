"""
Database connection and query utilities
"""

import sqlite3
import psycopg2
from typing import Optional, Dict, Any, List
from contextlib import contextmanager
import logging

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, db_type: str = "sqlite", connection_string: str = None):
        self.db_type = db_type
        self.connection_string = connection_string
        self.logger = logging.getLogger(__name__)
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        connection = None
        try:
            if self.db_type == "sqlite":
                connection = sqlite3.connect(self.connection_string or ":memory:")
                connection.row_factory = sqlite3.Row
            elif self.db_type == "postgresql":
                connection = psycopg2.connect(self.connection_string)
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
            
            yield connection
        except Exception as e:
            self.logger.error(f"Database connection error: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection:
                connection.close()
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if self.db_type == "sqlite":
                return [dict(row) for row in cursor.fetchall()]
            else:
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def execute_update(self, query: str, params: tuple = None) -> int:
        """Execute an INSERT/UPDATE/DELETE query"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            conn.commit()
            return cursor.rowcount
    
    def create_table(self, table_name: str, columns: Dict[str, str]) -> bool:
        """Create a table with specified columns"""
        try:
            column_definitions = ", ".join([f"{name} {type_}" for name, type_ in columns.items()])
            query = f"CREATE TABLE IF NOT EXISTS {table_name} ({column_definitions})"
            
            self.execute_update(query)
            self.logger.info(f"Table {table_name} created successfully")
            return True
        except Exception as e:
            self.logger.error(f"Error creating table {table_name}: {e}")
            return False

class UserRepository:
    """Repository for user-related database operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.logger = logging.getLogger(__name__)
    
    def create_user(self, username: str, email: str, password_hash: str) -> Optional[int]:
        """Create a new user in the database"""
        try:
            query = """
                INSERT INTO users (username, email, password_hash, created_at)
                VALUES (?, ?, ?, datetime('now'))
            """
            self.db.execute_update(query, (username, email, password_hash))
            
            # Get the last inserted ID
            result = self.db.execute_query("SELECT last_insert_rowid() as id")
            return result[0]['id'] if result else None
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email address"""
        try:
            query = "SELECT * FROM users WHERE email = ?"
            results = self.db.execute_query(query, (email,))
            return results[0] if results else None
        except Exception as e:
            self.logger.error(f"Error getting user by email: {e}")
            return None
    
    def update_user_password(self, user_id: int, new_password_hash: str) -> bool:
        """Update user password"""
        try:
            query = "UPDATE users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?"
            rows_affected = self.db.execute_update(query, (new_password_hash, user_id))
            return rows_affected > 0
        except Exception as e:
            self.logger.error(f"Error updating password: {e}")
            return False

def get_database_config() -> Dict[str, str]:
    """Get database configuration from environment or defaults"""
    import os
    
    return {
        "type": os.getenv("DB_TYPE", "sqlite"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "name": os.getenv("DB_NAME", "app_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "")
    }

