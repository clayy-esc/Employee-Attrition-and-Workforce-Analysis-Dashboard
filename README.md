# Employee Attrition and Workforce Analysis Pipeline

An end-to-end data engineering and business intelligence project on the Databricks lakehouse. The same HR dataset reaches the lakehouse in two ways, from Amazon S3 and as an uploaded CSV, and is processed through the medallion architecture (Bronze, Silver, Gold) in Unity Catalog. The ELT was first built manually in notebooks, then recreated as a Spark Declarative Pipeline that a Databricks Job runs. The gold tables feed a 5-page Power BI dashboard on attrition and workforce analysis.

## Architecture

<div align="center">

![Data workflow architecture](power%20bi/assets/data_workflow.png)

**_Figure 1: Data workflow architecture_**

</div>

Data moves from an Amazon S3 bucket through a Unity Catalog external location, secured by an AWS IAM role, into the `source`, `bronze`, `silver` and `gold` schemas of the Databricks lakehouse. Power BI reads the gold tables. The Spark Declarative Pipeline starts from the S3 external table, while the manual ELT starts from the CSV uploaded to the `source` volume.

## Dashboard preview

<div align="center">

![Dashboard page 1: Executive Overview](power%20bi/assets/dashboard_p1.png)

**_Page 1: Executive Overview_**

</div>

<div align="center">

![Dashboard page 2: Department & Job Role](power%20bi/assets/dashboard_p2.png)

**_Page 2: Department & Job Role_**

</div>

<div align="center">

![Dashboard page 3: Engagement & Wellbeing](power%20bi/assets/dashboard_p3.png)

**_Page 3: Engagement & Wellbeing_**

</div>

<div align="center">

![Dashboard page 4: Compensation & Career](power%20bi/assets/dashboard_p4.png)

**_Page 4: Compensation & Career_**

</div>

<div align="center">

![Dashboard page 5: AI & Future Workforce](power%20bi/assets/dashboard_p5.png)

**_Page 5: AI & Future Workforce_**

</div>

## Project highlights

- Built a 5-page Power BI dashboard for attrition and workforce analysis. Handled the data formatting and data modelling (a fact table and dimension tables), wrote the KPIs as DAX queries, and used Power Query to validate the transformed data from Databricks.
- Built the data pipeline manually, following the ELT structure, then created a Spark Declarative Pipeline version of that ELT and ran it as a single task in a Databricks Job.
- Ingested the dataset from Amazon S3 with least-privilege IAM rules, loaded it into Unity Catalog tables and processed it through the stages of the medallion architecture. During testing, the manual ELT uses a CSV uploaded to a Unity Catalog volume as its primary source. The Spark Declarative Pipeline uses the AWS S3 external table as its main source.

## Tech stack

| Area                       | Tools                                                                                             |
| -------------------------- | ------------------------------------------------------------------------------------------------- |
| Platform                   | Databricks lakehouse (Free Edition)                                                               |
| Cloud storage and security | Amazon S3, AWS IAM (least-privilege role), Unity Catalog storage credential and external location |
| Governance and storage     | Unity Catalog, Delta Lake, Unity Catalog volume                                                   |
| Architecture               | Medallion (Bronze, Silver, Gold)                                                                  |
| Languages                  | Python, PySpark, SQL (Spark SQL)                                                                  |
| Declarative ELT            | Spark Declarative Pipeline (`executable-ELT-pipeline`)                                                    |
| Orchestration              | Databricks Job (`Job-ELT-pipeline`)                                                            |
| Visualization              | Power BI Desktop, DAX, Power Query                                                                |
| Data modelling             | Fact and dimension tables with many-to-one relationships in Power BI                              |

## Dataset

`human_resources_dataset_2026.csv` holds 5,000 employee records and 29 columns.

| Group                       | Columns                                                                                            |
| --------------------------- | -------------------------------------------------------------------------------------------------- |
| Demographics                | age, gender, marital status, education level                                                       |
| Job                         | department, job role, job level, work mode, years at company, total working years, prior companies |
| Compensation                | monthly income, stock option level, salary hike %                                                  |
| Engagement and wellbeing    | engagement, burnout, manager support, work-life balance, overtime hours                            |
| Performance and development | performance rating, last review score, training hours, years since promotion                       |
| AI                          | uses AI tools at work, perceived AI job risk                                                       |
| Target                      | attrition (Yes / No), about 18% of employees                                                       |

