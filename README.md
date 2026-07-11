# Banking Web Application — Quick Start

## Prerequisites

- Python 3.11 or later
- `pip` (bundled with Python)

---

## First-time Setup

```powershell
# 1. From the workspace root, create and activate the virtual environment
python -m venv BACKEND\venv
BACKEND\venv\Scripts\Activate.ps1     # Windows PowerShell
# source BACKEND/venv/bin/activate    # macOS / Linux

# 2. Install dependencies
pip install -r BACKEND\requirements.txt

# 3. Seed the database (run once)
python BACKEND\seed.py
```

---

## Running the Application

```powershell
# From the workspace root (virtual environment must be active)
python BACKEND\app.py
```

Then open **http://127.0.0.1:5000** in a browser.

---

## Demo Credentials

| Username | Password  | Starting Balance |
|----------|-----------|-----------------|
| alice    | alice123  | $1,000.00        |
| bob      | bob123    | $2,500.00        |
| carol    | carol123  | $750.50          |

---

## Running Tests

```powershell
# From the workspace root (virtual environment must be active)
python -m pytest BACKEND\tests\ -v
```

---

## Project Structure

```
banking-workshop/
├── FRONTEND/
│   ├── templates/          # Jinja2 HTML templates
│   │   ├── base.html       # Base layout (navbar, flash messages)
│   │   ├── login.html      # Login page
│   │   ├── dashboard.html  # Balance + navigation
│   │   ├── deposit.html    # Deposit form
│   │   ├── withdraw.html   # Withdrawal form
│   │   └── error.html      # 404 / 500 error page
│   └── static/
│       └── css/style.css   # Custom CSS overrides
│
├── BACKEND/
│   ├── app.py              # Flask entry point (run this file)
│   ├── routes.py           # URL → controller mapping
│   ├── controllers.py      # HTTP request handling, session, flash
│   ├── services.py         # Business logic (auth, deposit, withdraw)
│   ├── database.py         # SQLite access helpers
│   ├── seed.py             # One-time DB setup script
│   ├── requirements.txt    # Python dependencies
│   ├── banking.db          # SQLite file (auto-created by seed.py)
│   └── tests/
│       ├── conftest.py     # Shared fixtures (in-memory test DB)
│       ├── test_services.py # Unit tests for business logic
│       └── test_routes.py  # Integration tests via Flask test client
```
