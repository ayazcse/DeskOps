# SLA calculation notes

Default demo policy:

| Priority | Response target | Resolution target |
|---|---:|---:|
| P1 Critical | 15 minutes | 4 hours |
| P2 High | 1 hour | 8 hours |
| P3 Medium | 4 hours | 24 hours |
| P4 Low | 8 hours | 72 hours |

These are sample calendar-minute policies and are not universal industry service levels. When a ticket enters `Pending User` or `Pending Vendor`, the active resolution clock is paused. When it leaves a paused status, elapsed paused minutes are accumulated. First response is recorded explicitly through the ticket update form. Response and resolution breach flags are calculated against the targets for the selected priority.

Limitations: the reference implementation keeps one accumulated pause counter. A production design should persist every SLA interval, distinguish response-clock and resolution-clock pauses, use timezone-aware UTC instants, business-hour calendars, holidays, escalation schedules and tests for priority changes during active periods.
