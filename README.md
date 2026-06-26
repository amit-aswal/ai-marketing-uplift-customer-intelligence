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
- Scikit-learn
- Statsmodels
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
| Phase 5 | Next | A/B testing and statistical validation |
| Phase 6 | Upcoming | Machine learning conversion prediction |
| Phase 7 | Upcoming | Uplift modeling and targeting recommendation |
| Phase 8 | Upcoming | Power BI and Streamlit dashboard |
| Phase 9 | Upcoming | AI/NLP extension using Amazon Reviews 2023 |

## Current Status

Phase 4 is complete.

A SQL-based campaign KPI layer has been created using DuckDB.

Key EDA results from the current analytical sample:

| Metric | Control Rate | Treatment Rate | Absolute Lift | Relative Lift |
|---|---:|---:|---:|---:|
| Conversion | 0.001954 | 0.003126 | 0.001172 | 59.9528% |
| Visit | 0.036798 | 0.048996 | 0.012198 | 33.1483% |

These are EDA results only. Statistical validation will be performed in Phase 5.
