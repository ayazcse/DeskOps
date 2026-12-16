# Database design

See `database/schema.md` for relationships and `database/reporting_queries.sql` for worked examples of joins, grouping, CASE statements, ageing and audit-history reporting.

All synthetic sample records are marked `is_synthetic = true`. A user-created ticket from the UI is marked false. Password hashes are generated with Werkzeug and no plaintext password field is stored.
