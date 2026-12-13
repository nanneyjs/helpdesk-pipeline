-- Support teams, as received
CREATE OR REFRESH STREAMING TABLE teams_raw
COMMENT 'Raw support team reference data, as received. Append-only.'
AS SELECT
  *,
  _metadata.file_path AS _source_file,
  current_timestamp()  AS _ingested_at
FROM STREAM read_files(
  '${raw_path}/teams/',
  format           => 'csv',
  header           => true,
  inferColumnTypes => false
);

-- Employees who submit tickets (contains PII: email)
CREATE OR REFRESH STREAMING TABLE requesters_raw
COMMENT 'Raw requester data, as received. Contains PII (email). Restricted to data engineering.'
AS SELECT
  *,
  _metadata.file_path AS _source_file,
  current_timestamp()  AS _ingested_at
FROM STREAM read_files(
  '${raw_path}/requesters/',
  format           => 'csv',
  header           => true,
  inferColumnTypes => false
);