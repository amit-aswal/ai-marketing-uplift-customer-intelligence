# Phase 3: ETL and Clean Analytical Layer

## Objective

The objective of this phase is to build a clean analytical layer for the Criteo Uplift Dataset.

Phase 2 validated the dataset and created a balanced sample. Phase 3 creates a larger natural random sample, cleans it, validates it, saves it as Parquet, and builds a DuckDB database for SQL analysis.

This phase prepares the data for:

- SQL analysis
- Exploratory Data Analysis
- A/B testing
- Hypothesis testing
- Machine learning
- Uplift modeling
- Power BI dashboard
- Streamlit app
- Automated reporting

## ETL Meaning

ETL means Extract, Transform, and Load.

| Step | Meaning in this project |
|---|---|
| Extract | Load Criteo Uplift dataset from Hugging Face |
| Transform | Clean data types, validate columns, remove missing values, remove duplicates |
| Load | Save clean data in Parquet and DuckDB |

## Why ETL Is Required

Raw data should not be used directly for analysis or modeling.

ETL is required because it ensures:

- required columns exist
- binary columns contain only 0 and 1
- numeric features have correct data types
- missing values are handled
- duplicate rows are removed
- data is saved in an efficient format
- SQL queries can run smoothly

## Tech Stack Used

| Tool | Purpose |
|---|---|
| Hugging Face Datasets | Source dataset loading |
| Pandas | Cleaning and validation |
| NumPy | Random sampling |
| Parquet | Efficient columnar storage |
| PyArrow | Parquet backend |
| DuckDB | Local SQL database |
| CSV | Small GitHub-readable preview |

## Why DuckDB and Parquet Are Used

The dataset has nearly 14 million rows. Loading the full dataset into pandas repeatedly is not efficient.

DuckDB and Parquet are used because they are fast for local analytical workflows.

Benefits:

- faster SQL queries
- no heavy database server required
- works well on a laptop
- reads Parquet directly
- useful for Power BI and dashboard preparation

## Why Spark Is Not Used Yet

Apache Spark is useful for distributed processing when data is too large for one machine or when cloud processing is required.

For this project stage, DuckDB and Parquet are enough because:

- workflow is local
- dataset can be sampled and stored efficiently
- DuckDB handles analytical queries well
- Spark would add unnecessary complexity at this stage

Spark can be added later as an optional advanced/cloud version.

## Extract Step

The dataset is loaded from Hugging Face using the dataset ID:

criteo/criteo-uplift

The full dataset contains:

| Metric | Value |
|---|---:|
| Full dataset rows | 13,979,592 |
| Columns | 16 |

## Sampling Strategy

Phase 3 uses a natural random sample of 500,000 rows from the full dataset.

A natural random sample is used because it keeps the original treatment/control distribution.

This is important for realistic EDA and campaign analysis.

## Difference Between Phase 2 and Phase 3 Sampling

| Phase | Sample Type | Purpose |
|---|---|---|
| Phase 2 | Balanced sample | Dataset validation and checking both groups |
| Phase 3 | Natural random sample | Realistic ETL, SQL analysis, and campaign overview |

## Transform Step

The cleaning script performs these steps:

1. Keeps required columns only.
2. Converts f0 to f11 into float32.
3. Converts treatment, conversion, visit, exposure into int8.
4. Drops rows with missing required values.
5. Removes duplicate rows.
6. Adds row_id for local tracking.
7. Validates binary columns.
8. Creates quality reports.

## Required Columns

| Column | Meaning |
|---|---|
| f0 to f11 | Anonymized numeric user/context features |
| treatment | 1 = treatment group, 0 = control group |
| conversion | 1 = converted, 0 = not converted |
| visit | 1 = visited, 0 = did not visit |
| exposure | 1 = exposed to ad, 0 = not exposed |

## Cleaned Dataset Result

| Metric | Value |
|---|---:|
| Natural sample rows requested | 500,000 |
| Final cleaned rows | 500,000 |
| Columns after cleaning | 17 |
| DuckDB table rows | 500,000 |

The final cleaned dataset has 17 columns because one new column was added:

| New Column | Purpose |
|---|---|
| row_id | Local row identifier for tracking and SQL queries |

## A/B Readiness Summary

| Group | Rows | Conversion Rate | Visit Rate | Exposure Rate |
|---|---:|---:|---:|---:|
| Control group | 74,817 | 0.001954 | 0.036798 | 0.000000 |
| Treatment group | 425,183 | 0.003126 | 0.048996 | 0.036336 |

## Binary Column Validation

| Column | Valid Values | Status |
|---|---|---|
| treatment | 0, 1 | Valid |
| conversion | 0, 1 | Valid |
| visit | 0, 1 | Valid |
| exposure | 0, 1 | Valid |

## Important Interpretation

This phase does not prove campaign success.

The higher treatment conversion rate is only an early readiness signal.

Actual campaign impact will be tested later using:

- conversion lift
- visit lift
- statistical significance
- confidence intervals
- p-value
- business interpretation

## Files Created

| File | Purpose | GitHub Status |
|---|---|---|
| src/etl/build_criteo_analytical_layer.py | ETL pipeline script | Committed |
| data/samples/criteo_etl_preview_100.csv | Small preview sample | Committed |
| data/processed/criteo/criteo_analytical_sample.parquet | Clean analytical data | Local only |
| data/processed/criteo/criteo_marketing.duckdb | DuckDB database | Local only |
| data/processed/criteo/criteo_etl_quality_report.csv | Column quality report | Local only |
| data/processed/criteo/criteo_binary_validation_report.csv | Binary validation report | Local only |
| data/processed/criteo/criteo_ab_readiness_summary.csv | A/B readiness summary | Local only |

## DuckDB Table Created

Table name:

criteo_events

This table will be used in the next phase for SQL analysis.

## DuckDB View Created

View name:

ab_readiness_summary

This view gives treatment/control group-level rates.

## Why Processed Files Are Not Pushed to GitHub

Processed files are ignored because they can become large.

Only small sample files and code are pushed to GitHub.

This keeps the repository clean and professional.

## Next Phase

Phase 4 will focus on SQL-based EDA.

Phase 4 will answer:

- How many users are in treatment and control?
- What is the conversion rate by group?
- What is the visit rate by group?
- What is the exposure rate?
- What are the basic campaign-level KPIs?
- What do feature distributions look like?
- Which SQL outputs should go into Power BI?


## Duplicate Policy Correction

After reviewing the ETL logic, duplicate-looking rows are now audited but kept.

Reason:

The Criteo dataset does not provide a visible unique user ID. Because of this, exact duplicate-looking rows may still represent different users.

Updated duplicate audit:

| Metric | Value |
|---|---:|
| Duplicate-like rows | 3,036 |
| Duplicate-like row rate | 0.006072 |
| Policy | Audited but kept |

This improves experiment reliability because valid observations are not removed without a confirmed unique identifier.
