# Dataset Documentation

## Core Dataset: Criteo Uplift Dataset

### Source

Dataset ID: criteo/criteo-uplift

### Project Role

This is the core dataset for the project.

It will be used for:

- ETL
- SQL analysis
- A/B testing
- hypothesis testing
- conversion prediction
- uplift modeling
- marketing targeting recommendation
- dashboard and automated reporting

## Why This Dataset Is Selected

This dataset is selected because it directly matches the project business problem: measuring whether online advertising creates incremental business impact.

A normal marketing report can show how many users converted after ads, but it cannot always answer whether those users converted because of the ads.

This dataset solves that problem because it contains treatment and control groups.

## Dataset Structure

Each row represents one user in an advertising experiment.

The dataset has:

| Item | Meaning |
|---|---|
| User features | Anonymized user/context signals |
| Treatment flag | Whether the user was assigned to ad treatment |
| Conversion outcome | Whether the user converted |
| Visit outcome | Whether the user visited |
| Exposure flag | Whether the user was exposed to an ad |

## Validated Dataset Size

| Metric | Value |
|---|---:|
| Full dataset rows | 13,979,592 |
| Columns | 16 |
| Local balanced sample rows | 10,000 |
| Control rows in sample | 5,000 |
| Treatment rows in sample | 5,000 |

## Feature Dictionary

| Feature | Meaning | Business Use |
|---|---|---|
| f0 | Anonymized feature 0 | Model input |
| f1 | Anonymized feature 1 | Model input |
| f2 | Anonymized feature 2 | Model input |
| f3 | Anonymized feature 3 | Model input |
| f4 | Anonymized feature 4 | Model input |
| f5 | Anonymized feature 5 | Model input |
| f6 | Anonymized feature 6 | Model input |
| f7 | Anonymized feature 7 | Model input |
| f8 | Anonymized feature 8 | Model input |
| f9 | Anonymized feature 9 | Model input |
| f10 | Anonymized feature 10 | Model input |
| f11 | Anonymized feature 11 | Model input |
| treatment | 1 = treatment group, 0 = control group | A/B testing and experiment analysis |
| conversion | 1 = user converted, 0 = user did not convert | Main business success metric |
| visit | 1 = user visited, 0 = user did not visit | Secondary engagement metric |
| exposure | 1 = exposed to ad, 0 = not exposed | Exposure diagnostics |

## Validated Sample Summary

| Group | Rows | Conversion Rate | Visit Rate | Exposure Rate |
|---|---:|---:|---:|---:|
| Control | 5,000 | 0.0014 | 0.0352 | 0.0000 |
| Treatment | 5,000 | 0.0032 | 0.0476 | 0.0380 |

## Important Data Notes

### Why f0 to f11 Are Anonymized

The dataset hides the real names of user-level features. This protects user privacy and commercial information.

In real advertising datasets, user features may represent things such as:

- browsing behavior
- user profile signals
- campaign context
- device or session-level signals
- historical engagement signals

The exact meanings are hidden, but the features are still valid for modeling.

### Why Treatment and Control Are Important

Treatment and control groups allow campaign impact measurement.

Without a control group, the business only knows who converted after seeing ads. With a control group, the business can estimate whether ads caused additional conversions.

### Why Exposure Is Different From Treatment

Treatment means the user was assigned to the advertising treatment condition.

Exposure means the user was actually exposed to an ad.

For the main A/B testing analysis, treatment assignment is the cleaner experiment variable. Exposure will be used for diagnostic analysis.

## Extension Dataset: Amazon Reviews 2023

Amazon Reviews 2023 will be added later as a separate AI/NLP extension.

It will not be forcefully joined with Criteo.

It will be used for:

- sentiment analysis
- review classification
- customer pain point extraction
- deep learning text classification
- AI-generated customer voice summaries

## Important Project Design Note

Criteo is the core dataset.

Amazon Reviews is an independent AI/NLP extension.

The two datasets are not treated as if they belong to the same company.
