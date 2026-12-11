# HR Attrition Dashboard – Power BI Build Guide

This guide explains how to build and use the five-page HR attrition dashboard in Power BI Desktop. It is organized around the main steps, from setting up the data model to building the report and resolving common issues.

---

## 1. Data Model (Fact Table, Dimensions, and Relationships)

The report uses a **star schema**. This means there is one main employee table (the fact table) and two supporting tables (dimension tables) that help organize and filter employee information.

### Data model overview

```text
 dim_department                       dim_job_role
 ┌────────────────┐                   ┌────────────────┐
 │ department     │                   │ job_role       │
 └────────┬───────┘                   │ department     │
          │ 1                         └────────┬───────┘
          │                                    │ 1
          ▼ *                                  ▼ *
 ┌──────────────────────────────────────────────────────┐
 │ employee  (fact table)                               │
 │ employee_id · department · job_role · attrition_flag │
 │ bands and _sort columns · scores · labels            │
 └──────────────────────────────────────────────────────┘
```

### Tables and their purposes

| Table            | Type            | What it contains                                                                                                                                           |
| ---------------- | --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `employee`       | Fact table      | One row per employee. It contains employee information, scores, `attrition_flag`, bands, and category labels. All measures are calculated from this table. |
| `dim_department` | Dimension table | One row for each department.                                                                                                                               |
| `dim_job_role`   | Dimension table | One row for each job role, together with its department.                                                                                                   |

Only department and job role have separate dimension tables. Job level, work mode, and the band columns have a limited number of possible values, so they remain as columns in `employee`.

### Relationships

In Power BI's **Model view**, create these two relationships:

| One side (dimension table)   | Many side (employee table) |
| ---------------------------- | -------------------------- |
| `dim_department[department]` | `employee[department]`     |
| `dim_job_role[job_role]`     | `employee[job_role]`       |

Both relationships must be **one-to-many** with a **single filter direction**. In practical terms, selecting a department such as "Sales" filters the employee records, and the measures and visuals update to match that selection.

Important setup notes:

- Do **not** create a relationship between `dim_department` and `dim_job_role`. That would create a second filtering path to the employee table and could make filtering ambiguous.
- In the `employee` table, right-click `department` and `job_role`, then select **Hide in report view**. Use the corresponding columns from the dimension tables in slicers and chart axes instead.

---

## 2. Hierarchy

A hierarchy lets report viewers move from a higher-level group to a more detailed group. In this report, viewers can start with a department and drill down to the job roles within it.

### Department > Job role

```text
Department > Job role
├── Customer Support
│   ├── Support Team Lead
│   └── Support Specialist
├── Sales
│   └── ...
└── ...
```

### Create the hierarchy

1. In the **Data** pane, open `dim_job_role`. This table contains both `department` and `job_role`.
2. Right-click `department` and select **Create hierarchy**.
3. Drag `job_role` into the new hierarchy.
4. Rename the hierarchy `Department > Job role`.

Use this hierarchy in visuals when viewers need to see department-level results first and then explore individual job roles.

---

## 3. Measures or KPIs

Measures are calculations that Power BI performs when the report is viewed. They respond to the current filters and slicers.

For example, **Attrition Rate** can show the overall company rate on a card. When a department is selected, the same measure shows that department's rate.

### Create a measures table

Create an empty table named `_Measures` using **Enter data**. Do not add any rows. Add the following measures to that table.

### DAX measures

