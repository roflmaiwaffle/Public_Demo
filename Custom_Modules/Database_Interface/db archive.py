# db.py
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import hierarchical_config  # noqa: F401

# Load environment variables from .env file
load_dotenv()

def get_connection():
    """Establish and return a new database connection using environment variables."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )

def execute_query(query, params=None):
    """
    Execute a SELECT query and return results as a list of dictionaries.
    Using RealDictCursor makes rows easy to work with (e.g., row['column_name']).
    """
    conn = get_connection()
    try:
        # Context managers ensure the cursor closes automatically
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()
    except Exception as e:
        print(f"Database query error: {e}")
        raise
    finally:
        conn.close()

def execute_non_query(query, params=None):
    """
    Execute an INSERT, UPDATE, or DELETE query and commit the transaction.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params or ())
            conn.commit()
    except Exception as e:
        conn.rollback() # Roll back changes if an error occurs
        print(f"Database write error: {e}")
        raise
    finally:
        conn.close()

def call_function(func_name, params=None):
    """
    Call a PostgreSQL function (which returns a set or value) and fetch results.
    """
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # Constructing a dynamic call for a function returning rows
            placeholders = ", ".join(["%s"] * len(params)) if params else ""
            query = f"SELECT * FROM {func_name}({placeholders});"
            cursor.execute(query, params or ())
            return cursor.fetchall()
    except Exception as e:
        print(f"Stored function error: {e}")
        raise
    finally:
        conn.close()