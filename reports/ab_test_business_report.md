# Phase 5 A/B Testing Business Report

## Objective

This report checks whether the treatment group performed significantly better than the control group.

The tests are performed on the cleaned DuckDB analytical table created in Phase 3.

## Method

- Test used: Two-proportion z-test
- Confidence level: 95%
- Alpha: 0.05
- Tested metrics: conversion and visit

## Group Counts

| metric     |   treatment | group_name      |   users |   successes |       rate |
|:-----------|------------:|:----------------|--------:|------------:|-----------:|
| conversion |           0 | Control group   |   74705 |         146 | 0.00195435 |
| conversion |           1 | Treatment group |  422259 |        1320 | 0.00312604 |
| visit      |           0 | Control group   |   74705 |        2749 | 0.0367981  |
| visit      |           1 | Treatment group |  422259 |       20689 | 0.048996   |

## A/B Test Results

| metric     |   control_rate |   treatment_rate |   absolute_lift |   relative_lift_percent |     p_value | is_statistically_significant   |   incremental_events_per_100k_users |   estimated_incremental_events_in_treatment_group |
|:-----------|---------------:|-----------------:|----------------:|------------------------:|------------:|:-------------------------------|------------------------------------:|--------------------------------------------------:|
| conversion |     0.00195435 |       0.00312604 |      0.00117169 |                 59.9528 | 5.23424e-08 | True                           |                              117.17 |                                            494.76 |
| visit      |     0.0367981  |       0.048996   |      0.0121979  |                 33.1483 | 1.26419e-47 | True                           |                             1219.79 |                                           5150.68 |

## Business Conclusions

### Conversion

The treatment group shows a statistically significant positive lift in conversion. The campaign appears to improve conversion compared with the control group.

### Visit

The treatment group shows a statistically significant positive lift in visit. The campaign appears to improve visit compared with the control group.

## Important Note

This phase validates campaign lift statistically, but it does not yet decide which individual users should be targeted. That will be handled later using uplift modeling.