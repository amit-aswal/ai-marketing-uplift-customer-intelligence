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
- Joblib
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
- Feature Engineering
- Machine Learning
- Class Imbalance Handling
- Uplift Modeling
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
| Phase 6 | Completed | Feature engineering for ML and uplift modeling |
| Phase 7 | Completed | Machine learning conversion prediction |
| Phase 8 | Next | Uplift modeling and targeting recommendation |
| Phase 9 | Upcoming | Customer uplift segmentation |
| Phase 10 | Upcoming | Budget optimization |
| Phase 11 | Upcoming | AI insight generator |
| Phase 12 | Upcoming | Power BI dataset layer |
| Phase 13 | Upcoming | Streamlit app |
| Phase 14 | Upcoming | Automation live |
| Phase 15 | Upcoming | Amazon Reviews AI/NLP extension |
| Phase 16 | Upcoming | Final GitHub, screenshots, and resume polish |

## Current Status

Phase 7 is complete.

Machine learning models were trained to predict conversion probability.

Best model:

| Model | ROC-AUC | PR-AUC | Top 5% Conversion Rate | Top 5% Lift |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.957009 | 0.196195 | 0.0462 | 15.7679x |
| HistGradientBoostingClassifier | 0.953442 | 0.186001 | 0.0454 | 15.4949x |

The average test conversion rate is 0.293%.

The best model identifies the top 5% users with a 4.62% conversion rate, which is around 15.77x better than random targeting.

Next phase: uplift modeling and targeting recommendation.
