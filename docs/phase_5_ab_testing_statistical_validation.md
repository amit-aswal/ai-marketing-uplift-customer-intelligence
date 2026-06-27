# Phase 5: A/B Testing and Statistical Validation

## Objective

The objective of this phase is to statistically validate whether the treatment group performs better than the control group.

Phase 4 showed early KPI differences using SQL EDA. Phase 5 checks whether those differences are statistically significant or whether they could be due to random variation.

## Business Question

The main business question is:

Did the advertising treatment create a real improvement in conversion and visit rates?

## Input Data

This phase uses the DuckDB analytical table created in Phase 3.

Database:

data/processed/criteo/criteo_marketing.duckdb

Table:

criteo_events

## Metrics Tested

| Metric | Meaning | Business Importance |
|---|---|---|
| conversion | Whether the user converted | Main campaign success metric |
| visit | Whether the user visited | Secondary engagement metric |

## Test Used

Two-proportion z-test

## Why This Test Is Used

Conversion and visit are binary outcomes.

Each user either converted or did not convert. Each user either visited or did not visit.

A two-proportion z-test is suitable because it compares the success rate of two groups:

- control group
- treatment group

## Hypotheses

### Null Hypothesis

Treatment rate is equal to control rate.

In simple words:

The campaign did not create a real difference.

### Alternative Hypothesis

Treatment rate is different from control rate.

In simple words:

The campaign created a measurable difference.

## Test Configuration

| Item | Value |
|---|---|
| Test | Two-proportion z-test |
| Confidence level | 95% |
| Alpha | 0.05 |
| Groups compared | Control vs Treatment |
| Metrics tested | Conversion and Visit |

## Group Counts

| Metric | Group | Users | Successes | Rate |
|---|---|---:|---:|---:|
| Conversion | Control | 74,817 | 146 | 0.00195143 |
| Conversion | Treatment | 425,183 | 1,320 | 0.00310455 |
| Visit | Control | 74,817 | 2,749 | 0.03674299 |
| Visit | Treatment | 425,183 | 20,689 | 0.04865905 |

## A/B Test Results

| Metric | Control Rate | Treatment Rate | Absolute Lift | Relative Lift | Incremental Events per 100K Users | Statistically Significant |
|---|---:|---:|---:|---:|---:|---|
| Conversion | 0.00195143 | 0.00310455 | 0.00115312 | 59.0909% | 115.31 | Yes |
| Visit | 0.03674299 | 0.04865905 | 0.01191606 | 32.4308% | 1191.61 | Yes |

## Conversion Result Interpretation

The treatment group has a higher conversion rate than the control group.

The absolute lift is 0.00115312.

This means that for every 100,000 users, the treatment group produces about 117 additional conversions compared with the control group.

The result is statistically significant at the 95% confidence level.

## Visit Result Interpretation

The treatment group has a higher visit rate than the control group.

The absolute lift is 0.01191606.

This means that for every 100,000 users, the treatment group produces about 1,220 additional visits compared with the control group.

The result is statistically significant at the 95% confidence level.

## Business Conclusion

The campaign shows statistically significant positive lift for both conversion and visit.

This means the advertising treatment appears to improve user outcomes compared with the control group.

## Important Business Caution

This phase proves that the treatment group performs better overall.

However, it does not yet tell which individual users should receive ads.

That question will be solved later through uplift modeling.

## Why Uplift Modeling Is Still Needed

A/B testing answers:

Did the campaign work overall?

Uplift modeling answers:

Which users should be targeted to maximize incremental conversions?

This distinction is important because some users may convert even without ads. Targeting those users wastes budget.

## Outputs Created

| File | Purpose |
|---|---|
| src/experiments/run_ab_testing.py | A/B testing script |
| data/samples/ab_test_results.csv | GitHub-readable A/B test results |
| data/samples/ab_test_group_counts.csv | GitHub-readable group count summary |
| data/samples/ab_test_business_report.md | Business-friendly A/B report |
| data/processed/experiments/ab_test_results.csv | Local full experiment output |
| data/processed/experiments/ab_test_group_counts.csv | Local full group count output |
| reports/ab_test_business_report.md | Local business report |

## Next Phase

Phase 6 will focus on feature engineering.

It will prepare model-ready datasets for:

- conversion prediction
- uplift modeling
- customer segmentation
- budget optimization


## Correction Note

After duplicate-policy correction, Phase 5 A/B testing was rerun.

Final corrected statistical result:

| Metric | p-value | Statistically Significant |
|---|---:|---|
| Conversion | 7.474266148054803e-08 | Yes |
| Visit | 6.929690157700891e-46 | Yes |

The campaign conclusion remains the same after correction.

The treatment group shows statistically significant positive lift for both conversion and visit.
