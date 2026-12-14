-- =========================================================
-- FACT: one row per ticket, with lifecycle times and SLA status
-- =========================================================
CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_gold.ticket_summary
COMMENT 'One row per ticket: team, department, lifecycle timestamps and SLA status. No PII.'
AS
WITH lifecycle AS (
  SELECT
    ticket_id,
    MIN(event_ts) FILTER (WHERE event_type = 'created')  AS created_at,
    MAX(event_ts) FILTER (WHERE event_type = 'resolved') AS resolved_at
  FROM workspace.helpdesk_silver.ticket_events_clean
  GROUP BY ticket_id
),
sla AS (
  -- SLA target hours per priority. In production this would be its own reference table.
  SELECT * FROM VALUES ('P1', 4), ('P2', 8), ('P3', 24), ('P4', 72) AS sla(priority, sla_hours)
)
SELECT
  t.ticket_id,
  t.priority,
  t.status,
  t.subject,
  tm.team_name,
  r.department,
  l.created_at,
  l.resolved_at,
  ROUND(timestampdiff(MINUTE, l.created_at, l.resolved_at) / 60.0, 1)           AS resolution_hours,
  ROUND(timestampdiff(MINUTE, l.created_at,
        COALESCE(l.resolved_at, current_timestamp())) / 60.0, 1)                AS hours_open,
  s.sla_hours,
  timestampdiff(MINUTE, l.created_at,
        COALESCE(l.resolved_at, current_timestamp())) / 60.0 > s.sla_hours      AS sla_breached
FROM workspace.helpdesk_silver.tickets        AS t
JOIN lifecycle                                 AS l  ON t.ticket_id    = l.ticket_id
LEFT JOIN workspace.helpdesk_silver.teams      AS tm ON t.team_id      = tm.team_id
LEFT JOIN workspace.helpdesk_silver.requesters AS r  ON t.requester_id = r.requester_id
LEFT JOIN sla                                  AS s  ON t.priority     = s.priority;


-- =========================================================
-- AGGREGATE: resolution performance per team
-- =========================================================
CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_gold.team_resolution_metrics
COMMENT 'Ticket volume, resolution time and SLA breaches per support team.'
AS SELECT
  team_name,
  COUNT(*)                                 AS total_tickets,
  COUNT(resolved_at)                       AS resolved_tickets,
  ROUND(AVG(resolution_hours), 1)          AS avg_resolution_hours,
  ROUND(MEDIAN(resolution_hours), 1)       AS median_resolution_hours,
  COUNT_IF(sla_breached)                   AS sla_breaches,
  ROUND(COUNT_IF(sla_breached) / COUNT(*) * 100, 1) AS sla_breach_pct
FROM workspace.helpdesk_gold.ticket_summary
GROUP BY team_name;


-- =========================================================
-- AGGREGATE: SLA breaches per day and priority
-- =========================================================
CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_gold.daily_sla_breaches
COMMENT 'Tickets created per day and priority, and how many breached their SLA.'
AS SELECT
  DATE(created_at)        AS created_date,
  priority,
  COUNT(*)                AS tickets,
  COUNT_IF(sla_breached)  AS breached
FROM workspace.helpdesk_gold.ticket_summary
GROUP BY ALL;


-- =========================================================
-- AGGREGATE: current backlog of open tickets
-- =========================================================
CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_gold.open_ticket_backlog
COMMENT 'Open tickets by team and priority, with the oldest ticket age.'
AS SELECT
  team_name,
  priority,
  COUNT(*)                 AS open_tickets,
  MAX(hours_open)          AS oldest_ticket_hours
FROM workspace.helpdesk_gold.ticket_summary
WHERE resolved_at IS NULL
GROUP BY ALL;


-- =========================================================
-- AGGREGATE: ticket demand by department (reported by department, not by person)
-- =========================================================
CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_gold.requests_by_department
COMMENT 'Ticket volume by requester department and subject. Reported by department, not by person.'
AS SELECT
  department,
  subject,
  COUNT(*) AS tickets
FROM workspace.helpdesk_gold.ticket_summary
GROUP BY ALL;