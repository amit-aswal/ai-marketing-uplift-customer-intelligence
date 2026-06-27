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
| conversion |           0 | Control group   |   74817 |         146 | 0.00195143 |
| conversion |           1 | Treatment group |  425183 |        1320 | 0.00310455 |
| visit      |           0 | Control group   |   74817 |        2749 | 0.036743   |
| visit      |           1 | Treatment group |  425183 |       20689 | 0.048659   |

## A/B Test Results

| metric     |   control_rate |   treatment_rate |   absolute_lift |   relative_lift_percent |     p_value | is_statistically_significant   |   incremental_events_per_100k_users |   estimated_incremental_events_in_treatment_group |
|:-----------|---------------:|-----------------:|----------------:|------------------------:|------------:|:-------------------------------|------------------------------------:|--------------------------------------------------:|
| conversion |     0.00195143 |       0.00310455 |      0.00115312 |                 59.0909 | 7.47427e-08 | True                           |                              115.31 |                                            490.29 |
| visit      |     0.036743   |       0.0486591  |      0.0119161  |                 32.4308 | 6.92969e-46 | True                           |                             1191.61 |                                           5066.51 |

## Business Conclusions

### Conversion

The treatment group shows a statistically significant positive lift in conversion. The campaign appears to improve conversion compared with the control group.

### Visit

The treatment group shows a statistically significant positive lift in visit. The campaign appears to improve visit compared with the control group.

## Important Note

This phase validates campaign lift statistically, but it does not yet decide which individual users should be targeted. That will be handled later using uplift modeling.