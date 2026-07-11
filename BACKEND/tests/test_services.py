"""
test_services.py — unit tests for services.py.
All tests use the in-memory test DB provided by conftest.
"""
import pytest


def test_authenticate_valid(test_db):
    import services
    cid, name = services.authenticate("testuser", "testpass")
    assert cid == 1
    assert name == "Test User"


def test_authenticate_wrong_password(test_db):
    import services
    cid, name = services.authenticate("testuser", "wrongpass")
    assert cid is None
    assert name is None


def test_authenticate_unknown_username(test_db):
    import services
    cid, name = services.authenticate("nobody", "testpass")
    assert cid is None
    assert name is None


def test_get_balance(test_db):
    import services
    balance = services.get_balance(1)
    assert balance == pytest.approx(500.00)


def test_get_balance_no_account(test_db):
    import services
    balance = services.get_balance(9999)
    assert balance is None


def test_deposit(test_db):
    import services
    new_balance = services.deposit(1, 200.00)
    assert new_balance == pytest.approx(700.00)
    # Persisted
    assert services.get_balance(1) == pytest.approx(700.00)


def test_withdraw_success(test_db):
    import services
    new_balance, ok = services.withdraw(1, 200.00)
    assert ok is True
    assert new_balance == pytest.approx(300.00)
    assert services.get_balance(1) == pytest.approx(300.00)


def test_withdraw_insufficient_funds(test_db):
    import services
    current_balance, ok = services.withdraw(1, 1000.00)
    assert ok is False
    # Balance unchanged
    assert current_balance == pytest.approx(500.00)
    assert services.get_balance(1) == pytest.approx(500.00)


def test_withdraw_exact_balance(test_db):
    import services
    new_balance, ok = services.withdraw(1, 500.00)
    assert ok is True
    assert new_balance == pytest.approx(0.00)