```dax
-- Headcount and attrition
Total Employees = COUNTROWS(employee)

Attrition Count = SUM(employee[attrition_flag])

Attrition Rate = DIVIDE([Attrition Count], [Total Employees])

Overall Attrition Rate =
CALCULATE(
    [Attrition Rate],
    REMOVEFILTERS(employee),
    REMOVEFILTERS(dim_department),
    REMOVEFILTERS(dim_job_role)
)

Attrition Rate vs Overall = [Attrition Rate] - [Overall Attrition Rate]

-- Compensation and career
Average Monthly Income = AVERAGE(employee[monthly_income])
Average Salary Hike % = AVERAGE(employee[salary_hike_pct])
Average Years at Company = AVERAGE(employee[years_at_company])
Average Years Since Promotion = AVERAGE(employee[years_since_promotion])

-- Engagement and wellbeing
Average Engagement = AVERAGE(employee[engagement_score])
Average Burnout = AVERAGE(employee[burnout_score])
Average Manager Support = AVERAGE(employee[manager_support_score])
Average Work-Life Balance = AVERAGE(employee[work_life_balance_score])
Average Overtime Hours = AVERAGE(employee[overtime_hours_per_week])

-- AI
Average AI Job Risk = AVERAGE(employee[perceived_ai_job_risk])

AI Tool Users % =
DIVIDE(
    CALCULATE([Total Employees], employee[ai_tool_usage] = "Uses AI tools"),
    [Total Employees]
)

High AI Risk % =
DIVIDE(
    CALCULATE([Total Employees], employee[ai_risk_band] = "High (7+)"),
    [Total Employees]
)

-- Interpretation aid
Small Group Note = IF([Total Employees] < 50, "Small group: interpret with care", BLANK())
```

### What the key measures mean

| Measure                           | Meaning                                                                                                                         |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Total Employees**               | Number of employee records in the current selection.                                                                            |
| **Attrition Count**               | Number of employees who left, based on `attrition_flag`.                                                                        |
| **Attrition Rate**                | Attrition count divided by total employees in the current selection.                                                            |
| **Overall Attrition Rate**        | Company-wide attrition rate, with employee, department, and job-role filters removed. It is used as the company baseline.       |
| **Attrition Rate vs Overall**     | Difference between the selected group's attrition rate and the company-wide rate.                                               |
| **Average Monthly Income**        | Average monthly income of employees in the current selection.                                                                   |
| **Average Salary Hike %**         | Average salary hike percentage in the current selection.                                                                        |
| **Average Years at Company**      | Average employee tenure.                                                                                                        |
| **Average Years Since Promotion** | Average time since employees' last promotion.                                                                                   |
| **Average Engagement**            | Average engagement score.                                                                                                       |
| **Average Burnout**               | Average burnout score.                                                                                                          |
| **Average Manager Support**       | Average manager support score.                                                                                                  |
| **Average Work-Life Balance**     | Average work-life balance score.                                                                                                |
| **Average Overtime Hours**        | Average overtime hours per week.                                                                                                |
| **Average AI Job Risk**           | Average perceived risk of AI affecting or replacing employees' jobs.                                                            |
| **AI Tool Users %**               | Share of employees whose `ai_tool_usage` value is `"Uses AI tools"`.                                                            |
| **High AI Risk %**                | Share of employees whose AI risk band is `"High (7+)"`.                                                                         |
| **Small Group Note**              | Displays "Small group: interpret with care" when the current group has fewer than 50 employees. Otherwise, it displays nothing. |

---

## 4. Value Formatting (Percentages and Comparison Format)

Power BI calculations may return decimal values even when the result represents a percentage. Formatting changes how the value is displayed; it does not change the underlying calculation.

### Format percentage measures

Attrition rate is calculated using counts:

```text
Attrition Count  ÷  Total Employees  =  Attrition Rate
      895                5,000               0.179
                                               │
                                      Percentage format
                                               ▼
                                             17.9%
```

The `Overall Attrition Rate` measure repeats the attrition-rate calculation after removing the relevant filters. This makes it the company-wide baseline for comparison.

Rates should be calculated from counts. Do not store or average pre-calculated attrition rates, because groups can have different numbers of employees.

In Power BI, select each measure and apply:

**Measure tools → Format → Percentage**

Set the number of decimal places to **1** for these measures:

- `Attrition Rate`
- `Overall Attrition Rate`
- `AI Tool Users %`
- `High AI Risk %`

### Format the comparison against the overall rate

The `Attrition Rate vs Overall` measure shows the difference between a selected group's attrition rate and the company-wide rate.

Use this custom format:

```text
+0.0%;-0.0%;0.0%
positive; negative; zero
```

The three sections control how positive, negative, and zero values appear.

