# Phase 2: Criteo Dataset Audit and Sample Extraction

## Objective

The objective of this phase is to validate the core dataset before doing ETL, cleaning, SQL analysis, A/B testing, or machine learning.

This phase checks whether the dataset is suitable for the project and creates a small balanced sample that can be safely pushed to GitHub for documentation and review.

## Core Dataset

Dataset name: Criteo Uplift Dataset  
Hugging Face dataset ID: criteo/criteo-uplift

## Why This Dataset Is Used

This dataset is selected because it directly matches the business problem of online advertising effectiveness.

The project goal is to answer whether an ad campaign actually creates incremental conversions or whether marketing budget is being wasted on users who would convert anyway.

This dataset is suitable because it contains:

- treatment and control groups
- user-level anonymized features
- visit outcome
- conversion outcome
- ad exposure indicator

## What This Dataset Represents

Each row represents a user in an online advertising experiment.

The user may belong to:

- Control group: user was not assigned to advertising treatment
- Treatment group: user was assigned to advertising treatment

The dataset then records whether the user visited or converted.

## Business Meaning

In simple business language, this dataset helps answer:

- Did advertising improve conversion?
- Did advertising increase visits?
- Which users are more likely to respond to ads?
- Which users should not be targeted?
- Can marketing budget be optimized using data?
- Can machine learning identify users with high campaign uplift?

## Dataset Size

The full Hugging Face dataset contains:

| Metric | Value |
|---|---:|
| Full dataset rows | 13,979,592 |
| Columns | 16 |
| Local validation sample | 10,000 rows |

## Why We Did Not Use Full Dataset Directly in Pandas

The dataset has nearly 14 million rows. Loading everything directly into pandas for every step can slow down the laptop and create memory issues.

The professional workflow is:

1. Use Hugging Face dataset access for loading.
2. Use random sampling for validation.
3. Save larger processed data later in Parquet format.
4. Use DuckDB for SQL analytics on Parquet.
5. Use pandas only for sample checks, reports, and model-ready subsets.

## Issue Found During Validation

The first streaming sample returned only treatment users.

Earlier sample problem:

| Problem | Meaning |
|---|---|
| treatment_mean = 1.0 | All sampled rows were treatment users |
| control rows = 0 | A/B testing sample was invalid |

This happened because streaming reads rows in dataset order, and the first rows were not representative.

## Fix Applied

Instead of taking the first streamed rows, the script now:

1. Loads the Hugging Face Arrow dataset.
2. Randomly samples candidate rows from the full dataset.
3. Extracts 5,000 control users and 5,000 treatment users.
4. Shuffles the final sample.
5. Saves a balanced validation sample.

## Final Balanced Sample

| Group | Rows | Conversion Rate | Visit Rate | Exposure Rate |
|---|---:|---:|---:|---:|
| Control group | 5,000 | 0.0014 | 0.0352 | 0.0000 |
| Treatment group | 5,000 | 0.0032 | 0.0476 | 0.0380 |

## Feature Details

| Feature | Type | Meaning | Business Use |
|---|---|---|---|
| f0 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f1 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f2 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f3 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f4 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f5 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f6 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f7 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f8 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f9 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f10 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| f11 | Anonymized numeric feature | Hidden user/context feature | Used for prediction and uplift modeling |
| treatment | Experiment group indicator | 1 = treatment, 0 = control | Used for A/B testing |
| conversion | Binary outcome | 1 = converted, 0 = not converted | Main campaign success metric |
| visit | Binary outcome | 1 = visited, 0 = did not visit | Secondary engagement metric |
| exposure | Ad exposure indicator | 1 = exposed to ad, 0 = not exposed | Used for exposure diagnostics |

## Important Note About Anonymized Features

Features f0 to f11 are anonymized. Their real business names are hidden for privacy and commercial reasons.

This is common in advertising datasets because user-level targeting features can contain sensitive or proprietary information.

Even though the exact meanings are hidden, these features are still useful for:

- conversion prediction
- uplift modeling
- segmentation
- targeting recommendation
- model performance comparison

## Data Quality Checks

The validation sample has:

| Check | Result |
|---|---|
| Both treatment and control groups present | Yes |
| Missing values | 0 in all columns |
| Required outcome column conversion present | Yes |
| Required outcome column visit present | Yes |
| Required experiment column treatment present | Yes |
| Exposure column present | Yes |

## Files Created

| File | Purpose |
|---|---|
| data/samples/criteo_uplift_balanced_sample_10000.csv | Small GitHub-readable balanced sample |
| data/samples/criteo_feature_dictionary.csv | Feature dictionary |
| data/raw/validation/criteo_uplift_balanced_validation_sample.parquet | Local Parquet validation sample |
| data/processed/validation/criteo_column_quality_report.csv | Column-level data quality report |
| data/processed/validation/criteo_treatment_group_summary.csv | Treatment/control validation summary |
| data/processed/validation/criteo_validation_summary.csv | Overall validation summary |

## What We Will Not Do In This Phase

This phase does not conclude whether the campaign is statistically successful.

A/B testing will be done later using:

- conversion lift
- visit lift
- confidence intervals
- p-value
- business interpretation

## Next Phase

Phase 3 will create the ETL and cleaned analytical layer.

Phase 3 will include:

- schema validation
- data type cleaning
- binary column validation
- missing value handling
- Parquet output
- DuckDB table creation
- SQL-ready dataset preparation
