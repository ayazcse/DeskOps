# DeskOps — IT Service Desk & SLA Intelligence

A portfolio project demonstrating an IT service desk workflow with incident intake, ticket ownership, priority management, SLA tracking, audit history, operational KPIs and reporting exports.

> **Demo data notice:** all seeded tickets and operational figures are synthetic. This project is an independent demonstration, not a deployment inside a real company's infrastructure.

## Features

- Role-based demo access: Admin, Agent and Viewer
- Ticket creation, search, filtering, assignment, comments and activity history
- SLA countdowns and breach flags for response and resolution targets
- SLA pause/resume when a ticket is waiting on a user or vendor
- Database-backed service desk dashboard
- Formatted Excel ticket register export
- Power BI prototype JSON endpoint, DAX and Power Query starter assets
- SQLite for local/demo use; PostgreSQL and Docker configuration for persistent environments
- Health endpoint at `/healthz`

## Repository layout

- `DeskOps/` — complete Flask application source (expanded automatically from the source archive)
- `DeskOps_Project.tar.xz` — source archive used by the deployment build
- `render.yaml` — Render Blueprint for a free demo web service

## Run locally

```bash
cd DeskOps
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Then open http://127.0.0.1:8000.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Admin | `admin@deskops.local` | `DeskOps@123` |
| Agent | `agent@deskops.local` | `Agent@123` |
| Second agent | `agent2@deskops.local` | `Agent@123` |
| Viewer | `viewer@deskops.local` | `Viewer@123` |

These are demonstration-only credentials. Never reuse them for a production system.

## Tech stack

Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF/CSRF, SQLAlchemy, SQLite/PostgreSQL, Pandas, OpenPyXL, Bootstrap 5, Chart.js, Docker and Gunicorn.

## Validation status

Python syntax compilation and archive integrity were checked during packaging. The pytest suite and cloud deployment still require independent execution/verification; see `DeskOps/VALIDATION.md` after the source directory is available.

## Demo limitations

This is a portfolio-scale prototype. SLA policies use sample calendar-time targets; business calendars, holidays, outbound email, external SSO, ServiceNow integration and production-grade escalation delivery are not implemented. A free ephemeral host may reset the SQLite demo database on restart or redeploy; use managed PostgreSQL for persistent data and check hosting charges before enabling paid resources.