The `eda` notebook found no missing values, no duplicate employee IDs and no scores out of range. The only data issue was 59 records with tenure longer than total working years, which Silver corrects.

## Data ingestion

The two versions of the ELT start from different sources:

| ELT version                | Primary source                                            | Reason                                                                                |
| -------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Manual notebook ELT        | CSV uploaded to the Unity Catalog volume `source.dataset` | The project is in the testing phase, so the file is uploaded directly to the catalog. |
| Spark Declarative Pipeline | AWS S3 external table                                     | S3 is the main source of the declarative pipeline.                                    |

**Ingestion from Amazon S3.** The dataset is stored in an Amazon S3 bucket, and an AWS IAM role with least-privilege access to the bucket lets Databricks read it. In Unity Catalog, the role is registered as a storage credential and the bucket path as an external location. An external table over the bucket is the source of the declarative pipeline. The data is then transformed into tables in Unity Catalog and processed through the Bronze, Silver and Gold stages.

The manual ELT reads the file named in `configs/project_config.py` from the volume.

## Unity Catalog layout

| Level   | Name         | Contents                                                                                                                               |
| ------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| Catalog | `hr_catalog` | the whole project                                                                                                                      |
| Schema  | `source`     | volume `dataset` with the uploaded CSV (source of the manual ELT) and the S3 external table (source of the Spark Declarative Pipeline) |
| Schema  | `bronze`     | `employee`                                                                                                                             |
| Schema  | `silver`     | `employee`                                                                                                                             |
| Schema  | `gold`       | `employee`, `dim_department`, `dim_job_role`                                                                                           |

The notebook tables are managed Delta tables, referenced as `catalog.schema.table`. Their names and paths are defined once in `configs/project_config.py`.

## Manual ELT (notebooks)

**Bronze: raw ingestion** (`bronze_ingestion`)

- Reads the CSV from the volume with an explicit `StructType` schema of 29 columns, not schema inference.
- Adds `_ingested_at` and `_source_file` metadata columns.
- Writes the data unchanged to a Delta table.

**Silver: cleaning and standardization** (`silver_cleaning`)

- Fixes records where `years_at_company` is greater than `total_working_years`, which the EDA found.
- Checks for duplicate `employee_id` values.
- Trims text, converts empty strings to nulls and removes rows with missing text values.
- Standardizes the target column `attrition` to `Yes` / `No`.
- Rounds tenure, promotion and overtime columns to whole numbers.
- Maps numeric codes to categories: `job_level_category` and `performance_rating_category`.

**Gold: model-ready tables** (`gold_analytics`, `gold_dim_department`, `gold_dim_job_role`)

- `employee` is the fact table, with one row per employee. It adds `attrition_flag` (1 = left, 0 = stayed), band columns with matching sort columns, and an `ai_tool_usage` label.
- `dim_department` and `dim_job_role` are the dimension tables for departments and job roles.
- Each notebook checks its own output, for example that the row count matches Silver and `employee_id` is unique.

**Gold contains no KPIs.** It holds only detail and descriptive columns. Counts, rates and averages are calculated as DAX measures in Power BI, so they change with every filter in the report.

## Declarative pipeline

The manual notebook ELT above was recreated as a Spark Declarative Pipeline, `executable-ELT-pipeline`, which the Databricks Job runs. The pipeline reads the AWS S3 external table as its main source and applies the same Bronze, Silver and Gold transformations. It publishes its own tables in a separate Unity Catalog schema, apart from the notebook tables.

## Job orchestration

The Databricks Job `Job-ELT-pipeline` runs the whole ELT as a single task, which starts the Spark Declarative Pipeline. Inside the pipeline, the layers run in this order:

```
Job-ELT-pipeline
└── one task: run the Spark Declarative Pipeline
        Bronze ──► Silver ──► Gold ──┬──► department dimension table
                                     ├──► job role dimension table
                                     └──► employee fact table
```

