# db.py
import os
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
from dotenv import load_dotenv
import hierarchical_config  # noqa: F401

# Load environment variables from .env file
load_dotenv()


def _env_pg_first(pg_key: str, db_key: str, default: str | None = None) -> str | None:
    """Read PG_<VAR> first, falling back to DB_<VAR>, then default."""
    pg_val = os.getenv(pg_key)
    if pg_val is not None and pg_val != "":
        return pg_val
    db_val = os.getenv(db_key)
    if db_val is not None and db_val != "":
        return db_val
    return default


def get_connection():
    """Establish and return a new database connection using environment variables."""
    return psycopg2.connect(
        host=_env_pg_first("PG_HOST", "DB_HOST", "localhost"),
        database=_env_pg_first("PG_DATABASE", "DB_NAME"),
        user=_env_pg_first("PG_USER", "DB_USER"),
        password=_env_pg_first("PG_PASSWORD", "DB_PASSWORD"),
        port=_env_pg_first("PG_PORT", "DB_PORT", "5432"),
    )


def execute_query(query, params=None):
    """
    Execute a SELECT query and return results as a list of dictionaries.
    Using RealDictCursor makes rows easy to work with (e.g., row['column_name']).
    """
    conn = get_connection()
    try:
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
        conn.rollback()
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
            placeholders = ", ".join(["%s"] * len(params)) if params else ""
            query = f"SELECT * FROM {func_name}({placeholders});"
            cursor.execute(query, params or ())
            return cursor.fetchall()
    except Exception as e:
        print(f"Stored function error: {e}")
        raise
    finally:
        conn.close()


def call_procedure(proc_name, params=None):
    """
    Call a PostgreSQL stored procedure (CALL ...) and commit the transaction.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            placeholders = ", ".join(["%s"] * len(params)) if params else ""
            query = f"CALL {proc_name}({placeholders});"
            cursor.execute(query, params or ())
            conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Stored procedure error: {e}")
        raise
    finally:
        conn.close()


def execute_batch(query, rows, page_size=500, template=None):
    """
    Execute a multi-row insert/upsert using psycopg2.extras.execute_values
    and return the number of affected rows.
    """
    if not rows:
        return 0
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            execute_values(cursor, query, rows, template=template, page_size=page_size)
            affected = cursor.rowcount
            conn.commit()
            return affected
    except Exception as e:
        conn.rollback()
        print(f"Batch execution error: {e}")
        raise
    finally:
        conn.close()