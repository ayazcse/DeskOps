-- DeskOps reporting queries. PostgreSQL syntax; SQLite-compatible forms are noted where applicable.

-- 1) Ticket backlog by priority and status
SELECT priority, status, COUNT(*) AS ticket_count
FROM tickets
GROUP BY priority, status
ORDER BY priority, status;

-- 2) Tickets by department (JOIN)
SELECT d.name AS department, COUNT(t.id) AS ticket_count
FROM departments d
LEFT JOIN tickets t ON t.department_id = d.id
GROUP BY d.id, d.name
ORDER BY ticket_count DESC;

-- 3) Agent workload (includes unassigned)
SELECT COALESCE(u.name, 'Unassigned') AS assignee,
       COUNT(t.id) AS total_tickets,
       SUM(CASE WHEN t.status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS open_tickets
FROM tickets t
LEFT JOIN users u ON u.id = t.assignee_id
GROUP BY u.id, u.name
ORDER BY open_tickets DESC;

-- 4) Resolution duration by ticket (timestamps are stored as UTC-naive values)
SELECT ticket_key, priority, status,
       (julianday(resolved_at) - julianday(created_at)) * 24.0 AS resolution_hours
FROM tickets
WHERE resolved_at IS NOT NULL
ORDER BY resolution_hours DESC;

-- 5) Configured response and resolution targets per priority
SELECT p.priority, p.response_minutes, p.resolution_minutes
FROM sla_policies p
ORDER BY p.priority;

-- 6) Ageing buckets for currently open tickets (SQLite)
SELECT CASE
         WHEN (julianday('now') - julianday(created_at)) * 24 < 4 THEN '0-4 hours'
         WHEN (julianday('now') - julianday(created_at)) * 24 < 8 THEN '4-8 hours'
         WHEN (julianday('now') - julianday(created_at)) * 24 < 24 THEN '8-24 hours'
         WHEN (julianday('now') - julianday(created_at)) * 24 < 72 THEN '1-3 days'
         ELSE 'More than 3 days'
       END AS ageing_bucket,
       COUNT(*) AS ticket_count
FROM tickets
WHERE status NOT IN ('Resolved', 'Closed')
GROUP BY ageing_bucket
ORDER BY ticket_count DESC;

-- 7) Recurring issue categories
SELECT c.name AS category, COUNT(t.id) AS incidents
FROM categories c
JOIN tickets t ON t.category_id = c.id
GROUP BY c.id, c.name
ORDER BY incidents DESC;

-- 8) Ticket status change audit
SELECT t.ticket_key, h.field, h.old_value, h.new_value, u.name AS changed_by, h.created_at
FROM ticket_history h
JOIN tickets t ON t.id = h.ticket_id
LEFT JOIN users u ON u.id = h.user_id
ORDER BY h.created_at DESC;