| Actual value | Format section used | Displayed value |
| ------------ | ------------------- | --------------- |
| `0.062`      | Positive            | `+6.2%`         |
| `-0.031`     | Negative            | `-3.1%`         |
| `0`          | Zero                | `0.0%`          |

For example, `+6.2%` means the selected group's attrition rate is **6.2 percentage points higher** than the company-wide rate.

To apply the format:

1. Select **Attrition Rate vs Overall**.
2. In **Measure tools**, find the **Format** box.
3. Enter `+0.0%;-0.0%;0.0%`.
4. Press Enter.

---

## 5. Numeric and Boolean Values -> Categories

Some values are easier for report viewers to understand when they are displayed as words instead of numeric codes.

### Job level and performance rating

The numeric codes are translated into readable category labels. Use the category columns in slicers, chart axes, and other report visuals. Keep the original numeric columns because they are used to sort the labels in the correct order.

| Numeric code | Job level category | Performance rating category |
| ------------ | ------------------ | --------------------------- |
| `1`          | Entry-level        | Poor                        |
| `2`          | Junior             | Below Expectations          |
| `3`          | Mid-level          | Meets Expectations          |
| `4`          | Senior             | Exceeds Expectations        |
| `5`          | Executive          | Outstanding                 |

The resulting columns are:

- `job_level_category`
- `performance_rating_category`

---

## 6. Categorical and Boolean Values -> Numeric

Numeric values are useful for calculations, totals, and KPI measures. In this report, the employee fact table includes `attrition_flag`, which is summed to calculate the number of employees who left:

```dax
Attrition Count = SUM(employee[attrition_flag])
```

The report also uses the readable `employee[attrition]` category (`"Yes"` or `"No"`) as the legend or row label in visuals that compare employees who left with those who stayed.

Convert the readable `attrition` category into the numeric `attrition_flag` field using this mapping:

| `attrition` | `attrition_flag` |
| ----------- | ---------------: |
| Yes         |                1 |
| No          |                0 |

---

## 7. Numeric -> Numeric Bands and `_sort` Columns

A band groups a range of numeric values into a smaller set of readable categories. This makes it easier to compare attrition across groups, such as age ranges, income ranges, or engagement levels.

Each band also has a matching numeric `_sort` column. The sort column keeps the categories in their intended order instead of alphabetical order.

### Example: creating a band

```text
age = 29  ───►  age_band = 25-34  ───►  age_band_sort = 2
```

### Band definitions

The following table lists the source column and its band categories, from lowest to highest.

| Band column              | Original numeric field    | Categories, lowest to highest                    |
| ------------------------ | ------------------------- | ------------------------------------------------ |
| `age_band`               | `age`                     | Under 25 · 25-34 · 35-44 · 45-54 · 55+           |
| `tenure_band`            | `years_at_company`        | Under 2 yrs · 2-4 yrs · 5-9 yrs · 10+ yrs        |
| `income_band`            | `monthly_income`          | Under 3,000 · 3,000-5,999 · 6,000-8,999 · 9,000+ |
| `salary_hike_band`       | `salary_hike_pct`         | Under 8% · 8-11.9% · 12-15.9% · 16%+             |
| `promotion_band`         | `years_since_promotion`   | Under 1 yr · 1-2 yrs · 3-4 yrs · 5+ yrs          |
| `overtime_band`          | `overtime_hours_per_week` | Under 5 hrs · 5-9 hrs · 10+ hrs                  |
| `engagement_band`        | Engagement score          | Low (<4) · Medium (4-6.9) · High (7+)            |
| `manager_support_band`   | Manager support score     | Low (<4) · Medium (4-6.9) · High (7+)            |
| `work_life_balance_band` | Work-life balance score   | Low (<4) · Medium (4-6.9) · High (7+)            |
| `ai_risk_band`           | AI job risk score         | Low (<4) · Medium (4-6.9) · High (7+)            |
| `burnout_band`           | `burnout_score`           | Low (<3) · Medium (3-5.9) · High (6+)            |

### Why the `_sort` column is needed

