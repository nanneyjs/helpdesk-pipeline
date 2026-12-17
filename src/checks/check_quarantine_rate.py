"""Fail the job if too many ticket events were sent to quarantine.

A failed task triggers the job's on_failure email, which turns a
silent data-quality problem into a loud one.
"""
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

SILVER = "workspace.helpdesk_silver"
THRESHOLD = 0.05  # alert if more than 5% of events are quarantined

clean = spark.table(f"{SILVER}.ticket_events_clean").count()
quarantined = spark.table(f"{SILVER}.ticket_events_quarantine").count()
total = clean + quarantined
rate = quarantined / total if total else 0.0

print(f"clean={clean} quarantined={quarantined} "
      f"rate={rate:.1%} threshold={THRESHOLD:.0%}")

if rate > THRESHOLD:
    raise RuntimeError(
        f"Quarantine rate {rate:.1%} is above the {THRESHOLD:.0%} threshold"
    )