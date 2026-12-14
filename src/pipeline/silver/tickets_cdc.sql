-- SCD Type 1: one row per ticket, its CURRENT state
CREATE OR REFRESH STREAMING TABLE workspace.helpdesk_silver.tickets
COMMENT 'Current state of each ticket (SCD Type 1).';

CREATE FLOW tickets_current_flow AS AUTO CDC INTO workspace.helpdesk_silver.tickets
FROM STREAM(workspace.helpdesk_silver.ticket_events_clean)
KEYS (ticket_id)
SEQUENCE BY STRUCT(event_ts, event_id)
COLUMNS * EXCEPT (_source_file, _ingested_at)
STORED AS SCD TYPE 1;

-- SCD Type 2: every version of every ticket, with validity periods
CREATE OR REFRESH STREAMING TABLE workspace.helpdesk_silver.tickets_history
COMMENT 'Full change history of each ticket (SCD Type 2).';

CREATE FLOW tickets_history_flow AS AUTO CDC INTO workspace.helpdesk_silver.tickets_history
FROM STREAM(workspace.helpdesk_silver.ticket_events_clean)
KEYS (ticket_id)
SEQUENCE BY STRUCT(event_ts, event_id)
COLUMNS * EXCEPT (_source_file, _ingested_at)
STORED AS SCD TYPE 2;