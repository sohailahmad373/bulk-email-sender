"""
Database Manager Module
Handles database connections, query execution, and connection pooling
"""

import psycopg2
from psycopg2 import pool, extras
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import time
import logging
from typing import List, Dict, Optional, Tuple, Any
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global connection pool
_connection_pool = None


def initialize_pool(minconn=None, maxconn=None):
    """
    Initialize the database connection pool (scalable via Config)
    
    Args:
        minconn: Minimum number of connections (uses Config.DB_POOL_MIN if None)
        maxconn: Maximum number of connections (uses Config.DB_POOL_MAX if None)
    """
    global _connection_pool
    
    if _connection_pool is not None:
        logger.warning("Connection pool already initialized")
        return
    
    # Use Config defaults if not specified
    if minconn is None:
        minconn = Config.DB_POOL_MIN
    if maxconn is None:
        maxconn = Config.DB_POOL_MAX
    
    try:
        # Use DATABASE_URL if provided, otherwise use individual settings
        if Config.DATABASE_URL:
            _connection_pool = pool.SimpleConnectionPool(
                minconn,
                maxconn,
                Config.DATABASE_URL
            )
        else:
            # For IPv6 support, wrap hostname in brackets if needed
            host = Config.DB_HOST
            # Check if host looks like IPv6 (contains colons but not wrapped)
            if ':' in host and not host.startswith('['):
                host = f'[{host}]'
            
            _connection_pool = pool.SimpleConnectionPool(
                minconn,
                maxconn,
                host=Config.DB_HOST,  # psycopg2 handles IPv6 automatically
                port=Config.DB_PORT,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )
        
        logger.info(f"Database connection pool initialized (min={minconn}, max={maxconn})")
        
        # Test connection
        conn = get_connection()
        if conn:
            return_connection(conn)
            logger.info("Database connection test successful")
        
    except Exception as e:
        logger.error(f"Failed to initialize connection pool: {e}")
        logger.error("Note: Supabase requires IPv6 connectivity. Ensure your network supports IPv6.")
        raise


def get_connection():
    """
    Get a connection from the pool
    
    Returns:
        psycopg2 connection object
    """
    global _connection_pool
    
    if _connection_pool is None:
        initialize_pool()
    
    try:
        conn = _connection_pool.getconn()
        return conn
    except Exception as e:
        logger.error(f"Failed to get connection from pool: {e}")
        raise


def return_connection(conn):
    """
    Return a connection to the pool
    
    Args:
        conn: Connection to return
    """
    global _connection_pool
    
    if _connection_pool and conn:
        _connection_pool.putconn(conn)


def close_pool():
    """Close all connections in the pool"""
    global _connection_pool
    
    if _connection_pool:
        _connection_pool.closeall()
        _connection_pool = None
        logger.info("Connection pool closed")


