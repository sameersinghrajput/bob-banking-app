"""
conftest.py — shared pytest fixtures.

Sets up an in-memory SQLite database so tests never touch banking.db.
Monkey-patches the database module's DB_PATH and the live connection so all
services and controllers use the test DB automatically.
"""
import os
import sys
import sqlite3
import pytest

# Make BACKEND/ importable regardless of where pytest is invoked from.
# __file__ is  BACKEND/tests/conftest.py  →  .. is  BACKEND/
BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.abspath(BACKEND_DIR))

from werkzeug.security import generate_password_hash
import database  # noqa: E402 — must come after sys.path patch


# ---------------------------------------------------------------------------
# In-memory DB fixture
# ---------------------------------------------------------------------------

@pytest.fixture()
def test_db(monkeypatch, tmp_path):
    """
    Create a fresh temporary SQLite DB for each test.
    Monkey-patch database.DB_PATH so every module uses it.
    """
    db_file = str(tmp_path / "test_banking.db")
    monkeypatch.setattr(database, "DB_PATH", db_file)

    conn = sqlite3.connect(db_file)
    conn.executescript("""
        CREATE TABLE customers (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL
        );
        CREATE TABLE accounts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL UNIQUE,
            balance     REAL    NOT NULL DEFAULT 0.0,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        );
    """)

    # Insert one demo customer
    hashed = generate_password_hash("testpass")
    conn.execute(
        "INSERT INTO customers (name, username, password) VALUES (?, ?, ?)",
        ("Test User", "testuser", hashed),
    )
    conn.execute(
        "INSERT INTO accounts (customer_id, balance) VALUES (1, 500.00)"
    )
    conn.commit()
    conn.close()

    yield db_file


# ---------------------------------------------------------------------------
# Flask test client fixture
# ---------------------------------------------------------------------------

@pytest.fixture()
def client(test_db):
    """Return a Flask test client wired to the test DB."""
    import app as flask_app  # noqa: F401

    flask_app.app.config["TESTING"] = True
    flask_app.app.config["WTF_CSRF_ENABLED"] = False
    flask_app.app.config["SECRET_KEY"] = "test-secret"

    with flask_app.app.test_client() as c:
        yield c
