# Banking Web Application — Step-by-Step Implementation Guide

> **Document Type:** Implementation instructions (plain English logic — no source code)  
> **Companion:** [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md)  
> **Stack:** Python 3.11 · Flask · SQLite · Bootstrap · HTML (Jinja2 templates)

---

## Table of Contents

1. [Environment Setup](#1-environment-setup)
2. [Backend Implementation](#2-backend-implementation)
3. [Frontend Implementation](#3-frontend-implementation)
4. [Integration Steps](#4-integration-steps)
5. [Validation Rules](#5-validation-rules)
6. [Testing](#6-testing)
7. [Deployment](#7-deployment)

---

## 1. Environment Setup

### 1.1 Prerequisites

Confirm that Python 3.11 (or later) and `pip` are installed on the machine.  
Open a terminal and verify both are accessible before doing anything else.  
Git should also be available if the project will be version-controlled.

### 1.2 Create the Project Folder Structure

Create two top-level folders in the workspace root: `FRONTEND` and `BACKEND`.  
Inside `FRONTEND`, create a `templates` sub-folder and a `static/css` sub-folder.  
Inside `BACKEND`, all Python files will live at the root of that folder.  
The `BACKEND` folder will also hold the SQLite database file once it is generated.

### 1.3 Create and Activate a Virtual Environment

Inside the `BACKEND` folder, create a Python virtual environment.  
A virtual environment isolates the project's dependencies from the system Python installation, which prevents version conflicts.  
Once created, activate the environment — on Windows this means running the activation script in `Scripts/`, on macOS/Linux it is in `bin/`.  
All subsequent `pip install` commands must be run while the virtual environment is active.

### 1.4 Create the Requirements File

Create a `requirements.txt` file inside `BACKEND`.  
List the two direct dependencies:

- `Flask` — the web framework that handles routing, templating, and session management.
- `Werkzeug` — ships with Flask but pin it explicitly; its `generate_password_hash` and `check_password_hash` utilities are used for credential security.

Optionally include `pytest` if the test suite will be run from the same environment.

### 1.5 Install Dependencies

Run `pip install -r requirements.txt` from within the active virtual environment.  
Confirm that Flask is importable after installation by running a quick one-liner Python check.

### 1.6 Verify Flask Setup

Create a temporary bare-minimum Flask app in `BACKEND/app.py` with a single route that returns "Hello".  
Run the file and visit `http://127.0.0.1:5000` in a browser to confirm Flask is serving correctly.  
Remove or replace that placeholder route once confirmed — it is only a smoke test.

---

## 2. Backend Implementation

### 2.1 Database Module — `database.py`

This module is the single point of contact between the Python application and the SQLite file.  
It must never contain business logic — its only job is opening connections and executing SQL.

**How to build it:**

- Write a helper function that opens a connection to `BACKEND/banking.db` and returns the connection object.  
  Use SQLite's `row_factory` setting so that query results come back as dictionary-like objects (accessible by column name) rather than plain tuples.
- Write a function that takes a SQL `SELECT` statement and optional parameters, executes it, and returns one row or all rows as needed.
- Write a separate function that takes a SQL `INSERT` or `UPDATE` statement and optional parameters, executes it, commits the transaction, and returns the row ID or affected row count.
- Close every connection after use; do not leave connections open across requests.
- This module knows nothing about Flask, sessions, or HTTP — it is pure database access.

### 2.2 Database Seeding — `seed.py`

This script creates the two database tables and inserts a small set of demo customers.  
It is run once manually before the first application start.

**Two tables to create:**

- A `customers` table that stores a unique customer ID, a human-readable full name, a username used for login, and a hashed password.
- An `accounts` table that stores a unique account ID, a foreign key pointing to the customer, and the current balance as a decimal number.

**Seeding logic:**

- Check whether the tables already exist before creating them (use `CREATE TABLE IF NOT EXISTS`).
- For each demo customer, generate their password hash using Werkzeug's `generate_password_hash` function — never store a plain-text password.
- Insert two or three demo customers with realistic names and starting balances (e.g. 1 000.00, 2 500.00).
- Print a confirmation message when seeding completes successfully.
- Running this script a second time should not create duplicate rows — use a check or `INSERT OR IGNORE`.

### 2.3 Services Module — `services.py`

This module contains all business logic. It calls `database.py` but knows nothing about Flask request objects or HTTP responses.

**Authentication service:**

- Write a function that accepts a username and a plain-text password.
- Use the database module to look up the customer row by username.
- If no customer is found with that username, return a failure result immediately.
- If a customer is found, use Werkzeug's `check_password_hash` to compare the submitted password against the stored hash.
- Return the customer's ID and name on success, or a clear failure indicator on mismatch.

**Balance service:**

- Write a function that accepts a customer ID.
- Use the database module to fetch the account row linked to that customer ID.
- Return the balance value.

**Deposit service:**

- Write a function that accepts a customer ID and an amount.
- Fetch the current balance from the database.
- Add the deposit amount to the current balance.
- Update the accounts row with the new balance using an `UPDATE` query.
- Return the updated balance.

**Withdrawal service:**

- Write a function that accepts a customer ID and an amount.
- Fetch the current balance.
- Check whether the current balance is greater than or equal to the requested amount — if not, return a clear insufficient-funds indicator without touching the database.
- If funds are sufficient, subtract the amount from the balance and update the accounts row.
- Return the updated balance.

### 2.4 Controllers Module — `controllers.py`

Controllers sit between routes and services. They handle Flask-specific concerns: reading request form data, managing the session, building the context dictionary for templates, and issuing redirects or flash messages.

**Login controller:**

- On a GET request, simply render the login template.
- On a POST request, read the username and password from the submitted form data.
- Call the authentication service with those values.
- If authentication succeeds, store the returned customer ID in the Flask session and redirect to the dashboard.
- If authentication fails, add a flash message with a generic error (do not reveal whether the username or password was wrong) and re-render the login template.

**Dashboard controller:**

- Check that a customer ID exists in the Flask session. If not, redirect to login.
- Call the balance service with the customer ID from the session.
- Pass the balance and the customer's name to the dashboard template and render it.

**Deposit controller:**

- On a GET request, check session then render the deposit form template.
- On a POST request, read the amount from the form.
- Run the amount through validation (see Section 5).
- If valid, call the deposit service.
- Add a flash message confirming the deposit and the new balance.
- Redirect to the dashboard.
- If invalid, re-render the deposit form with an error message.

**Withdrawal controller:**

- On a GET request, check session then render the withdrawal form template.
- On a POST request, read the amount from the form and validate it.
- Call the withdrawal service.
- If the service returns an insufficient-funds result, add a flash message saying so and re-render the form.
- On success, flash the new balance and redirect to the dashboard.

**Logout controller:**

- Clear all data from the Flask session using `session.clear()`.
- Add an optional flash message ("You have been logged out").
- Redirect to the login page.

### 2.5 Routes Module — `routes.py`

Routes declare which URL paths map to which controller functions and which HTTP methods are accepted.

| URL Path | Methods | Controller Function |
|---|---|---|
| `/` | GET | Redirect to `/login` |
| `/login` | GET, POST | Login controller |
| `/dashboard` | GET | Dashboard controller |
| `/deposit` | GET, POST | Deposit controller |
| `/withdraw` | GET, POST | Withdrawal controller |
| `/logout` | GET | Logout controller |

Register all routes on the Flask application object, either via decorators or by using a Blueprint for grouping.

### 2.6 Application Entry Point — `app.py`

This file creates the Flask application instance and wires everything together.

**Steps to implement:**

- Import Flask and create the application instance.
- Set a strong, random `SECRET_KEY` on the app config — this key signs the session cookie and must be kept secret. For local development a hard-coded string is acceptable; for production use an environment variable.
- Tell Flask where to find templates by pointing `template_folder` to `FRONTEND/templates`. Because the templates folder is outside the `BACKEND` folder, the path must use a relative or absolute reference from `BACKEND/app.py`.
- Tell Flask where to find static files by pointing `static_folder` to `FRONTEND/static`.
- Import and register the routes.
- Add a block at the bottom so the development server starts when the file is run directly (`if __name__ == "__main__"`).

### 2.7 Session Management

Flask sessions work by storing a signed cookie in the browser. The server reads the cookie on every request to identify the logged-in customer.

**Key principles:**

- After a successful login, write `session['customer_id']` and `session['customer_name']` before redirecting.
- On every protected route, check `'customer_id' in session` at the very start of the controller. If absent, redirect to `/login`.
- On logout, call `session.clear()` to remove all stored values.
- Set `session.permanent = False` so the session expires when the browser is closed (a good default for a banking app).
- Never store the password or any sensitive credential in the session.

### 2.8 Error Handling

For this scope, error handling focuses on user-facing errors rather than system crashes.

**Approach:**

- Use Flask's `flash()` function to pass one-time messages to templates. Messages have a category (`"success"` or `"error"`) that the template uses to colour the alert.
- Wrap all form-processing logic in conditional branches (valid/invalid) rather than try/except, since the inputs are predictable.
- Register a custom 404 handler that renders a simple "Page not found" message rather than showing Flask's default debug output.
- Register a custom 500 handler for unexpected server errors — render a plain "Something went wrong" page.

---

## 3. Frontend Implementation

All HTML pages are Jinja2 templates. Flask renders them on the server and sends the fully-formed HTML to the browser. Bootstrap is loaded from a CDN link in the base template.

### 3.1 Base Layout Template — `base.html`

Create a single `base.html` that all other templates extend. This avoids repeating the Bootstrap CDN link, navigation bar, and flash-message block on every page.

**What it must contain:**

- A standard HTML5 `<!DOCTYPE html>` declaration, `<head>`, and `<body>`.
- The Bootstrap CSS CDN link inside `<head>`.
- A top navigation bar (Bootstrap `navbar`) with the application name.  
  Show navigation links (Dashboard, Deposit, Withdraw, Logout) only when a session is active — use a Jinja2 `if` block that checks for the session variable.
- A flash-message block beneath the navbar. Loop over all flashed messages and render each as a Bootstrap alert, using the message category (`"success"` → `alert-success`, `"error"` → `alert-danger`).
- A main content block (`{% block content %}{% endblock %}`) where each child template injects its unique content.

### 3.2 Login Page — `login.html`

This is the only page accessible without a session.

**Layout and behaviour:**

- Extend `base.html`.
- Centre a Bootstrap `card` component vertically and horizontally on the page.
- The card header displays "Customer Login".
- The card body contains a form with two fields: Username (text input) and Password (password input), plus a "Login" submit button.
- The form's `action` attribute points to `/login` and uses `method="POST"`.
- Do not include a "Remember me" checkbox or any registration link — they are out of scope.
- Flash messages from a failed login attempt appear above the card via the base template block.

### 3.3 Dashboard Page — `dashboard.html`

This is the landing page after a successful login.

**Layout and behaviour:**

- Extend `base.html`.
- Display a welcome heading that includes the customer's name (injected from the controller as a Jinja2 variable).
- Show the current account balance in a prominent Bootstrap card or well, formatted as currency (e.g. `$1,234.56`).
- Provide three Bootstrap buttons or links: "Deposit", "Withdraw", and "Logout".
- Flash messages (e.g. after returning from a transaction) appear at the top via the base template.

### 3.4 Deposit Form Page — `deposit.html`

**Layout and behaviour:**

- Extend `base.html`.
- Display the current balance at the top of the page so the customer knows their starting position.
- A form with a single numeric input labelled "Amount to Deposit" and a "Deposit" submit button.
- The form posts to `/deposit`.
- A "Back to Dashboard" link allows cancellation without submitting.
- Error messages (e.g. "Amount must be greater than zero") appear as flash messages.

### 3.5 Withdraw Form Page — `withdraw.html`

**Layout and behaviour:**

- Extend `base.html`.
- Display the current balance prominently so the customer can see what is available.
- A form with a single numeric input labelled "Amount to Withdraw" and a "Withdraw" submit button.
- The form posts to `/withdraw`.
- A "Back to Dashboard" link for cancellation.
- The "Insufficient funds" error appears as a flash message above the form if the request fails.

### 3.6 Bootstrap Layout Principles

Across all pages, apply these conventions consistently:

- Use the Bootstrap `container` class to constrain content width on large screens.
- Use Bootstrap `form-control` on all inputs and `btn btn-primary` (or contextually coloured variants) on submit buttons.
- Use Bootstrap `mt-*` / `mb-*` spacing utilities to create visual breathing room between sections.
- Ensure all pages are readable on a mobile-width viewport by using Bootstrap's responsive grid.

---

## 4. Integration Steps

### 4.1 Connect Flask to the Frontend Templates

Flask must be told where the templates and static files live, because they are in `FRONTEND/` which is outside the `BACKEND/` folder where the app runs.

**Steps:**

- When creating the Flask app instance, explicitly pass the path to `FRONTEND/templates` as the `template_folder` argument. Construct this path using Python's `os.path` module relative to `app.py`'s location so it works regardless of the working directory.
- Pass the path to `FRONTEND/static` as the `static_folder` argument in the same call.
- Verify by rendering a template from a route — if Flask raises a `TemplateNotFound` error, the `template_folder` path is incorrect.

### 4.2 Connect Flask to SQLite

Flask does not manage the database connection lifecycle automatically — the application code must open and close connections at the right time.

**Steps:**

- `database.py` opens a new connection each time a query function is called and closes it before returning. This is the simplest correct approach for a low-concurrency local app.
- The path to `banking.db` must be constructed relative to the `BACKEND/` folder using `os.path` so it is always found correctly.
- Seed the database before starting the app for the first time by running `python seed.py` from within `BACKEND/` with the virtual environment active.
- After seeding, start the Flask app and navigate to `/login` — the demo credentials should work immediately.

### 4.3 Wire Routes to Controllers

- Import each controller function in `routes.py`.
- Attach each function to its URL path and accepted HTTP methods.
- Import the routes module in `app.py` and call the registration function (or, if using Blueprints, register the blueprint on the app instance).

### 4.4 Wire Session Values Across the Request Cycle

- After login, the controller writes to `session` before redirecting.
- The dashboard controller reads `session['customer_id']` to fetch the balance.
- The deposit and withdrawal controllers read `session['customer_id']` to know which account to update.
- The base template reads `session['customer_name']` to display the logged-in customer's name in the navbar.
- Flask automatically makes the `session` object available inside Jinja2 templates.

---

## 5. Validation Rules

All validation is performed in the controller, before calling the service layer. Failed validation must result in an error message being shown — never silently ignored.

### 5.1 Login Validation

| Field | Rule | Error Message |
|---|---|---|
| Username | Must not be empty | "Please enter your username." |
| Password | Must not be empty | "Please enter your password." |
| Credential match | Username and password must match a database record | "Invalid username or password." (generic — do not reveal which field is wrong) |

### 5.2 Balance Validation

- Balance is read from the database and displayed — there is no user input to validate for a simple read.
- Confirm the account row exists before rendering the dashboard. If a customer has no account row (data integrity issue), redirect to an error page with a friendly message.

### 5.3 Deposit Validation

| Rule | Condition | Error Message |
|---|---|---|
| Field present | Amount field must not be empty or whitespace-only | "Please enter an amount." |
| Numeric | Amount must be convertible to a decimal number | "Amount must be a number." |
| Positive | Amount must be strictly greater than zero | "Deposit amount must be greater than zero." |
| Reasonable upper bound (optional) | Amount should not exceed a practical ceiling (e.g. 1 000 000) | "Amount exceeds the maximum allowed deposit." |

### 5.4 Withdrawal Validation

| Rule | Condition | Error Message |
|---|---|---|
| Field present | Amount must not be empty | "Please enter an amount." |
| Numeric | Amount must be convertible to a decimal number | "Amount must be a number." |
| Positive | Amount must be strictly greater than zero | "Withdrawal amount must be greater than zero." |
| Sufficient funds | Current balance must be greater than or equal to the requested amount | "Insufficient funds. Your current balance is $X.XX." |

**Important:** The sufficient-funds check uses the balance fetched fresh from the database at the time of the request — not a cached value from the session. This prevents a stale-read problem if the balance changed since the page was loaded.

---

## 6. Testing

### 6.1 Unit Tests

Unit tests verify individual service functions in isolation, without starting the Flask server or touching the real database.

**What to test in `services.py`:**

- **Authentication:** Pass a valid username and correct password — expect success. Pass a valid username and wrong password — expect failure. Pass an unknown username — expect failure.
- **Deposit:** Given a known starting balance, deposit a valid amount and confirm the returned balance equals the expected sum.
- **Withdrawal — success:** Given a balance of 500, withdraw 200 — confirm the returned balance is 300.
- **Withdrawal — insufficient funds:** Given a balance of 100, attempt to withdraw 200 — confirm the service returns the insufficient-funds indicator without modifying the balance.

**How to isolate the database:**

Use a temporary in-memory SQLite database (`:memory:`) or a temporary file in a `pytest` fixture that is torn down after each test. Seed just enough rows for each test.

### 6.2 Integration Tests

Integration tests start a Flask test client and simulate HTTP requests end-to-end.

**Key scenarios to cover:**

- `GET /login` returns HTTP 200 and renders the login form.
- `POST /login` with valid credentials returns a redirect (HTTP 302) to `/dashboard`.
- `POST /login` with wrong credentials returns HTTP 200 and the login page with an error message.
- `GET /dashboard` without a session redirects to `/login`.
- `GET /dashboard` with a valid session returns HTTP 200 and includes the balance.
- `POST /deposit` with a valid amount updates the balance and redirects to the dashboard.
- `POST /deposit` with a zero or negative amount returns the deposit page with an error.
- `POST /withdraw` with insufficient funds returns the withdraw page with an "Insufficient funds" message.
- `GET /logout` clears the session and redirects to `/login`.

**How to set up the Flask test client:**

Flask provides a `test_client()` method on the app instance. Use `with app.test_client() as client:` to issue requests. Manually push a session context to simulate a logged-in user for tests that require authentication.

### 6.3 Manual Testing Checklist

Work through this checklist in the browser before considering the build complete:

**Authentication flow:**
- [ ] Visiting `/dashboard` without logging in redirects to `/login`.
- [ ] Submitting the login form with wrong credentials shows an error message and stays on the login page.
- [ ] Submitting with correct credentials lands on the dashboard with the correct name and balance displayed.
- [ ] Clicking Logout clears the session and returns to the login page.
- [ ] Revisiting `/dashboard` after logout redirects back to `/login`.

**Deposit flow:**
- [ ] Clicking "Deposit" from the dashboard opens the deposit form showing the current balance.
- [ ] Submitting an empty amount shows a validation error.
- [ ] Submitting a negative amount shows a validation error.
- [ ] Submitting a valid amount shows a success flash message on the dashboard with the updated balance.
- [ ] The updated balance persists on page refresh.

**Withdrawal flow:**
- [ ] Clicking "Withdraw" opens the withdrawal form showing the current balance.
- [ ] Submitting an amount greater than the balance shows the "Insufficient funds" error.
- [ ] Submitting a valid amount reduces the balance and shows a success message on the dashboard.
- [ ] Balance is consistent across both the dashboard and the forms after multiple operations.

---

## 7. Deployment

### 7.1 Run Locally

**Steps to start the application locally:**

1. Open a terminal and navigate to the `BACKEND` folder.
2. Activate the virtual environment.
3. If running for the first time, run `python seed.py` to create and populate the database.
4. Run `python app.py` to start the Flask development server.
5. Open a browser and navigate to `http://127.0.0.1:5000`.
6. Log in using one of the demo customer credentials seeded in step 3.

**Development server notes:**

- Flask's built-in development server has live reload enabled by default (`debug=True`) — saving a Python file restarts the server automatically.
- The development server is single-threaded and not designed for concurrent users.
- The SQLite file (`banking.db`) is created in `BACKEND/` on the first seed run. Do not delete it between sessions unless you intend to start fresh.

### 7.2 Production Considerations

This application is scoped for local/demo use only. The following notes describe what *would* need to change for a production deployment — they are directional, not actionable steps for this lab.

| Concern | Development Approach | Production Direction |
|---|---|---|
| WSGI server | Flask dev server (`python app.py`) | Replace with a production WSGI server such as Gunicorn or Waitress |
| Secret key | Hard-coded string in `app.py` | Load from an environment variable; never commit to source control |
| Database | SQLite file in `BACKEND/` | Consider PostgreSQL or MySQL for concurrent access and durability |
| HTTPS | HTTP over localhost | Terminate TLS at a reverse proxy (nginx, Caddy) in front of the WSGI server |
| Debug mode | `debug=True` for auto-reload | Must be set to `False` in production — debug mode exposes an interactive console |
| Password hashing | Werkzeug PBKDF2-HMAC (already strong) | No change needed — Werkzeug's default is production-safe |
| Session cookie | Flask signed cookie (single server) | For multi-server deployments, use a shared session store (Redis) |
| Static files | Served by Flask | Serve via nginx or a CDN for better performance |

---

*End of Step-by-Step Implementation Guide*
