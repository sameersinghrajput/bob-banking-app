# Banking Web Application — Implementation Plan

> **Document Type:** Planning only  
> **Status:** Pending implementation  
> **Lab Reference:** `docs/demo-setup/HandsOn_Lab_Readme.md`

---

## 1. Solution Overview

### Objective

Build a full-stack web banking application that allows customers to securely log in, view their account balance, and perform basic transactions (deposit and withdrawal) through a browser-based interface.

### Scope

| In Scope | Out of Scope |
|---|---|
| Customer login and session management | User registration / sign-up |
| Balance enquiry | Multi-account per customer |
| Deposit and withdrawal | Fund transfers between accounts |
| Simple dashboard after login | Admin panel or reporting |
| Logout | Password reset / MFA |

### Users

**Customer** — the sole end-user persona. A customer logs in with existing credentials, performs account operations, and logs out.

### Functional Requirements

1. A customer can log in with a username and password.
2. An authenticated customer is redirected to a personal dashboard.
3. The dashboard displays the current account balance.
4. A customer can deposit a positive monetary amount that increases the balance.
5. A customer can withdraw a positive monetary amount that decreases the balance, provided funds are sufficient.
6. A customer can log out, ending the session.
7. Unauthenticated access to protected pages redirects to the login page.

### Non-Functional Requirements

- **Security:** Passwords stored as hashed values; session tokens managed server-side.
- **Usability:** Responsive Bootstrap UI; clear success/error feedback messages.
- **Portability:** SQLite database file embedded in the backend folder — no external database server required.
- **Maintainability:** Clean separation between frontend (HTML/Bootstrap) and backend (Python Flask).

### Assumptions

- A small set of pre-seeded customer accounts exists in the database at startup.
- A single browser-based client interacts with the backend over HTTP (localhost).
- No production deployment is in scope; the application runs locally.
- Python 3.11 and `pip` are available in the development environment.

---

## 2. High-Level Architecture

### Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                      BROWSER                            │
│   ┌─────────────────────────────────────────────────┐   │
│   │          FRONTEND  (FRONTEND/)                  │   │
│   │   HTML pages + Bootstrap CSS + Jinja2 templates │   │
│   │   login.html │ dashboard.html │ deposit.html     │   │
│   │                   withdraw.html                  │   │
│   └──────────────────────┬──────────────────────────┘   │
└──────────────────────────│──────────────────────────────┘
                           │  HTTP requests
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  BACKEND  (BACKEND/)                     │
│   ┌─────────────────────────────────────────────────┐   │
│   │          Flask Application                      │   │
│   │   Routes → Controllers → Services               │   │
│   │   Session management │ Input validation         │   │
│   └──────────────────────┬──────────────────────────┘   │
└──────────────────────────│──────────────────────────────┘
                           │  SQL queries
                           ▼
┌─────────────────────────────────────────────────────────┐
│               DATABASE  (BACKEND/banking.db)            │
│   SQLite file — customers table, accounts table         │
└─────────────────────────────────────────────────────────┘
```

### Frontend → Backend → Database Interaction

- The browser renders HTML pages served by Flask (template rendering via Jinja2).
- Form submissions (login, deposit, withdraw) are sent as HTTP POST requests to Flask routes.
- Flask routes validate input, call service functions, and query/update SQLite.
- Flask returns a rendered HTML response or a redirect to the next page.

### Request Lifecycle

```
User Action (form submit / page navigate)
       │
       ▼
Flask Route receives HTTP request
       │
       ├─ Session guard: is user authenticated?
       │      └─ No  → redirect to /login
       │
       ├─ Input validation (presence, type, range)
       │      └─ Invalid → re-render form with error message
       │
       ├─ Service layer: business logic (authenticate / deposit / withdraw)
       │      └─ Queries / updates SQLite via db helper
       │
       └─ Render template with result or redirect to dashboard
```

---

## 3. Component Design

### Frontend Responsibilities

- Render all user-facing pages: login, dashboard, deposit, withdraw.
- Use Bootstrap for layout, form styling, and responsive design.
- Display dynamic data (balance, messages) injected by Flask via Jinja2 template variables.
- Show flash messages for success and error feedback.
- Provide navigation links (dashboard, deposit, withdraw, logout).

### Backend Responsibilities

- Define URL routes for every page and form action.
- Enforce session-based authentication; protect all routes except `/login`.
- Validate and sanitise all user input before processing.
- Implement business logic: password verification, balance retrieval, deposit, withdrawal (including insufficient-funds check).
- Manage the SQLite connection and execute database queries.
- Seed the database with initial customer data on first run.

### Database Responsibilities

- Persist customer credentials (username + hashed password).
- Persist account balance per customer.
- Provide atomic read-modify-write for balance updates to prevent data inconsistency.

---

## 4. Folder Structure

```
banking-workshop/
├── FRONTEND/
│   ├── templates/              # Jinja2 HTML templates served by Flask
│   │   ├── login.html          # Login form page
│   │   ├── dashboard.html      # Balance display + navigation
│   │   ├── deposit.html        # Deposit form page
│   │   └── withdraw.html       # Withdrawal form page
│   └── static/
│       └── css/                # Optional custom CSS overrides
│
├── BACKEND/
│   ├── app.py                  # Flask app entry point; registers all routes
│   ├── routes.py               # URL route definitions (login, dashboard, transactions)
│   ├── controllers.py          # Request handling logic; delegates to services
│   ├── services.py             # Business logic (auth, deposit, withdraw)
│   ├── database.py             # SQLite connection helper and query functions
│   ├── seed.py                 # One-time script to create tables and insert demo data
│   ├── requirements.txt        # Python dependencies (Flask, werkzeug)
│   └── banking.db              # SQLite database file (auto-created; git-ignored)
│
└── docs/
    └── demo-setup/             # Lab instructions and CI/CD templates (read-only)
