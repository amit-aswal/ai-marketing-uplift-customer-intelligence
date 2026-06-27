# Phase 4: SQL EDA and Campaign KPI Analysis

## Objective

The objective of this phase is to perform SQL-based exploratory data analysis on the cleaned Criteo analytical dataset.

This phase uses the DuckDB database created in Phase 3.

Phase 4 does not perform final statistical testing. It only creates early campaign KPIs and SQL outputs that help understand the dataset before A/B testing.

## Why SQL EDA Is Required

SQL EDA is required because business teams usually work with structured tables and KPIs.

This phase helps answer:

- How many users are in treatment and control groups?
- What is the treatment/control distribution?
- What is the conversion rate by group?
- What is the visit rate by group?
- What is the exposure rate by group?
- What is the early campaign lift?
- Are row IDs clean and unique?
- Are feature summaries available for later modeling?

## Input Data

DuckDB database:

data/processed/criteo/criteo_marketing.duckdb

Main table:

criteo_events

This table was created in Phase 3 from the cleaned Parquet analytical sample.

## Dataset Used For SQL EDA

| Metric | Value |
|---|---:|
| Rows in DuckDB table | 500,000 |
| Unique row IDs | 500,000 |
| Duplicate row IDs | 0 |
| Minimum row ID | 1 |
| Maximum row ID | 500,000 |

## SQL Queries Created

The SQL queries are saved in:

sql/criteo_phase_4_eda_queries.sql

This file is useful because it shows the exact SQL logic used in this phase.

## Outputs Created

| Output File | Purpose |
|---|---|
| data/samples/criteo_table_health_check.csv | Confirms row count and duplicate row ID status |
| data/samples/criteo_treatment_distribution.csv | Shows treatment/control distribution |
| data/samples/criteo_campaign_kpi_summary.csv | Shows conversion and visit KPI lift |
| data/samples/criteo_exposure_diagnostics.csv | Shows exposure-level diagnostics |
| data/samples/criteo_binary_outcome_distribution.csv | Shows binary outcome distributions |
| data/samples/criteo_feature_summary.csv | Shows feature-level summary for f0 to f11 |

Local copies are also saved in:

data/processed/eda

## Table Health Check

| Metric | Value |
|---|---:|
| Total rows | 500,000 |
| Unique row IDs | 500,000 |
| Minimum row ID | 1 |
| Maximum row ID | 500,000 |
| Duplicate row ID count | 0 |

This means the DuckDB table is clean for SQL analysis.

## Treatment Distribution

| Group | Rows | Share |
|---|---:|---:|
| Control group | 74,817 | 14.9634% |
| Treatment group | 425,183 | 85.0366% |

The treatment group is much larger than the control group. This is expected in the Criteo Uplift dataset because the dataset is based on advertising incrementality experiments where most users are in the treatment group.

## Campaign KPI Summary

| Metric | Control Rate | Treatment Rate | Absolute Lift | Relative Lift | Incremental Events per 100K Users |
|---|---:|---:|---:|---:|---:|
| Conversion | 0.001954 | 0.003126 | 0.001172 | 59.0909% | 115.31 |
| Visit | 0.036798 | 0.048996 | 0.012198 | 32.4308% | 1191.61 |

## Business Meaning of Conversion KPI

Conversion is the main business success metric.

In this EDA sample:

- Control conversion rate is 0.001954.
- Treatment conversion rate is 0.003126.
- Absolute conversion lift is 0.001172.
- This means treatment users converted at a higher rate than control users in the sample.

In simple business terms, for every 100,000 users, the treatment group shows about 117 extra conversions compared with the control group.

## Business Meaning of Visit KPI

Visit is a secondary engagement metric.

In this EDA sample:

- Control visit rate is 0.036798.
- Treatment visit rate is 0.048996.
- Absolute visit lift is 0.012198.
- This means treatment users visited at a higher rate than control users in the sample.

In simple business terms, for every 100,000 users, the treatment group shows about 1,220 extra visits compared with the control group.

## Important Caution

This phase does not prove that the campaign is statistically successful.

The results show early KPI differences only.

Phase 5 will test whether these differences are statistically significant using:

- two-proportion z-test
- confidence interval
- p-value
- absolute lift
- relative lift
- business interpretation

## Why Exposure Diagnostics Are Included

The dataset contains both treatment and exposure.

Treatment means the user was assigned to the campaign treatment group.

Exposure means the user was actually exposed to an ad.

These are not the same thing.

For clean experiment analysis, treatment is used as the main A/B testing variable.

Exposure is used for diagnostic checks because not every treated user is necessarily exposed.

## Feature Summary

The feature summary file contains descriptive statistics for f0 to f11.

These features are anonymized numeric user/context features.

The feature summary is useful for:

- understanding value ranges
- identifying unusual distributions
- preparing ML features
- checking whether scaling may be needed later
- selecting features for modeling

## Files Committed to GitHub

Small CSV outputs are committed to GitHub because they are readable and useful for recruiter review.

Large processed files are not committed.

Committed files include:

- SQL EDA script
- SQL query file
- sample CSV outputs
- Phase 4 documentation
- updated README

## Files Not Committed

Large local files remain ignored:

- data/processed/criteo/criteo_marketing.duckdb
- data/processed/criteo/criteo_analytical_sample.parquet
- data/processed/eda/*.csv

These files can be recreated anytime by running Phase 3 and Phase 4 scripts.

## Phase 4 Conclusion

Phase 4 successfully created SQL-based campaign KPI outputs.

The treatment group shows higher conversion and visit rates than the control group in the EDA sample.

However, final campaign impact will only be confirmed in Phase 5 using statistical A/B testing.

## Next Phase

Phase 5 will perform A/B testing and statistical validation.

It will answer:

- Is conversion lift statistically significant?
- Is visit lift statistically significant?
- What is the confidence interval?
- What is the p-value?
- How should the business interpret the result?


## Correction Note

After duplicate-policy correction, Phase 4 SQL EDA was rerun.

Updated table health check:

| Metric | Value |
|---|---:|
| Total rows | 500,000 |
| Unique row IDs | 500,000 |
| Duplicate row ID count | 0 |

Updated campaign KPI summary:

| Metric | Absolute Lift | Incremental Events per 100K Users |
|---|---:|---:|
| Conversion | 0.00115312 | 115.31 |
| Visit | 0.01191606 | 1191.61 |
