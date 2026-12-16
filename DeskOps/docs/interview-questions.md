# DeskOps technical interview questions

1. **What problem does DeskOps solve?** It provides a single place to log, prioritise, assign and track support incidents and their response/resolution targets.
2. **What is an incident?** An unplanned interruption or reduction in the quality of an IT service that needs restoration.
3. **What is an SLA?** A documented service target agreed between a provider and a customer; the values in DeskOps are demo policies.
4. **How is priority represented?** P1 through P4, with P1 as critical and P4 as low in this prototype.
5. **What happens when a ticket is assigned?** The ticket stores an assignee user ID, and a history entry records the change.
6. **Why use a relational database?** Tickets connect to users, departments, categories, comments, policies and audit history through consistent foreign-key relationships.
7. **What is a primary key?** A unique identifier for each row in a table.
8. **What is a foreign key?** A column referencing a row in another table, preserving relational integrity.
9. **What is a JOIN?** A SQL operation that combines related rows from multiple tables.
10. **Why use GROUP BY?** To calculate grouped metrics such as ticket count by priority or status.
11. **How does DeskOps calculate SLA status?** It compares elapsed active minutes with response/resolution targets configured for the ticket priority.
12. **How does pause work?** The demo records the time a ticket enters Pending User/Vendor and adds the paused minutes when it resumes.
13. **What is an SLA breach?** A response or resolution target has been exceeded.
14. **What does ticket ageing mean?** How long an unresolved ticket has remained open.
15. **What is role-based access control?** Restricting actions based on a user’s role, such as Admin, Agent or Viewer.
16. **How are passwords stored?** As one-way salted hashes via Werkzeug; the original password is not stored.
17. **Why is CSRF protection useful?** It helps prevent a malicious site from submitting an authenticated form action on behalf of a logged-in user.
18. **Why use Flask-SQLAlchemy?** It maps Python models to relational tables and manages database sessions and queries.
19. **How does Excel export work?** Pandas builds the tabular dataset and OpenPyXL applies readable formatting, filters and frozen headings.
20. **How can Power BI consume the data?** It can import an exported register or connect to the authenticated JSON endpoint while the app is running.
21. **Why use PostgreSQL in deployment?** It is a server database suitable for concurrent access and persistent hosted application data.
22. **What does Docker Compose provide?** A repeatable local setup for the Flask service and PostgreSQL database.
23. **What is the `/healthz` endpoint for?** It provides a lightweight status response for uptime checks.
24. **What would you improve for production?** Business-hour calendars, complete event-sourced SLA clocks, SSO, notifications, migrations in CI/CD, pagination and deeper monitoring.
25. **Are the 1,200 tickets real?** No. They are generated synthetic demo records and clearly labelled as such.