Text categories are often sorted alphabetically by default. That can put the categories in an order that does not make sense for numeric ranges.

For example, a tenure band may appear in this order without a sort column:

| Position | Default text order | Intended order using `tenure_band_sort` |
| -------- | ------------------ | --------------------------------------- |
| 1        | 10+ yrs            | Under 2 yrs                             |
| 2        | 2-4 yrs            | 2-4 yrs                                 |
| 3        | 5-9 yrs            | 5-9 yrs                                 |
| 4        | Under 2 yrs        | 10+ yrs                                 |

### Set the sort order in Power BI

Set the sort order for each band column once. The visuals that use that column will then follow the defined order.

1. In the **Data** pane, select a band column, such as `income_band`.
2. Open **Column tools → Sort by column**.
3. Select the matching sort column, such as `income_band_sort`.
4. Repeat for every band column. Each band should be sorted by the column with the same name followed by `_sort`.

The category columns below use their original numeric code for sorting instead of a `_sort` column:

| Category column               | Sort by              |
| ----------------------------- | -------------------- |
| `job_level_category`          | `job_level`          |
| `performance_rating_category` | `performance_rating` |

---

## 8. Building the Report

This section explains the common Power BI terms and the steps used repeatedly when creating visuals.

### Common terms

| Term        | Meaning                                                                                                                      |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **Visual**  | One chart, card, table, matrix, or slicer on a report page.                                                                  |
| **Field**   | A column from a table in the **Data** pane, such as `employee[income_band]`.                                                 |
| **Measure** | A calculation in `_Measures` (shown with a calculator icon), such as **Attrition Rate**.                                     |
| **Wells**   | The boxes under **Visualizations**—such as X-axis, Y-axis, Values, Legend, and Tooltips—where you place fields and measures. |
| **Slicer**  | An on-page filter that lets viewers choose a department, job level, work mode, and so on.                                    |

As a general rule:

- Put fields that group the data (such as department, job level, and bands) on an axis or in Rows.
- Put measures (calculations) in Values or on the value axis.

### Common steps for creating and formatting visuals

**Add a visual**

1. Click an empty area of the report page.
2. Choose a visual type under **Visualizations**.
3. Drag the required fields and measures into the visual's wells.

**Change the visual type**

Select the visual and choose a different type under **Visualizations**. The fields already assigned to it stay in place.

**Sort a visual**

Hover over the visual, select **… (More options)**, choose **Sort axis**, select the field, and choose **Sort descending**.

**Add tooltip details**

Drag the measure you want viewers to see into the **Tooltips** well.

**Add background colour to a matrix column**

1. Open **Format → Cell elements**.
2. Select the column in the **Series** dropdown.
3. Turn on **Background color**.
4. Select **fx**.
5. Set **Format style** to **Gradient** and **Based on** to the same column.

This applies the colour formatting to the selected column while leaving the other columns plain.

**Add data bars to a matrix column**

Open **Format → Cell elements**, select the column in **Series**, and turn on **Data bars**.

**Add a reference line**

Open the **Analytics** pane, select **Constant line → Add line**, select **fx**, choose **Based on field**, and select the measure to use for the line.

### Slicers used across the report

Place these three slicers at the top of every report page:

| Slicer     | Field                          | Table type      |
| ---------- | ------------------------------ | --------------- |
| Department | `dim_department[department]`   | Dimension table |
| Job level  | `employee[job_level_category]` | Fact table      |
| Work mode  | `employee[work_mode]`          | Fact table      |

To create consistent slicers across all five pages:

1. Build the three slicers on page 1.
2. Select all three slicers using **Ctrl+click**.
3. Copy them with **Ctrl+C**.
4. Open pages 2 to 5 and paste with **Ctrl+V**. They will appear in the same position.
5. Open **View → Sync slicers** to make selections apply across pages.

---

## 9. Business Questions and Pages

The dashboard has five pages. Each page answers a different set of HR questions. The tables below list the visuals to create and the fields or measures to place in each visual.

### Page 1 – HR Executive Overview

**Business question:** How many employees do we have, how many left, and which departments lose the most employees?