def execute_query(query: str, params: Optional[Tuple] = None, fetch_one: bool = False) -> List[Dict]:
    """
    Execute a SELECT query and return results as list of dictionaries
    
    Args:
        query: SQL query string
        params: Query parameters (optional)
        fetch_one: If True, return only first result
        
    Returns:
        List of dictionaries (or single dict if fetch_one=True)
    """
    max_retries = 3
    last_exception = None
    
    for attempt in range(max_retries):
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor(cursor_factory=extras.RealDictCursor)
            
            cursor.execute(query, params)
            
            if fetch_one:
                result = cursor.fetchone()
                return dict(result) if result else None
            else:
                results = cursor.fetchall()
                return [dict(row) for row in results]
            
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            last_exception = e
            error_msg = str(e).lower()
            
            # Check if it's a connection issue
            if 'ssl' in error_msg or 'connection' in error_msg or 'closed' in error_msg:
                logger.warning(f"Connection lost (attempt {attempt + 1}/{max_retries}): {e}")
                
                # Close the bad connection
                if conn:
                    try:
                        conn.close()
                    except:
                        pass
                
                # If not last attempt, wait and retry
                if attempt < max_retries - 1:
                    time.sleep(0.5 * (attempt + 1))  # Exponential backoff
                    continue
            
            # If not a connection issue or last attempt, raise
            logger.error(f"Query execution failed: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
            
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
        finally:
            if conn:
                return_connection(conn)
    
    # If we exhausted all retries
    if last_exception:
        logger.error(f"Query failed after {max_retries} attempts")
        raise last_exception


def execute_update(query: str, params: Optional[Tuple] = None, return_id: bool = False) -> Any:
    """
    Execute an INSERT, UPDATE, or DELETE query
    
    Args:
        query: SQL query string
        params: Query parameters (optional)
        return_id: If True, return the ID of inserted/updated row
        
    Returns:
        Number of affected rows, or inserted ID if return_id=True
    """
    max_retries = 3
    last_exception = None
    
    for attempt in range(max_retries):
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute(query, params)
            conn.commit()
            
            if return_id:
                # For INSERT with RETURNING clause
                result = cursor.fetchone()
                return result[0] if result else None
            else:
                return cursor.rowcount
            
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            last_exception = e
            error_msg = str(e).lower()
            
            # Rollback on any error
            if conn:
                try:
                    conn.rollback()
                except:
                    pass
            
            # Check if it's a connection issue
            if 'ssl' in error_msg or 'connection' in error_msg or 'closed' in error_msg:
                logger.warning(f"Connection lost (attempt {attempt + 1}/{max_retries}): {e}")
                
                # Close the bad connection
                if conn:
                    try:
                        conn.close()
                    except:
                        pass
                
                # If not last attempt, wait and retry
                if attempt < max_retries - 1:
                    time.sleep(0.5 * (attempt + 1))  # Exponential backoff
                    continue
            
            # If not a connection issue or last attempt, raise
            logger.error(f"Update execution failed: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
            
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Update execution failed: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
        finally:
            if conn:
                return_connection(conn)
    
    # If we exhausted all retries
    if last_exception:
        logger.error(f"Update failed after {max_retries} attempts")
        raise last_exception


def execute_transaction(queries: List[Tuple[str, Optional[Tuple]]]) -> bool:
    """
    Execute multiple queries in a transaction
    All queries succeed or all fail (atomic)
    
    Args:
        queries: List of (query, params) tuples
        
    Returns:
        True if transaction succeeded
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        for query, params in queries:
            cursor.execute(query, params)
        
        conn.commit()
        logger.info(f"Transaction completed successfully ({len(queries)} queries)")
        return True
        
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Transaction failed: {e}")
        raise
    finally:
        if conn:
            return_connection(conn)


def execute_with_retry(func, max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Execute a database function with exponential backoff retry
    
    Args:
        func: Function to execute
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay after each retry
        
    Returns:
        Result of the function
    """
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            return func()
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = delay * (backoff ** attempt)
                logger.warning(f"Database operation failed (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"Database operation failed after {max_retries} attempts")
    
    raise last_exception


def test_connection() -> bool:
    """
    Test database connection
    
    Returns:
        True if connection successful
    """
    try:
        result = execute_query("SELECT 1 as test", fetch_one=True)
        return result and result.get('test') == 1
    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        return False


def get_table_list() -> List[str]:
    """
    Get list of all tables in the database
    
    Returns:
        List of table names
    """
    query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        ORDER BY table_name
    """
    results = execute_query(query)
    return [row['table_name'] for row in results]


def table_exists(table_name: str) -> bool:
    """
    Check if a table exists
    
    Args:
        table_name: Name of the table
        
    Returns:
        True if table exists
    """
    query = """
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = %s
        )
    """
    result = execute_query(query, (table_name,), fetch_one=True)
    return result.get('exists', False) if result else False


# Cleanup function for graceful shutdown
def cleanup():
    """Clean up database connections on shutdown"""
    close_pool()


if __name__ == '__main__':
    # Test the database connection
    print("Testing database connection...")
    
    try:
        # Initialize pool
        initialize_pool()
        
        # Test connection
        if test_connection():
            print("✓ Database connection successful!")
            
            # Show tables
            tables = get_table_list()
            print(f"\nDatabase tables ({len(tables)}):")
            for table in tables:
                print(f"  - {table}")
        else:
            print("✗ Database connection failed!")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        cleanup()
