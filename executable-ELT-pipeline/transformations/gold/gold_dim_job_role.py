"""Gold layer: job role dimension (role with its department)."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

GOLD_EMPLOYEE_TABLE = "hr_catalog.job_elt.gold_employee"


@dp.materialized_view(
    name="hr_catalog.job_elt.gold_dim_job_role",
    comment="Gold layer - job role dimension (job role and its department).",
)
def gold_dim_job_role():
    """One row per distinct job role / department pair."""
    return (
        spark.read.table(GOLD_EMPLOYEE_TABLE)
        .where(F.col("job_role").isNotNull())
        .select("job_role", "department")
        .distinct()
    )
