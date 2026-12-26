# DeskOps validation status

Last verified: 2026-12-26

## Automated checks

- GitHub Actions workflow: `DeskOps CI` — passed.
- Python syntax compilation: `python -m compileall -q app tests` — passed.
- Automated tests: `pytest -q` — **12 passed**.
- Render build pipeline runs dependency installation, compilation and the same pytest suite before deployment.
- Render deployment for commit `ce2f1bb49c2e2176677773a1b11fca4389a01e2d` reached **Live**.
- Render health-check endpoint `/healthz` returned HTTP 200 during the deployment health checks.

## Remaining verification

- Three SQLAlchemy legacy API warnings remain in the test suite; they do not currently fail tests.
- Docker image build has not been independently run in this validation pass.
- Browser-based end-to-end testing of every UI flow has not been completed.
- The hosted demo uses the configured SQLite demo database. A persistent managed PostgreSQL database is a separate infrastructure decision and may incur hosting charges.
- External SSO, outbound email, ServiceNow integration, business-hour calendars and automated escalation delivery are outside the current implementation.

Do not describe this portfolio demo as a certified or production-scale ITSM platform. Its seeded ticket data is synthetic.
