"""
database.py — single point of SQLite access.
No business logic, no Flask imports.
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "banking.db")


def _get_connection():
    """Open and return a connection with dict-like row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_one(sql: str, params: tuple = ()):
    """Execute a SELECT and return a single row as a dict-like object, or None."""
    conn = _get_connection()
    try:
        row = conn.execute(sql, params).fetchone()
        return row
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple = ()):
    """Execute a SELECT and return all rows as a list of dict-like objects."""
    conn = _get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
        return rows
    finally:
        conn.close()


def execute_write(sql: str, params: tuple = ()):
    """Execute an INSERT or UPDATE, commit, and return lastrowid or rowcount."""
    conn = _get_connection()
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    finally:
        conn.close()