| #   | Visual                       | Type          | Fields and setup                                                              |
| --- | ---------------------------- | ------------- | ----------------------------------------------------------------------------- |
| 1   | Total employees              | Card          | **Total Employees**                                                           |
| 2   | Employees who left           | Card          | **Attrition Count**                                                           |
| 3   | Attrition rate               | Card          | **Attrition Rate**                                                            |
| 4   | Average income               | Card          | **Average Monthly Income**                                                    |
| 5   | Average engagement           | Card          | **Average Engagement**                                                        |
| 6   | Attrition rate by department | Clustered bar | Y-axis: `Department > Job role`. X-axis: **Attrition Rate**. Sort descending. |
| 7   | Left vs stayed               | Donut         | Legend: `employee[attrition]`. Values: **Total Employees**.                   |

Additional setup and interpretation:

- Visual 6 can drill down to job roles using the **Expand all down one level** icon (the forked arrow). Use the up arrow to return to the department level.
- An optional reference line can be added to visual 6 using **Overall Attrition Rate**.

### Page 2 – Department & Job Role

**Business question:** Which departments and job roles have the highest attrition, and how many employees are in each group?

| #   | Visual                         | Type          | Fields and setup                                                                                                                                                                                  |
| --- | ------------------------------ | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Attrition rate by job role     | Clustered bar | Y-axis: `dim_job_role[job_role]`. X-axis: **Attrition Rate**. Tooltips: **Total Employees**, **Attrition Rate vs Overall**, and **Small Group Note**. Sort descending.                            |
| 2   | Headcount by department        | Clustered bar | Y-axis: `dim_department[department]`. X-axis: **Total Employees**. Sort descending.                                                                                                               |
| 3   | Department and job role detail | Matrix        | Rows: `Department > Job role`. Values: **Total Employees**, **Attrition Count**, **Attrition Rate**, and **Attrition Rate vs Overall**. Apply background colour to the **Attrition Rate** column. |

Additional setup and interpretation:

- Apply colour formatting only to **Attrition Rate**. **Attrition Rate vs Overall** already shows the difference as a signed number; adding a second colour scale can make the table harder to read.
- **Small Group Note** appears when a group has fewer than 50 employees. Attrition rates in small groups can change significantly with only a few employees, so interpret them carefully.

### Page 3 – Engagement & Wellbeing

**Business question:** Do employees who leave tend to have lower engagement, higher burnout, less manager support, worse work-life balance, or more overtime?

| #   | Visual                             | Type             | Fields and setup                                                                                                                                                |
| --- | ---------------------------------- | ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Attrition by engagement            | Clustered column | X-axis: `employee[engagement_band]`. Y-axis: **Attrition Rate**.                                                                                                |
| 2   | Attrition by burnout               | Clustered column | X-axis: `employee[burnout_band]`. Y-axis: **Attrition Rate**.                                                                                                   |
| 3   | Attrition by manager support       | Clustered column | X-axis: `employee[manager_support_band]`. Y-axis: **Attrition Rate**.                                                                                           |
| 4   | Attrition by work-life balance     | Clustered column | X-axis: `employee[work_life_balance_band]`. Y-axis: **Attrition Rate**.                                                                                         |
| 5   | Attrition by overtime              | Clustered column | X-axis: `employee[overtime_band]`. Y-axis: **Attrition Rate**.                                                                                                  |
| 6   | Left vs stayed comparison          | Table            | `employee[attrition]`, **Average Engagement**, **Average Burnout**, **Average Manager Support**, **Average Work-Life Balance**, and **Average Overtime Hours**. |
| 7   | Overtime vs engagement by job role | Scatter          | X-axis: **Average Overtime Hours**. Y-axis: **Average Engagement**. Values: `dim_job_role[job_role]`. Size: **Total Employees**.                                |

### Page 4 – Compensation & Career Growth

**Business question:** Is attrition related to pay, pay raises, job level, time at the company, or time since the last promotion?