```

### Folder Responsibilities

| Folder / File | Responsibility |
|---|---|
| `FRONTEND/templates/` | All user-facing HTML pages; rendered server-side by Flask |
| `FRONTEND/static/` | Static assets (CSS overrides, images) served directly by Flask |
| `BACKEND/app.py` | App factory: creates Flask instance, loads config, wires routes |
| `BACKEND/routes.py` | Maps HTTP verbs + URL paths to controller functions |
| `BACKEND/controllers.py` | Validates input, calls services, prepares template context |
| `BACKEND/services.py` | Pure business logic; no HTTP concerns |
| `BACKEND/database.py` | All direct SQLite interactions; single point of DB access |
| `BACKEND/seed.py` | Database initialisation; run once before first app start |
| `BACKEND/requirements.txt` | Reproducible Python environment specification |

---

## 5. Module Breakdown

### Authentication Module

**Goal:** Verify customer identity and establish a server-side session.

| Concern | Detail |
|---|---|
| Login page | Renders a form requesting username and password |
| Credential check | Compares submitted password against stored hash (werkzeug `check_password_hash`) |
| Session creation | Stores `customer_id` in Flask session cookie on success |
| Login failure | Re-renders login page with a generic error message |
| Logout | Clears session data and redirects to login page |
| Route guard | Decorator or inline check on every protected route |

---

### Dashboard Module

**Goal:** Provide the customer's landing page after login.

| Concern | Detail |
|---|---|
| Balance display | Retrieves current balance from DB for the session's `customer_id` |
| Welcome message | Shows the customer's name |
| Navigation | Links to Deposit, Withdraw, and Logout |
| Access control | Redirects to login if no active session |

---

### Account Management Module

**Goal:** Present account information and support navigation to transaction features.

| Concern | Detail |
|---|---|
| Balance retrieval | Single read query on the accounts record |
| Customer context | Customer name and account identifier available throughout session |

---

### Transactions Module

**Goal:** Allow deposit and withdrawal operations that update the account balance.

| Concern | Detail |
|---|---|
| Deposit form | Accepts a positive amount; updates balance upward |
| Withdraw form | Accepts a positive amount; checks sufficient funds; updates balance downward |
| Validation | Amount must be a positive number; withdrawal must not exceed current balance |
| Feedback | Flash message confirms success or explains failure (e.g., "Insufficient funds") |
| Post-action redirect | Returns customer to dashboard after a successful transaction |

---

## 6. Implementation Roadmap

### Development Phases

| Phase | Description | Key Deliverables |
|---|---|---|
| **Phase 1** | Project scaffold | Folder structure, `requirements.txt`, Flask app factory, Bootstrap base template |
| **Phase 2** | Database layer | `database.py` helper, `seed.py`, seeded SQLite file with demo customers |
| **Phase 3** | Authentication | Login route, session logic, logout, route guard, `login.html` |
| **Phase 4** | Dashboard | Dashboard route, balance retrieval, `dashboard.html` with navigation |
| **Phase 5** | Transactions | Deposit route + form, withdrawal route + form, validation, flash messages |
| **Phase 6** | Integration & polish | End-to-end flow test, Bootstrap styling consistency, error edge cases |

### Estimated Effort

| Phase | Relative Effort |
|---|---|
| Phase 1 — Scaffold | Low |
| Phase 2 — Database | Low–Medium |
| Phase 3 — Authentication | Medium |
| Phase 4 — Dashboard | Low |
| Phase 5 — Transactions | Medium |
| Phase 6 — Integration | Low–Medium |

### Dependencies

```
Phase 1 (Scaffold)
    └── Phase 2 (Database)
            └── Phase 3 (Authentication)
                    └── Phase 4 (Dashboard)
                            └── Phase 5 (Transactions)
                                    └── Phase 6 (Integration)
```

- Each phase depends on the one before it.
- Phase 3 depends on Phase 2 (credentials must exist in DB before login can be tested).
- Phase 5 depends on Phase 4 (dashboard is the post-transaction redirect target).
- Phase 6 is a cross-cutting verification pass and depends on all prior phases being complete.

---

*End of Implementation Plan*