`project_setup` and `eda` are not part of the job: setup runs once and the EDA is optional.

## Power BI dashboard

The report `employee-attrition-and-workforce-analysis.pbix` is in the `power bi` folder. It is built in Power BI Desktop in Import mode, so refresh it after each ELT run.

### Report pages and business questions

Each of the five pages answers one business question:

| Page                      | Business question                                                                                                                                       |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Executive Overview     | How many employees do we have, how many left, and which departments lose the most?                                                                      |
| 2. Department & Job Role  | Which departments and job roles have the highest attrition, and how big are they?                                                                       |
| 3. Engagement & Wellbeing | Do employees who leave tend to have lower engagement, higher burnout, less manager support, worse work-life balance or more overtime?                   |
| 4. Compensation & Career  | Is attrition related to pay, pay raises, job level, time in the company or time since the last promotion?                                               |
| 5. AI & Future Workforce  | How worried are employees about AI replacing their job, where is the worry highest, how widely are AI tools used, and is any of it linked to attrition? |

### Data model

Power Query connects to Databricks through the Databricks connector and loads three tables from `hr_catalog.gold`. It was also used to validate the transformed data. The saved queries have no transformation steps, because the data is already shaped upstream in the ELT.

| Table            | Rows  | Role                                               |
| ---------------- | ----- | -------------------------------------------------- |
| `employee`       | 5,000 | fact table, one row per employee, 55 columns       |
| `dim_department` | 8     | dimension table of departments                     |
| `dim_job_role`   | 25    | dimension table of job roles with their department |
| `_Measures`      |       | holds the DAX measures                             |

Two relationships connect the fact table to the dimension tables. Both are many-to-one with a single filter direction:

- `employee[department]` to `dim_department[department]`
- `employee[job_role]` to `dim_job_role[job_role]`

### DAX measures

All KPIs are DAX measures in `_Measures`, written in the DAX query view. They respond to every slicer and filter. Rate measures are formatted as percentages with one decimal place.

| Group                    | Measures                                                                                                                |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| Headcount and attrition  | Total Employees, Attrition Count, Retained Employees, Attrition Rate, Overall Attrition Rate, Attrition Rate vs Overall |
| Compensation and career  | Average Monthly Income, Average Salary Hike %, Average Years at Company, Average Years Since Promotion                  |
| Engagement and wellbeing | Average Engagement, Average Burnout, Average Manager Support, Average Work-Life Balance, Average Overtime Hours         |
| AI                       | Average AI Job Risk, AI Tool Users %, High AI Risk %                                                                    |
| Interpretation           | Small Group Note, Caption Top Department                                                                                |

## Project structure

```
.
├── executable-ELT-pipeline/
│   └── transformations/                                 source of the Spark Declarative Pipeline
├── configs/
│   └── project_config.py                                catalog, schema, volume and table names
├── dataset/
│   └── human_resources_dataset_2026.csv                 the raw CSV
├── explorations/
│   └── eda                                              exploratory analysis of the raw CSV
├── power bi/
│   ├── assets/
│   │   ├── data_workflow.png                            architecture diagram
│   │   └── dashboard_p1.png to dashboard_p5.png
│   ├── employee-attrition-and-workforce-analysis.pbix   Power BI report
│   └── dashboard_build_guide.md                         guide for building a dashboard in Power BI
├── setup/
│   └── project_setup                                    creates the catalog, schemas and volume
├── transformations/                                     the manual notebook ELT
│   ├── bronze/
│   │   └── bronze_ingestion
│   ├── silver/
│   │   └── silver_cleaning
│   └── gold/
│       ├── gold_analytics
│       ├── gold_dim_department
│       └── gold_dim_job_role
├── LICENSE
└── README.md
```

## Limitations

- The dataset has no hire, termination or observation dates, so attrition cannot be analysed over time and the project makes no trend claims.
- Attrition is a single Yes / No flag. It does not show when someone left or whether the departure was voluntary.
- All findings are descriptive associations. They do not establish that any factor caused attrition.
- Each run replaces the tables. The notebooks overwrite theirs and the declarative pipeline rebuilds its own, and there is no incremental loading of new data.
