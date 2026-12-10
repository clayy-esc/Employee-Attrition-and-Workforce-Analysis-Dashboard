"""

Medallion Architecture (Bronze, Silver, Gold)

catalog                 hr_catalog
schema                  source, bronze, silver, gold
table                   
volume                  source.dataset

"""

CATALOG = 'hr_catalog'
SCHEMAS = ['source', 'bronze', 'silver', 'gold']

SOURCE_VOLUME_SCHEMA = 'source'
SOURCE_VOLUME_NAME = 'dataset'
SOURCE_VOLUME_PATH = f'/Volumes/{CATALOG}/{SOURCE_VOLUME_SCHEMA}/{SOURCE_VOLUME_NAME}'

FILE_NAME = 'human_resources_dataset_2026.csv'
FILE_PATH = f'{SOURCE_VOLUME_PATH}/{FILE_NAME}'

# AWS S3 external table (Alternative)
S3_EMPLOYEE_TABLE = f'{CATALOG}.{SOURCE_VOLUME_SCHEMA}.human_resources_dataset_s3'

# Tables (catalog.schema.table)
BRONZE_EMPLOYEE_TABLE = f'{CATALOG}.bronze.employee'
SILVER_EMPLOYEE_TABLE = f'{CATALOG}.silver.employee'
GOLD_EMPLOYEE_TABLE = f'{CATALOG}.gold.employee'
GOLD_DIM_DEPARTMENT_TABLE = f'{CATALOG}.gold.dim_department'
GOLD_DIM_JOB_ROLE_TABLE = f'{CATALOG}.gold.dim_job_role'