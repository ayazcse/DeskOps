# DeskOps — IT Service Desk & SLA Intelligence Platform

DeskOps is an independent portfolio application that demonstrates a small IT service desk workflow: incident intake, priority and ownership management, ticket history, configurable response/resolution targets, operational KPIs and reporting exports.

> **Demo environment.** The seeded records are synthetic and are not measurements from a real company. SLA targets are sample calendar-hour policies, not universal industry standards.

## What works

- Role-based demo access: Admin, Agent and Viewer.
- Ticket creation, search, filtering, assignment, priority/status updates, comments and chronological audit history.
- SLA countdown and breach calculation for response and resolution targets. SLA time pauses in `Pending User` and `Pending Vendor` and resumes when the ticket leaves those states.
- Operational dashboard based on database records.
- Excel ticket register export with formatting, filters and a frozen header.
- JSON endpoint for Power BI prototyping plus import-ready DAX and Power Query examples.
- SQLite local mode and PostgreSQL/Docker configuration.
- Health check at `/healthz`.

## Stack

Python 3.12, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF/CSRF, Flask-Migrate, SQLAlchemy, SQLite/PostgreSQL, Pandas, OpenPyXL, Bootstrap 5, Chart.js, Docker and Gunicorn.

## Run locally (Windows PowerShell)

```powershell
cd DeskOps
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Open **http://127.0.0.1:8000**. First launch creates the SQLite database and seeds the synthetic demonstration dataset. On Linux/macOS, use `python3 -m venv .venv`, `source .venv/bin/activate`, then `python run.py`.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Admin | `admin@deskops.local` | `DeskOps@123` |
| Agent | `agent@deskops.local` | `Agent@123` |
| Second agent | `agent2@deskops.local` | `Agent@123` |
| Viewer | `viewer@deskops.local` | `Viewer@123` |

These are development-only credentials. Do not use them on an internet-facing production system. Set a strong `SECRET_KEY`, disable demo seeding after provisioning real users, and use managed PostgreSQL for persistent deployment.

## Docker + PostgreSQL

```bash
cp .env.example .env
# Set SECRET_KEY and POSTGRES_PASSWORD in .env
docker compose up --build
```

Open http://localhost:8000. PostgreSQL data is stored in the named `deskops_pgdata` volume. `docker compose down -v` deletes that local demo database.

## Environment variables

- `SECRET_KEY`: Flask session/CSRF signing secret. Use a long, random value.
- `DATABASE_URL`: SQLAlchemy URL. Omit it for local SQLite; use PostgreSQL in a persistent hosted environment.
- `DEMO_MODE`: `true` seeds demo records when the database has no tickets. Set `false` for production after creating an admin account through a controlled provisioning process.
- `TIMEZONE`: documentation/configuration label; application timestamps are stored as UTC-naive database values and rendered in UTC in ticket views.

## Tests

```bash
pytest -q
```

The test suite exercises app startup, login, ticket creation, ticket updates, role restrictions, SLA pause/resume calculation, and Excel export. Some external deployment/provider behavior is not covered by local tests.

## Reporting

- Reports page: `/reports`
- Excel export: `/reports/export.xlsx`
- Power BI JSON prototype endpoint: `/reports/powerbi-data`
- SQL examples: `database/reporting_queries.sql`
- Power BI files: `powerbi/`

For a real Power BI Desktop report, use **Get Data → Web** with the JSON endpoint while DeskOps is running, or import an exported CSV dataset. The included DAX and Power Query are starter assets and may need column names adjusted to the exact model created in Power BI Desktop.

## Database

Models: `users`, `departments`, `categories`, `sla_policies`, `tickets`, `ticket_comments`, `ticket_history` and `sla_events`. Tables are created on startup for a frictionless demo. Flask-Migrate is configured; initial migrations can be generated for a maintained deployment with `flask db init` and `flask db migrate -m "initial schema"` (only once in a fresh checkout), followed by `flask db upgrade`.

## Deployment

A `render.yaml` Blueprint is included as an example. **Review the Render plan, region, private database and disk pricing in the Render Dashboard before applying it.** The included `pserv` PostgreSQL configuration uses a persistent disk and is not represented as a guaranteed free service. Do not deploy without checking current charges. If you deploy with a single ephemeral SQLite filesystem, data can be lost when the service restarts or redeploys.

For a manual Render web service, use:
- Runtime: Python
- Build: `pip install -r requirements.txt`
- Start: `gunicorn run:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
- Health check: `/healthz`
- Environment: `SECRET_KEY`, `DATABASE_URL`, `DEMO_MODE=false`, `TIMEZONE=Asia/Kolkata`

Use a managed PostgreSQL connection string and provision an administrator securely before setting `DEMO_MODE=false`. Never commit `.env` or secrets.

## Limitations / honest scope

- This is a portfolio-scale service desk demonstration, not a certified ITSM product.
- SLA calculations use configurable **calendar-minute** targets. Business calendars, holidays and multi-timezone schedules are not implemented.
- Pause duration is accumulated at ticket level. The first-response pause deduction is conservative and is not a substitute for a full SLA event-sourced clock in enterprise use.
- The dashboard computes several aggregates from loaded ticket records; it is suitable for the seeded demo size, not high-volume production scale.
- There is no outbound email, external SSO, ServiceNow integration, or automated escalation delivery.
- Default login passwords are for local demo use only.

## Interview demo (3 minutes)

1. Sign in as Admin and review live database-backed queue KPIs.
2. Open Service tickets, filter by P1 and open a ticket.
3. Explain ticket fields, assignment and the activity history.
4. Change status to `Pending User`, save, and show the paused SLA state.
5. Move it back to `In Progress`; explain how elapsed paused minutes are added back to the active clock.
6. Record first response and resolve a demo ticket with resolution notes.
7. Open Reports and export the full register to Excel.
8. Explain the schema and SQL examples in `database/`.

## Project integrity

Use this as an independent portfolio project. Describe it as a working demonstration prototype. Do not claim it was deployed inside a real company's production infrastructure or handled real customer tickets.
