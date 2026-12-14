from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER = "workspace.helpdesk_silver"

# Rows must pass these to enter silver. Used for both the clean and quarantine tables.
RULES = {
    "valid_ticket_id": "ticket_id IS NOT NULL",
    "valid_event_ts": "event_ts IS NOT NULL",
}
QUARANTINE_CONDITION = "NOT ({})".format(" AND ".join(RULES.values()))


def parsed_events():
    """Read bronze as a stream and convert the STRING columns to real types."""
    return (
        spark.readStream.table("ticket_events_raw")    # bronze table in this same pipeline
        .select(
            "event_id",
            F.expr("try_cast(ticket_id AS INT)").alias("ticket_id"),
            F.expr("try_cast(requester_id AS INT)").alias("requester_id"),
            F.expr("try_cast(team_id AS INT)").alias("team_id"),
            "event_type",
            "status",
            "priority",
            "subject",
            "channel",
            F.expr("try_to_timestamp(event_ts)").alias("event_ts"),
            "_source_file",
            "_ingested_at",
        )
    )


@dp.table(
    name=f"{SILVER}.ticket_events_clean",
    comment="Typed, validated, deduplicated ticket events.",
)
@dp.expect_all_or_drop(RULES)                                          # drop rows that break the rules
@dp.expect("valid_priority", "priority IN ('P1', 'P2', 'P3', 'P4')")   # warn only: track, don't drop
def ticket_events_clean():
    return parsed_events().dropDuplicates(["event_id"])


@dp.table(
    name=f"{SILVER}.ticket_events_quarantine",
    comment="Ticket events that failed validation, kept for review.",
)
def ticket_events_quarantine():
    return parsed_events().filter(QUARANTINE_CONDITION)