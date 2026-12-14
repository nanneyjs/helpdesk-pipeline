CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_silver.teams
COMMENT 'Current support teams, typed and deduplicated.'
AS SELECT
  CAST(team_id AS INT)       AS team_id,
  team_name,
  manager,
  CAST(is_active AS BOOLEAN) AS is_active
FROM teams_raw
QUALIFY ROW_NUMBER() OVER (PARTITION BY team_id ORDER BY _ingested_at DESC) = 1;

CREATE OR REFRESH MATERIALIZED VIEW workspace.helpdesk_silver.requesters
COMMENT 'Current requesters. Contains PII (email): restrict with a column mask.'
AS SELECT
  CAST(requester_id AS INT) AS requester_id,
  full_name,
  email,
  department
FROM requesters_raw
QUALIFY ROW_NUMBER() OVER (PARTITION BY requester_id ORDER BY _ingested_at DESC) = 1;