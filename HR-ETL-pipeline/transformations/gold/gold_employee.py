"""Gold layer - enriched employee fact table for attrition and workforce analysis."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_TABLE = "hr_catalog.hr_etl.silver_employee"


def add_band(df, source_col, band_col, cuts, labels):
    """Turn a numeric column into a band label plus a sort column."""
    label_condition = F.when(F.col(source_col).isNull(), F.lit(None).cast("string"))
    sort_condition = F.when(F.col(source_col).isNull(), F.lit(None).cast("int"))

    for i, cut in enumerate(cuts):
        label_condition = label_condition.when(F.col(source_col) < cut, labels[i])
        sort_condition = sort_condition.when(F.col(source_col) < cut, i + 1)

    return (
        df.withColumn(band_col, label_condition.otherwise(labels[-1]))
        .withColumn(f"{band_col}_sort", sort_condition.otherwise(len(labels)))
    )


# source column, new band column, cut points, labels
BANDS = [
    ("age", "age_band", [25, 35, 45, 55], ["Under 25", "25-34", "35-44", "45-54", "55+"]),
    ("years_at_company", "tenure_band", [2, 5, 10], ["Under 2 yrs", "2-4 yrs", "5-9 yrs", "10+ yrs"]),
    ("monthly_income", "income_band", [3000, 6000, 9000], ["Under 3,000", "3,000-5,999", "6,000-8,999", "9,000+"]),
    ("salary_hike_pct", "salary_hike_band", [8, 12, 16], ["Under 8%", "8-11.9%", "12-15.9%", "16%+"]),
    ("years_since_promotion", "promotion_band", [1, 3, 5], ["Under 1 yr", "1-2 yrs", "3-4 yrs", "5+ yrs"]),
    ("overtime_hours_per_week", "overtime_band", [5, 10], ["Under 5 hrs", "5-9 hrs", "10+ hrs"]),
    ("engagement_score", "engagement_band", [4, 7], ["Low (<4)", "Medium (4-6.9)", "High (7+)"]),
    ("burnout_score", "burnout_band", [3, 6], ["Low (<3)", "Medium (3-5.9)", "High (6+)"]),
    ("manager_support_score", "manager_support_band", [4, 7], ["Low (<4)", "Medium (4-6.9)", "High (7+)"]),
    ("work_life_balance_score", "work_life_balance_band", [4, 7], ["Low (<4)", "Medium (4-6.9)", "High (7+)"]),
    ("perceived_ai_job_risk", "ai_risk_band", [4, 7], ["Low (<4)", "Medium (4-6.9)", "High (7+)"]),
]


@dp.materialized_view(
    name="hr_catalog.hr_etl.gold_employee",
    comment="Gold layer - enriched employee fact table with attrition flag, AI tool usage, and 11 banded dimensions.",
)
def gold_employee():
    """Build the main analysis fact table from the cleaned silver data."""
    df = spark.read.table(SILVER_TABLE)

    # 1. Attrition flag (1 = left, 0 = stayed)
    df = df.withColumn(
        "attrition_flag",
        F.when(F.col("attrition") == "Yes", 1).otherwise(0),
    )

    # 2. Bands with a sort column for each
    for source_col, band_col, cuts, labels in BANDS:
        df = add_band(df, source_col, band_col, cuts, labels)

    # 3. AI tool usage label
    df = df.withColumn(
        "ai_tool_usage",
        F.when(F.col("uses_ai_tools_at_work"), "Uses AI tools")
        .when(~F.col("uses_ai_tools_at_work"), "Does not use AI tools"),
    )

    return df
