# Three-minute interview walkthrough

**0:00–0:30 — Context**
“DeskOps is an independent IT service desk prototype. It organises incidents, tracks ownership and makes SLA status visible. All seeded records are synthetic.”

**0:30–1:10 — Ticket lifecycle**
Sign in as Admin, open Service tickets, filter P1, open an incident and explain requester, category, priority, technician, timestamps, comments and audit history. Create one ticket to show intake.

**1:10–1:55 — SLA logic**
Change an open ticket to Pending User and save. Show the paused badge. Return it to In Progress and explain how pause duration is accumulated. Record first response and resolve with a note. Explain that the sample policies use calendar minutes and are configurable demo defaults.

**1:55–2:30 — Reporting**
Open Reports, download the ticket register, and show the formatting in Excel. Explain the Power BI endpoint and included DAX/Power Query starter assets.

**2:30–3:00 — Engineering**
Explain Flask routes, SQLAlchemy relationships, password hashing, role checks, CSRF protection, SQL query examples, pytest coverage and Docker/PostgreSQL deployment options.