| #   | Visual                            | Type             | Fields and setup                                                                                                                                   |
| --- | --------------------------------- | ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Attrition by income               | Clustered column | X-axis: `employee[income_band]`. Y-axis: **Attrition Rate**.                                                                                       |
| 2   | Attrition by salary hike          | Clustered column | X-axis: `employee[salary_hike_band]`. Y-axis: **Attrition Rate**.                                                                                  |
| 3   | Attrition by time since promotion | Clustered column | X-axis: `employee[promotion_band]`. Y-axis: **Attrition Rate**.                                                                                    |
| 4   | Attrition by job level            | Clustered column | X-axis: `employee[job_level_category]`. Y-axis: **Attrition Rate**.                                                                                |
| 5   | Attrition by tenure               | Clustered column | X-axis: `employee[tenure_band]`. Y-axis: **Attrition Rate**.                                                                                       |
| 6   | Left vs stayed comparison         | Table            | `employee[attrition]`, **Average Monthly Income**, **Average Salary Hike %**, **Average Years Since Promotion**, and **Average Years at Company**. |

Interpretation note:

Income generally rises with job level, while attrition falls with job level. This means an income pattern may partly reflect differences in job level. Review the income visual (visual 1) together with the job-level visual (visual 4).

### Page 5 – AI & Future Workforce Risk

**Business question:** How concerned are employees about AI replacing their jobs, where is concern highest, how widely are AI tools used, and is any of this related to attrition?

| #   | Visual                                | Type             | Fields and setup                                                                                                                                                                                                                                                                                  |
| --- | ------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Share with high AI risk               | Card             | **High AI Risk %**                                                                                                                                                                                                                                                                                |
| 2   | Share using AI tools                  | Card             | **AI Tool Users %**                                                                                                                                                                                                                                                                               |
| 3   | AI summary by department              | Matrix           | Rows: `dim_department[department]`. Values: **Total Employees**, **Attrition Rate**, **Average AI Job Risk**, **High AI Risk %**, and **AI Tool Users %**. Leave **Columns** empty. Add data bars to **Average AI Job Risk** and **High AI Risk %**. Sort by **Average AI Job Risk**, descending. |
| 4   | Attrition by AI job risk              | Clustered column | X-axis: `employee[ai_risk_band]`. Y-axis: **Attrition Rate**.                                                                                                                                                                                                                                     |
| 5   | Attrition by AI tool usage            | Clustered column | X-axis: `employee[ai_tool_usage]`. Y-axis: **Attrition Rate**.                                                                                                                                                                                                                                    |
| 6   | Engagement vs AI job risk by job role | Scatter          | X-axis: **Average AI Job Risk**. Y-axis: **Average Engagement**. Values: `dim_job_role[job_role]`. Size: **Total Employees**.                                                                                                                                                                     |

Additional setup and interpretation:

- Leave the matrix **Columns** well empty. Splitting the matrix by `ai_tool_usage` doubles its width and causes **AI Tool Users %** to show 100% and 0%.
- **High AI Risk %** is the share of employees with a perceived AI job risk score of 7 or higher. It shows how many employees are in the high-risk group, which an average score alone would not show.
- **Average AI Job Risk** is a score out of 10. The other measures in the matrix are percentages, so they can be displayed side by side in the matrix rather than sharing one chart axis.

---

## 10. Troubleshooting

| Problem                                             | What to do                                                                                                                                             |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| A rate shows `0.179` instead of `17.9%`.            | Apply percentage formatting to the measure. See **Value Formatting**.                                                                                  |
| Bands or job levels appear in the wrong order.      | Set **Sort by column** for the band or category column, then sort the visual axis by that field. See **Numeric -> Numeric Bands and `_sort` Columns**. |
| A visual does not respond to the department slicer. | Use `dim_department[department]` or `dim_job_role[job_role]` in the visual, not the hidden department or job-role columns in `employee`.               |
| The `Department > Job role` hierarchy is missing.   | Recreate the hierarchy inside `dim_job_role`. See **Hierarchy**.                                                                                       |
| A card shows a smaller number than expected.        | A slicer may be active. Clear the slicer selection using its eraser icon.                                                                              |
