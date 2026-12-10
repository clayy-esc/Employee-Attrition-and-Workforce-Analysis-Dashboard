"""Silver layer - cleaned, deduplicated employee data with category mappings."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

BRONZE_TABLE = "hr_catalog.hr_etl.bronze_employee"

# String columns to trim (empty strings become NULL)
STRING_COLUMNS = [
    "gender",
    "marital_status",
    "education_level",
    "department",
    "job_role",
    "work_mode",
    "attrition",
]

# Numeric columns to round and cast to int
INT_ROUND_COLUMNS = [
    "years_at_company",
    "total_working_years",
    "years_since_promotion",
    "overtime_hours_per_week",
]


@dp.materialized_view(
    name="hr_catalog.hr_etl.silver_employee",
    comment="Silver layer - cleaned, deduplicated employee data with normalized values and category mappings.",
)
@dp.expect_or_drop("valid_employee_id", "employee_id IS NOT NULL")
@dp.expect("valid_attrition", "attrition IS NULL OR attrition IN ('Yes', 'No')")
def silver_employee():
    """Clean the bronze data - fix impossible tenure, dedupe, trim, normalize, and map categories."""
    df = spark.read.table(BRONZE_TABLE).drop("_ingested_at", "_source_file")

    # 1. Fix impossible tenure: total working years cannot be less than years
    # at the company. Where violated, use years at company and reset the
    # (impossible) number of prior companies. Mark rows first so both fixes use
    # the original values.
    df = (
        df.withColumn(
            "_invalid_tenure",
            F.col("years_at_company") > F.col("total_working_years"),
        )
        .withColumn(
            "total_working_years",
            F.when(F.col("_invalid_tenure"), F.col("years_at_company"))
            .otherwise(F.col("total_working_years")),
        )
        .withColumn(
            "num_prior_companies",
            F.when(F.col("_invalid_tenure"), F.lit(0))
            .otherwise(F.col("num_prior_companies")),
        )
        .drop("_invalid_tenure")
    )

    # 2. Deduplicate by employee_id
    df = df.dropDuplicates(["employee_id"])

    # 3. Trim strings; empty strings become NULL
    for col_name in STRING_COLUMNS:
        trimmed = F.trim(F.col(col_name))
        df = df.withColumn(
            col_name, F.when(trimmed == "", None).otherwise(trimmed)
        )

    # 4. Normalize attrition casing (e.g. 'yes' -> 'Yes')
    df = df.withColumn("attrition", F.initcap(F.col("attrition")))

    # 5. Round and cast years/overtime columns to int
    for col_name in INT_ROUND_COLUMNS:
        df = df.withColumn(col_name, F.round(F.col(col_name)).cast("int"))

    # 6. Category mappings for job level and performance rating
    df = df.withColumn(
        "job_level_category",
        F.when(F.col("job_level") == 1, "Entry-level")
        .when(F.col("job_level") == 2, "Junior")
        .when(F.col("job_level") == 3, "Mid-level")
        .when(F.col("job_level") == 4, "Senior")
        .when(F.col("job_level") == 5, "Executive"),
    ).withColumn(
        "performance_rating_category",
        F.when(F.col("performance_rating") == 1, "Poor")
        .when(F.col("performance_rating") == 2, "Below Expectations")
        .when(F.col("performance_rating") == 3, "Meets Expectations")
        .when(F.col("performance_rating") == 4, "Exceeds Expectations")
        .when(F.col("performance_rating") == 5, "Outstanding"),
    )

    return df
