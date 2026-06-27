# Phase 5B: Duplicate Policy Correction and Revalidation

## Objective

This correction phase improves the reliability of the ETL and A/B testing workflow.

Earlier, the ETL script removed exact duplicate-looking rows. After review, this was changed because the Criteo Uplift Dataset does not provide a visible unique user ID.

Without a unique user ID, exact duplicate-looking rows may still represent different users. Removing them may create bias.

## Problem Found

The earlier ETL logic removed rows that looked exactly identical across the available columns.

This can be risky because:

- the dataset has anonymized features
- there is no visible user ID
- two users can have identical anonymized feature values
- removing them can change the experiment distribution

## Corrected Policy

Duplicate-looking rows are now:

- audited
- counted
- documented
- kept in the analytical dataset

They are not removed.

## Duplicate Audit Result

| Metric | Value |
|---|---:|
| Total rows checked | 500,000 |
| Duplicate-like rows | 3,036 |
| Duplicate-like row rate | 0.006072 |

## Why This Is More Professional

This avoids accidentally removing valid experiment observations.

In experiment analysis, the safest approach is to preserve all valid sampled observations unless a true unique identifier confirms duplication.

## Updated ETL Result

| Metric | Value |
|---|---:|
| Natural random sample rows | 500,000 |
| Final analytical rows | 500,000 |
| DuckDB table rows | 500,000 |
| Duplicate row ID count | 0 |

## Updated Treatment Distribution

| Group | Rows | Share |
|---|---:|---:|
| Control group | 74,817 | 14.9634% |
| Treatment group | 425,183 | 85.0366% |

## Updated Campaign KPI Summary

| Metric | Control Rate | Treatment Rate | Absolute Lift | Relative Lift | Incremental Events per 100K Users |
|---|---:|---:|---:|---:|---:|
| Conversion | 0.00195143 | 0.00310455 | 0.00115312 | 59.0909% | 115.31 |
| Visit | 0.03674299 | 0.04865905 | 0.01191606 | 32.4308% | 1191.61 |

## Updated A/B Testing Result

| Metric | p-value | Statistically Significant |
|---|---:|---|
| Conversion | 7.474266148054803e-08 | Yes |
| Visit | 6.929690157700891e-46 | Yes |

## Final Conclusion

The duplicate-policy correction did not weaken the campaign conclusion.

After keeping duplicate-looking rows, the campaign still shows statistically significant positive lift for both conversion and visit.

This makes the experiment result more reliable and interview-safe.

## Updated Files

The following phases were rerun after this correction:

- Phase 3 ETL
- Phase 4 SQL EDA
- Phase 5 A/B Testing

The following outputs were regenerated:

- data/samples/criteo_table_health_check.csv
- data/samples/criteo_treatment_distribution.csv
- data/samples/criteo_campaign_kpi_summary.csv
- data/samples/ab_test_results.csv
- data/samples/ab_test_group_counts.csv
- data/samples/ab_test_business_report.md

## Next Step

The project can now safely move to Phase 6: Feature Engineering.
