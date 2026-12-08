from databricks.connect import DatabricksSession
from pyspark.sql import functions as F

# In a workspace notebook, `spark` already exists. Locally, you create it yourself.
# The extension supplies the workspace and compute settings, so no URL or token goes in the code.
spark = DatabricksSession.builder.getOrCreate()

teams = spark.table("workspace.helpdesk.teams")          # lazy: only builds a plan

active = (
    teams.filter(F.col("is_active"))
         .withColumn("team_name_upper", F.upper("team_name"))
         .select("team_id", "team_name_upper", "manager")
)

print("Rows:", active.count())   # ACTION: the plan runs on serverless
active.show()                    # ACTION: results printed locally

pdf = active.toPandas()          # ACTION: a small result, so it's safe to bring back
print(pdf.head())