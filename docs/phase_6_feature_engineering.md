# Phase 6: Feature Engineering for ML and Uplift Modeling

## Objective

The objective of this phase is to prepare model-ready datasets for machine learning and uplift modeling.

This phase does not train any model. It prepares clean features, target variables, train/test splits, scaled features, and validation summaries.

## Why Feature Engineering Is Needed

Machine learning models should not directly use raw database tables.

Before modeling, data must be prepared in a controlled way so that:

- required features are available
- target columns are clearly defined
- train/test split is stable
- class imbalance is understood
- scaling is done without data leakage
- model-ready files are saved for future phases

## Input Data

This phase uses the clean DuckDB table created in Phase 3 and corrected in Phase 5B.

Database:

data/processed/criteo/criteo_marketing.duckdb

Table:

criteo_events

## Feature Columns

The input features are:

| Feature Group | Columns | Meaning |
|---|---|---|
| Anonymized numeric features | f0 to f11 | User/context features used for modeling |

These features are anonymized, so the real business meaning is hidden. However, they are valid numeric inputs for prediction and uplift modeling.

## Target Columns

| Target | Meaning | Use |
|---|---|---|
| conversion | 1 = converted, 0 = did not convert | Main ML target |
| visit | 1 = visited, 0 = did not visit | Secondary target |

## Experiment Columns

| Column | Meaning | Use |
|---|---|---|
| treatment | 1 = treatment group, 0 = control group | Used for uplift modeling |
| exposure | 1 = exposed to ad, 0 = not exposed | Used as diagnostic column |

## Important Modeling Decision

Treatment is not treated as a normal user feature for uplift modeling.

Treatment is used to separate treatment and control behavior.

This helps answer the main uplift question:

Which users are more likely to convert because of the ad?

## Train/Test Split

The dataset is split into:

| Split | Rows | Share |
|---|---:|---:|
| Train | 400,000 | 80% |
| Test | 100,000 | 20% |

## Stratification Strategy

The train/test split uses stratification based on:

treatment + conversion

This is done because:

- conversion is rare
- treatment/control groups are imbalanced
- both train and test should preserve experiment structure
- rare conversion cases should be present in both train and test

## Train/Test Split Summary

| Split | Group | Rows | Share | Conversion Rate | Visit Rate | Exposure Rate |
|---|---|---:|---:|---:|---:|---:|
| Train | Overall | 400,000 | 100.0% | 0.0029325 | 0.04701 | 0.0308125 |
| Train | Control | 59,854 | 14.9635% | 0.00195476 | 0.03699001 | 0.0 |
| Train | Treatment | 340,146 | 85.0365% | 0.00310455 | 0.04877317 | 0.03623444 |
| Test | Overall | 100,000 | 100.0% | 0.00293 | 0.04634 | 0.03018 |
| Test | Control | 14,963 | 14.9630% | 0.00193811 | 0.03575486 | 0.0 |
| Test | Treatment | 85,037 | 85.0370% | 0.00310453 | 0.04820255 | 0.03549043 |

## Class Balance Summary

| Split | Target | Value | Rows | Share |
|---|---|---:|---:|---:|
| Train | Conversion | 0 | 398,827 | 99.70675% |
| Train | Conversion | 1 | 1,173 | 0.29325% |
| Test | Conversion | 0 | 99,707 | 99.707% |
| Test | Conversion | 1 | 293 | 0.293% |
| Train | Visit | 0 | 381,196 | 95.299% |
| Train | Visit | 1 | 18,804 | 4.701% |
| Test | Visit | 0 | 95,366 | 95.366% |
| Test | Visit | 1 | 4,634 | 4.634% |

## Class Imbalance Note

Conversion is highly imbalanced.

Only around 0.293% of users converted.

This is common in online advertising datasets.

Because of this, Phase 7 should not rely only on accuracy. It should use:

- ROC-AUC
- PR-AUC
- precision
- recall
- F1-score
- confusion matrix
- threshold analysis
- class-weighted models

## Feature Scaling

StandardScaler is applied to f0 to f11.

Important rule followed:

The scaler is fitted only on training data.

Then the same scaler is applied to test data.

This avoids data leakage because test data does not influence training preprocessing.

## Files Created

| File | Purpose |
|---|---|
| src/features/build_modeling_features.py | Feature engineering script |
| data/processed/modeling/criteo_modeling_dataset.parquet | Full model-ready dataset |
| data/processed/modeling/criteo_train.parquet | Unscaled train dataset |
| data/processed/modeling/criteo_test.parquet | Unscaled test dataset |
| data/processed/modeling/criteo_train_scaled.parquet | Scaled train dataset |
| data/processed/modeling/criteo_test_scaled.parquet | Scaled test dataset |
| data/processed/modeling/criteo_feature_scaling_params.csv | Scaling parameters |
| data/processed/modeling/criteo_modeling_split_summary.csv | Train/test summary |
| data/processed/modeling/criteo_modeling_feature_summary.csv | Feature summary |
| data/processed/modeling/criteo_class_balance_summary.csv | Class balance report |
| data/samples/criteo_modeling_preview_100.csv | GitHub-readable preview |
| data/samples/criteo_modeling_split_summary.csv | GitHub-readable split summary |
| data/samples/criteo_modeling_feature_summary.csv | GitHub-readable feature summary |
| data/samples/criteo_class_balance_summary.csv | GitHub-readable class balance summary |

## Phase 6 Conclusion

The model-ready datasets have been successfully created.

The train/test split preserves treatment/control distribution and conversion rate.

Feature scaling was done without data leakage.

The project is ready for Phase 7: ML Conversion Prediction.
