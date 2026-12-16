# Architecture

```mermaid
flowchart LR
  U[Admin / Agent / Viewer] --> B[Flask Web UI]
  B --> S[Application services]
  S --> DB[(SQLite / PostgreSQL)]
  S --> R[Reporting / XLSX]
  R --> P[Power BI Desktop]
```

The Flask application serves authenticated HTML pages and application routes. SQLAlchemy models map the relational data model. The SLA service computes response and resolution status based on priority policy, elapsed calendar minutes and recorded pause periods. Reporting exports query the same database. No external SaaS API is required for the core demo.
