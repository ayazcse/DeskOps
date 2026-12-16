# DeskOps data model

- `departments` 1—many `tickets`.
- `categories` 1—many `tickets`.
- `users` 1—many assigned `tickets`.
- `tickets` 1—many `ticket_comments`, `ticket_history`, and `sla_events`.
- `sla_policies` stores one configurable policy per priority.

Ticket rows include ticket key, requester details, department/category, priority/status, assignee, creation/update/response/resolution timestamps, resolution notes, synthetic flag and accumulated paused minutes. User passwords are stored as Werkzeug password hashes.

The `sla_events` table records pause/resume events. The current model keeps a per-ticket accumulated pause counter to keep the demo implementation understandable; an enterprise system should use a fully event-sourced SLA clock with business calendars and explicit timezone-aware timestamps.
