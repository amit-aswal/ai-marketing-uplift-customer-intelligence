# AI-Powered Marketing Experimentation, Uplift & Customer Intelligence Platform

## Project Overview

This is an end-to-end analytics, machine learning, AI, and automation project focused on online advertising effectiveness.

The core business problem is simple: a company spends money on ads, but it wants to know whether the ad campaign actually creates extra conversions or whether the company is wasting money by targeting users who would convert anyway.

## Business Questions

This project will answer:

- Did the ad campaign actually increase conversions?
- Which users should receive ads?
- Which users would buy even without ads?
- Which users should not be targeted?
- How much marketing budget is wasted?
- Can machine learning identify high-uplift users?
- Can AI generate campaign insights automatically?
- Can dashboards and automated reports help business teams take action?

## Core Dataset

The core dataset is the Criteo Uplift Dataset.

It is selected because it is based on advertising incrementality tests and contains treatment/control style data with visit and conversion outcomes.

## AI/NLP Extension Dataset

The AI/NLP extension will use Amazon Reviews 2023 later.

It will be used separately for sentiment analysis, review intelligence, customer pain point extraction, and deep learning text classification.

## Tech Stack

- Python
- Pandas
- NumPy
- Hugging Face Datasets
- PyArrow
- Parquet
- DuckDB
- SQL
- Scipy
- Statsmodels
- Scikit-learn
- Power BI
- Streamlit
- GitHub

## Skills Covered

- ETL
- SQL
- Python
- DuckDB
- Data Cleaning
- Exploratory Data Analysis
- A/B Testing
- Hypothesis Testing
- Uplift Modeling
- Machine Learning
- AI-generated Insights
- Automation
- Power BI
- Streamlit
- GitHub Documentation

## Project Phases

| Phase | Status | Description |
|---|---|---|
| Phase 1 | Completed | Environment setup and project structure |
| Phase 2 | Completed | Criteo dataset audit and balanced sample validation |
| Phase 3 | Completed | ETL and clean analytical layer using Parquet and DuckDB |
| Phase 4 | Completed | SQL EDA and campaign KPI analysis |
| Phase 5 | Completed | A/B testing and statistical validation |
| Phase 5B | Completed | Duplicate-policy correction and revalidation |
| Phase 6 | Next | Feature engineering for ML and uplift modeling |
| Phase 7 | Upcoming | Machine learning conversion prediction |
| Phase 8 | Upcoming | Uplift modeling and targeting recommendation |
| Phase 9 | Upcoming | Customer uplift segmentation |
| Phase 10 | Upcoming | Budget optimization |
| Phase 11 | Upcoming | AI insight generator |
| Phase 12 | Upcoming | Power BI dataset layer |
| Phase 13 | Upcoming | Streamlit app |
| Phase 14 | Upcoming | Automation live |
| Phase 15 | Upcoming | Amazon Reviews AI/NLP extension |
| Phase 16 | Upcoming | Final GitHub, screenshots, and resume polish |

## Current Status

Phase 5B is complete.

The ETL duplicate policy was corrected. Duplicate-looking rows are audited but kept because the dataset does not provide a visible unique user ID.

Final corrected analytical sample:

| Metric | Value |
|---|---:|
| Rows | 500,000 |
| Control users | 74,817 |
| Treatment users | 425,183 |
| Duplicate-like rows audited | 3,036 |

Final corrected A/B testing result:

| Metric | Control Rate | Treatment Rate | Absolute Lift | Relative Lift | Incremental Events per 100K Users | Significant |
|---|---:|---:|---:|---:|---:|---|
| Conversion | 0.00195143 | 0.00310455 | 0.00115312 | 59.0909% | 115.31 | Yes |
| Visit | 0.03674299 | 0.04865905 | 0.01191606 | 32.4308% | 1191.61 | Yes |

Next phase: feature engineering for machine learning and uplift modeling.
