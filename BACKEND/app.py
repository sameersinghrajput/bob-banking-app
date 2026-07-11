"""
app.py — Flask application entry point.
Creates the Flask instance, wires routes, and starts the dev server.
"""
import os

from flask import Flask, render_template

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BACKEND_DIR  = os.path.dirname(__file__)
ROOT_DIR     = os.path.dirname(BACKEND_DIR)
TEMPLATE_DIR = os.path.join(ROOT_DIR, "FRONTEND", "templates")
STATIC_DIR   = os.path.join(ROOT_DIR, "FRONTEND", "static")

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
)

app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY", "dev-secret-change-in-production-42x!"
)

# ---------------------------------------------------------------------------
# Register routes
# ---------------------------------------------------------------------------
import routes  # noqa: E402 — import after app is created to avoid circular deps

routes.register_routes(app)

# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Something went wrong."), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
