"""
test_routes.py — integration tests via Flask test client.
Uses the 'client' fixture from conftest.py.
"""
import pytest


# ---------------------------------------------------------------------------
# Login / Logout
# ---------------------------------------------------------------------------

def test_get_login_returns_200(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"Customer Login" in resp.data


def test_post_login_valid_credentials_redirects(client):
    resp = client.post(
        "/login",
        data={"username": "testuser", "password": "testpass"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_post_login_invalid_password_stays_on_login(client):
    resp = client.post(
        "/login",
        data={"username": "testuser", "password": "badpass"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Invalid username or password" in resp.data


def test_post_login_empty_username(client):
    resp = client.post(
        "/login",
        data={"username": "", "password": "testpass"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Please enter your username" in resp.data


def test_post_login_empty_password(client):
    resp = client.post(
        "/login",
        data={"username": "testuser", "password": ""},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Please enter your password" in resp.data


def test_root_redirects_to_login(client):
    resp = client.get("/")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_logout_clears_session(client):
    # Log in first
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.get("/logout", follow_redirects=False)
    assert resp.status_code == 302
    # After logout, dashboard should redirect to login
    resp2 = client.get("/dashboard", follow_redirects=False)
    assert resp2.status_code == 302
    assert "/login" in resp2.headers["Location"]


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def test_dashboard_without_session_redirects(client):
    resp = client.get("/dashboard", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_dashboard_with_session_shows_balance(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"500" in resp.data
    assert b"Test User" in resp.data


# ---------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------

def test_deposit_without_session_redirects(client):
    resp = client.get("/deposit", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_deposit_valid_amount_redirects_to_dashboard(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/deposit", data={"amount": "100"}, follow_redirects=False)
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_deposit_zero_amount_shows_error(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/deposit", data={"amount": "0"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"greater than zero" in resp.data


def test_deposit_negative_amount_shows_error(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/deposit", data={"amount": "-50"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"greater than zero" in resp.data


def test_deposit_non_numeric_shows_error(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/deposit", data={"amount": "abc"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"must be a number" in resp.data


def test_deposit_updates_balance(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    client.post("/deposit", data={"amount": "250"})
    resp = client.get("/dashboard")
    assert b"750" in resp.data


# ---------------------------------------------------------------------------
# Withdrawal
# ---------------------------------------------------------------------------

def test_withdraw_without_session_redirects(client):
    resp = client.get("/withdraw", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_withdraw_valid_amount_redirects_to_dashboard(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/withdraw", data={"amount": "100"}, follow_redirects=False)
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_withdraw_insufficient_funds_shows_error(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/withdraw", data={"amount": "9999"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Insufficient funds" in resp.data


def test_withdraw_zero_amount_shows_error(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    resp = client.post("/withdraw", data={"amount": "0"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"greater than zero" in resp.data


def test_withdraw_updates_balance(client):
    client.post("/login", data={"username": "testuser", "password": "testpass"})
    client.post("/withdraw", data={"amount": "200"})
    resp = client.get("/dashboard")
    assert b"300" in resp.data
