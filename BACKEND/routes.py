"""
routes.py — URL route registration.
Imports controller functions and attaches them to URL paths.
"""
from flask import redirect, url_for

import controllers


def register_routes(app):
    """Attach all URL rules to *app*."""

    @app.route("/")
    def index():
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        return controllers.login_controller()

    @app.route("/dashboard")
    def dashboard():
        return controllers.dashboard_controller()

    @app.route("/deposit", methods=["GET", "POST"])
    def deposit():
        return controllers.deposit_controller()

    @app.route("/withdraw", methods=["GET", "POST"])
    def withdraw():
        return controllers.withdraw_controller()

    @app.route("/logout")
    def logout():
        return controllers.logout_controller()
