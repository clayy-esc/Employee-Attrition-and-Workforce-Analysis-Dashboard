"""Gold layer: department dimension."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

GOLD_EMPLOYEE_TABLE = "hr_catalog.job_elt.gold_employee"


@dp.materialized_view(
    name="hr_catalog.job_elt.gold_dim_department",
    comment="Gold layer - department dimension (one row per department).",
)
def gold_dim_department():
    """One row per distinct department."""
    return (
        spark.read.table(GOLD_EMPLOYEE_TABLE)
        .where(F.col("department").isNotNull())
        .select("department")
        .distinct()
    )
