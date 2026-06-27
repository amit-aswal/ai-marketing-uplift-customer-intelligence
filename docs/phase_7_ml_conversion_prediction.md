# Phase 7: Machine Learning Conversion Prediction

## Objective

The objective of this phase is to train machine learning models that predict whether a user is likely to convert.

This phase answers:

Which users are more likely to convert?

This is different from uplift modeling.

Conversion prediction identifies likely converters. Uplift modeling later identifies users who convert because of advertising.

## Input Data

This phase uses the model-ready datasets created in Phase 6.

Input files:

- data/processed/modeling/criteo_train.parquet
- data/processed/modeling/criteo_test.parquet
- data/processed/modeling/criteo_train_scaled.parquet
- data/processed/modeling/criteo_test_scaled.parquet

## Target Variable

| Target | Meaning |
|---|---|
| conversion | 1 = user converted, 0 = user did not convert |

## Feature Columns

The model uses:

| Feature Group | Columns |
|---|---|
| Anonymized numeric features | f0 to f11 |

## Important Note About Treatment

This phase predicts conversion probability.

Treatment is not used as a normal input feature in this phase.

The main model inputs are f0 to f11.

Treatment will become important in Phase 8 for uplift modeling.

## Class Imbalance

Conversion is highly imbalanced.

| Metric | Value |
|---|---:|
| Test rows | 100,000 |
| Test conversion cases | 293 |
| Base conversion rate | 0.00293 |

This means only around 0.293% of test users converted.

Because of this, accuracy is not a good evaluation metric.

## Why Accuracy Is Avoided

If a model predicts every user as non-converter, it can still get around 99.7% accuracy.

That would look good but would be useless for marketing.

So this phase focuses on:

- ROC-AUC
- PR-AUC
- precision
- recall
- F1-score
- top 5% targeting lift
- top 10% targeting lift

## Models Trained

| Model | Reason |
|---|---|
| Logistic Regression | Simple, interpretable baseline |
| HistGradientBoostingClassifier | Stronger non-linear tree-based model |

## Imbalance Handling

| Model | Imbalance Handling |
|---|---|
| Logistic Regression | class_weight = balanced |
| HistGradientBoostingClassifier | balanced sample weights |

## Model Results

| Model | ROC-AUC | PR-AUC | Precision at 0.5 | Recall at 0.5 | F1 at 0.5 |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.957009 | 0.196195 | 0.028825 | 0.877133 | 0.055815 |
| HistGradientBoostingClassifier | 0.953442 | 0.186001 | 0.032833 | 0.836177 | 0.063185 |

## Model Ranking

The models are ranked using PR-AUC first.

PR-AUC is important because conversion is very rare.

| Rank | Model | PR-AUC | ROC-AUC |
|---|---|---:|---:|
| 1 | Logistic Regression | 0.196195 | 0.957009 |
| 2 | HistGradientBoostingClassifier | 0.186001 | 0.953442 |

## Best Model

The best model in this phase is:

Logistic Regression

Reason:

It has the highest PR-AUC and slightly better top 5% targeting lift.

## Top 5% Targeting Performance

| Model | Top 5% Users | Top 5% Conversion Rate | Lift Over Average |
|---|---:|---:|---:|
| Logistic Regression | 5,000 | 0.0462 | 15.7679x |
| HistGradientBoostingClassifier | 5,000 | 0.0454 | 15.4949x |

## Top 10% Targeting Performance

| Model | Top 10% Users | Top 10% Conversion Rate | Lift Over Average |
|---|---:|---:|---:|
| Logistic Regression | 10,000 | 0.0262 | 8.9420x |
| HistGradientBoostingClassifier | 10,000 | 0.0259 | 8.8396x |

## Business Interpretation

The average test conversion rate is 0.293%.

The Logistic Regression model identifies the top 5% users with a conversion rate of 4.62%.

This means the model-selected top users convert around 15.77 times better than random targeting.

In business terms, the model can help marketing teams prioritize users who are much more likely to convert.

## Important Limitation

This model predicts who is likely to convert.

It does not yet prove who converts because of ads.

Some users may convert even without ads. Targeting those users may still waste budget.

That problem will be solved in Phase 8 using uplift modeling.

## Files Created

| File | Purpose |
|---|---|
| src/models/train_conversion_model.py | Model training script |
| data/samples/conversion_model_results.csv | GitHub-readable model results |
| data/samples/conversion_model_comparison.csv | GitHub-readable model ranking |
| data/samples/logistic_conversion_predictions_top_100.csv | Top 100 Logistic Regression predictions |
| data/samples/hgb_conversion_predictions_top_100.csv | Top 100 HistGradientBoosting predictions |
| data/samples/logistic_feature_importance.csv | Logistic Regression coefficient importance |
| data/samples/hgb_feature_importance_note.csv | Note about HGB feature importance |
| models/conversion_logistic_regression.joblib | Local trained Logistic Regression model |
| models/conversion_hist_gradient_boosting.joblib | Local trained HGB model |

## Why Model Files Are Not Pushed to GitHub

Trained model files are ignored because they may become large.

The model can be recreated by running:

python -m src.models.train_conversion_model

## Phase 7 Conclusion

Phase 7 successfully trained and evaluated conversion prediction models.

The best model is Logistic Regression based on PR-AUC and top 5% lift.

The project is now ready for Phase 8: Uplift Modeling.
