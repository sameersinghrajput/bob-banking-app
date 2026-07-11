"""
seed.py — creates tables and inserts demo customers.
Run once: python seed.py
Re-running is safe (INSERT OR IGNORE / CREATE TABLE IF NOT EXISTS).
"""
import sqlite3
import os

from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "banking.db")

DEMO_CUSTOMERS = [
    {"name": "Alice Johnson", "username": "alice",   "password": "alice123",   "balance": 1000.00},
    {"name": "Bob Smith",     "username": "bob",     "password": "bob123",     "balance": 2500.00},
    {"name": "Carol White",   "username": "carol",   "password": "carol123",   "balance": 750.50},
]


def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # --- Create tables ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL UNIQUE,
            balance     REAL    NOT NULL DEFAULT 0.0,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    conn.commit()

    # --- Insert demo customers (skip if username already exists) ---
    for c in DEMO_CUSTOMERS:
        hashed = generate_password_hash(c["password"])
        cur.execute(
            "INSERT OR IGNORE INTO customers (name, username, password) VALUES (?, ?, ?)",
            (c["name"], c["username"], hashed),
        )
        conn.commit()

        # Fetch the customer id (whether just inserted or already existing)
        row = cur.execute(
            "SELECT id FROM customers WHERE username = ?", (c["username"],)
        ).fetchone()
        customer_id = row[0]

        cur.execute(
            "INSERT OR IGNORE INTO accounts (customer_id, balance) VALUES (?, ?)",
            (customer_id, c["balance"]),
        )

    conn.commit()
    conn.close()
    print("Database seeded successfully.")
    print("Demo credentials:")
    for c in DEMO_CUSTOMERS:
        print(f"  username={c['username']}  password={c['password']}")


if __name__ == "__main__":
    seed()
