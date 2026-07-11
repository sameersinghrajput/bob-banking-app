"""
controllers.py - Flask-aware request handlers.
Reads form data, manages sessions, delegates to services, renders templates.
"""
from decimal import Decimal, InvalidOperation

from flask import (
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import services

MAX_DEPOSIT = 1_000_000.00


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _require_login():
    """Return a redirect if no session, else None."""
    if "customer_id" not in session:
        return redirect(url_for("login"))
    return None


def _parse_amount(raw: str):
    """
    Return (Decimal amount, None) or (None, error_message).
    """
    if not raw or not raw.strip():
        return None, "Please enter an amount."
    try:
        amount = Decimal(raw.strip())
    except InvalidOperation:
        return None, "Amount must be a number."
    return amount, None


# ---------------------------------------------------------------------------
# Login / Logout
# ---------------------------------------------------------------------------

def login_controller():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            flash("Please enter your username.", "error")
            return render_template("login.html")
        if not password:
            flash("Please enter your password.", "error")
            return render_template("login.html")

        customer_id, customer_name = services.authenticate(username, password)
        if customer_id is None:
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        session.permanent = False
        session["customer_id"]   = customer_id
        session["customer_name"] = customer_name
        return redirect(url_for("dashboard"))

    # GET
    return render_template("login.html")


def logout_controller():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def dashboard_controller():
    guard = _require_login()
    if guard:
        return guard

    balance = services.get_balance(session["customer_id"])
    if balance is None:
        flash("No account found for this customer.", "error")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        customer_name=session["customer_name"],
        balance=balance,
    )


# ---------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------

def deposit_controller():
    guard = _require_login()
    if guard:
        return guard

    if request.method == "POST":
        raw = request.form.get("amount", "")
        amount, err = _parse_amount(raw)

        if err:
            flash(err, "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("deposit.html", balance=balance)

        if amount <= 0:
            flash("Deposit amount must be greater than zero.", "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("deposit.html", balance=balance)

        if float(amount) > MAX_DEPOSIT:
            flash("Amount exceeds the maximum allowed deposit.", "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("deposit.html", balance=balance)

        new_balance = services.deposit(session["customer_id"], float(amount))
        flash(f"Deposit successful! New balance: ${new_balance:,.2f}", "success")
        return redirect(url_for("dashboard"))

    # GET
    balance = services.get_balance(session["customer_id"])
    return render_template("deposit.html", balance=balance)


# ---------------------------------------------------------------------------
# Withdrawal
# ---------------------------------------------------------------------------

def withdraw_controller():
    guard = _require_login()
    if guard:
        return guard

    if request.method == "POST":
        raw = request.form.get("amount", "")

        # Validation check 1: amount field must not be empty
        if not raw or not raw.strip():
            flash("Amount is required", "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("withdraw.html", balance=balance)

        # Validation check 2: amount must be a positive number
        try:
            amount = float(raw.strip())
        except ValueError:
            flash("Amount must be greater than zero", "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("withdraw.html", balance=balance)
        if amount <= 0:
            flash("Amount must be greater than zero", "error")
            balance = services.get_balance(session["customer_id"])
            return render_template("withdraw.html", balance=balance)

        # Validation check 3: amount must not exceed current balance
        balance = services.get_balance(session["customer_id"])
        if amount > balance:
            flash("Insufficient funds", "error")
            return render_template("withdraw.html", balance=balance)

        new_balance, ok = services.withdraw(session["customer_id"], amount)
        if not ok:
            flash(
                f"Insufficient funds. Your current balance is ${new_balance:,.2f}.",
                "error",
            )
            return render_template("withdraw.html", balance=new_balance)

        flash(f"Withdrawal successful! New balance: ${new_balance:,.2f}", "success")
        return redirect(url_for("dashboard"))

    # GET
    balance = services.get_balance(session["customer_id"])
    return render_template("withdraw.html", balance=balance)