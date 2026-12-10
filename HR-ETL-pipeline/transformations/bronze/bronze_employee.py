"""Bronze layer - raw ingestion of the HR source table."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "hr_catalog.source.human_resources_dataset_s3"


@dp.materialized_view(
    name="hr_catalog.hr_etl.bronze_employee",
    comment="Bronze layer - raw copy of the HR source dataset with ingestion audit columns.",
)
@dp.expect_or_drop("valid_employee_id", "employee_id IS NOT NULL")
def bronze_employee():
    """Ingest the raw HR dataset and add ingestion audit columns."""
    return (
        spark.read.table(SOURCE_TABLE)
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_file", F.lit("human_resources_dataset_s3"))
    )
