from pyspark import pipelines as dp
from pyspark.sql import functions as F

# Read the landing path from the pipeline's configuration (set in databricks.yml),
# so it isn't hard-coded and can differ between dev and prod.
RAW_PATH = spark.conf.get("raw_path")


@dp.table(comment="Raw help desk ticket events, exactly as received. Append-only.")
def ticket_events_raw():
    return (
        spark.readStream.format("cloudFiles")            # cloudFiles = Auto Loader
        .option("cloudFiles.format", "json")             # source files are JSON lines
        .load(f"{RAW_PATH}/ticket_events/")
        .withColumn("_source_file", F.col("_metadata.file_path"))  # which file each row came from
        .withColumn("_ingested_at", F.current_timestamp())         # when we loaded it
    )