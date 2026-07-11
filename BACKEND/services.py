"""
services.py — pure business logic.
No Flask imports, no HTTP concerns.
"""
from werkzeug.security import check_password_hash

import database


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def authenticate(username: str, password: str):
    """
    Returns (customer_id, customer_name) on success,
    or (None, None) on failure.
    """
    row = database.fetch_one(
        "SELECT id, name, password FROM customers WHERE username = ?",
        (username,),
    )
    if row is None:
        return None, None
    if not check_password_hash(row["password"], password):
        return None, None
    return row["id"], row["name"]


# ---------------------------------------------------------------------------
# Balance
# ---------------------------------------------------------------------------

def get_balance(customer_id: int):
    """Return the current balance for the given customer, or None if not found."""
    row = database.fetch_one(
        "SELECT balance FROM accounts WHERE customer_id = ?",
        (customer_id,),
    )
    if row is None:
        return None
    return row["balance"]


# ---------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------

def deposit(customer_id: int, amount: float):
    """
    Add *amount* to the customer's balance.
    Returns the new balance.
    Assumes amount > 0 (validated by the controller).
    """
    current = get_balance(customer_id)
    new_balance = round(current + amount, 2)
    database.execute_write(
        "UPDATE accounts SET balance = ? WHERE customer_id = ?",
        (new_balance, customer_id),
    )
    return new_balance


# ---------------------------------------------------------------------------
# Withdrawal
# ---------------------------------------------------------------------------

def withdraw(customer_id: int, amount: float):
    """
    Subtract *amount* from the customer's balance.
    Returns (new_balance, True) on success.
    Returns (current_balance, False) when funds are insufficient.
    Assumes amount > 0 (validated by the controller).
    """
    current = get_balance(customer_id)
    if current < amount:
        return current, False
    new_balance = round(current - amount, 2)
    database.execute_write(
        "UPDATE accounts SET balance = ? WHERE customer_id = ?",
        (new_balance, customer_id),
    )
    return new_balance, True
