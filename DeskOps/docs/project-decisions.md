# Project decisions and boundaries

- SQLite is the zero-setup local default; PostgreSQL is supported for Docker/hosted deployment.
- Demo records are deterministic and flagged synthetic.
- The application has no external integrations or paid API dependency.
- The UI is server-rendered with Flask/Jinja, Bootstrap and Chart.js.
- This is an interview demonstration prototype. It is not represented as a production ITSM deployment.
