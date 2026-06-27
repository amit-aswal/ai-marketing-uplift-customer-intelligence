from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.utils.class_weight import compute_sample_weight


MODELING_DIR = Path("data/processed/modeling")
MODEL_OUTPUT_DIR = Path("models")
PROCESSED_MODEL_DIR = Path("data/processed/models")
SAMPLE_DIR = Path("data/samples")

MODEL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_MODEL_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


FEATURE_COLUMNS = [f"f{i}" for i in range(12)]
TARGET_COLUMN = "conversion"
ID_COLUMN = "row_id"


def load_modeling_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load model-ready train/test datasets created in Phase 6.

    Logistic Regression uses scaled features.
    HistGradientBoosting uses unscaled features.
    """
    train_path = MODELING_DIR / "criteo_train.parquet"
    test_path = MODELING_DIR / "criteo_test.parquet"
    train_scaled_path = MODELING_DIR / "criteo_train_scaled.parquet"
    test_scaled_path = MODELING_DIR / "criteo_test_scaled.parquet"

    required_paths = [train_path, test_path, train_scaled_path, test_scaled_path]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Missing modeling file: {path}. Run Phase 6 feature engineering first."
            )

    print("Loading Phase 6 modeling datasets...")

    train_df = pd.read_parquet(train_path)
    test_df = pd.read_parquet(test_path)
    train_scaled_df = pd.read_parquet(train_scaled_path)
    test_scaled_df = pd.read_parquet(test_scaled_path)

    print(f"Train rows: {len(train_df)}")
    print(f"Test rows: {len(test_df)}")

    return train_df, test_df, train_scaled_df, test_scaled_df


def validate_training_data(train_df: pd.DataFrame, test_df: pd.DataFrame) -> None:
    """
    Validate model training input.
    """
    required_columns = [ID_COLUMN] + FEATURE_COLUMNS + [TARGET_COLUMN]

    for split_name, df in [("train", train_df), ("test", test_df)]:
        missing_columns = [column for column in required_columns if column not in df.columns]

        if missing_columns:
            raise ValueError(f"{split_name} data missing columns: {missing_columns}")

        target_values = set(df[TARGET_COLUMN].unique().tolist())
        if not target_values.issubset({0, 1}):
            raise ValueError(f"{split_name} target contains non-binary values: {target_values}")

        positive_count = int(df[TARGET_COLUMN].sum())
        if positive_count == 0:
            raise ValueError(f"{split_name} data has zero positive conversion cases.")

    print("Training data validation passed.")


def train_logistic_regression(train_scaled_df: pd.DataFrame) -> LogisticRegression:
    """
    Train Logistic Regression baseline model.

    class_weight='balanced' is used because conversion is rare.
    """
    print("\nTraining Logistic Regression model...")

    X_train = train_scaled_df[FEATURE_COLUMNS]
    y_train = train_scaled_df[TARGET_COLUMN]

    model = LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        solver="lbfgs",
        random_state=42,
    )

    model.fit(X_train, y_train)

    print("Logistic Regression training completed.")
    return model


def train_hist_gradient_boosting(train_df: pd.DataFrame) -> HistGradientBoostingClassifier:
    """
    Train HistGradientBoosting model.

    Balanced sample weights are used because conversion is rare.
    """
    print("\nTraining HistGradientBoostingClassifier model...")

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df[TARGET_COLUMN]

    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)

    model = HistGradientBoostingClassifier(
        max_iter=80,
        learning_rate=0.08,
        max_leaf_nodes=31,
        l2_regularization=0.1,
        random_state=42,
    )

    model.fit(X_train, y_train, sample_weight=sample_weights)

    print("HistGradientBoosting training completed.")
    return model


def get_top_percent_threshold(scores: np.ndarray, top_percent: float) -> float:
    """
    Get score threshold for top X percent users.

    Example:
    top_percent = 0.05 means select top 5% highest-score users.
    """
    if not 0 < top_percent < 1:
        raise ValueError("top_percent must be between 0 and 1.")

    threshold = np.quantile(scores, 1 - top_percent)
    return float(threshold)


def evaluate_model(
    model_name: str,
    model,
    test_df: pd.DataFrame,
    use_scaled_features: bool,
    threshold: float = 0.5,
) -> Dict:
    """
    Evaluate model using probability scores.

    For imbalanced conversion prediction, PR-AUC and top-targeting lift
    are very important.
    """
    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df[TARGET_COLUMN].astype(int)

    probabilities = model.predict_proba(X_test)[:, 1]

    default_predictions = (probabilities >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_test, default_predictions).ravel()

    roc_auc = roc_auc_score(y_test, probabilities)
    pr_auc = average_precision_score(y_test, probabilities)

    precision = precision_score(y_test, default_predictions, zero_division=0)
    recall = recall_score(y_test, default_predictions, zero_division=0)
    f1 = f1_score(y_test, default_predictions, zero_division=0)

    base_conversion_rate = float(y_test.mean())

    top_5_threshold = get_top_percent_threshold(probabilities, top_percent=0.05)
    top_10_threshold = get_top_percent_threshold(probabilities, top_percent=0.10)

    top_5_mask = probabilities >= top_5_threshold
    top_10_mask = probabilities >= top_10_threshold

    top_5_conversion_rate = float(y_test[top_5_mask].mean())
    top_10_conversion_rate = float(y_test[top_10_mask].mean())

    top_5_lift = top_5_conversion_rate / base_conversion_rate if base_conversion_rate > 0 else np.nan
    top_10_lift = top_10_conversion_rate / base_conversion_rate if base_conversion_rate > 0 else np.nan

    return {
        "model_name": model_name,
        "target": TARGET_COLUMN,
        "test_rows": int(len(test_df)),
        "test_positive_cases": int(y_test.sum()),
        "base_conversion_rate": round(base_conversion_rate, 8),
        "roc_auc": round(float(roc_auc), 6),
        "pr_auc": round(float(pr_auc), 6),
        "threshold": threshold,
        "precision_at_threshold": round(float(precision), 6),
        "recall_at_threshold": round(float(recall), 6),
        "f1_at_threshold": round(float(f1), 6),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_positives": int(tp),
        "top_5_percent_users": int(top_5_mask.sum()),
        "top_5_percent_conversion_rate": round(top_5_conversion_rate, 8),
        "top_5_percent_lift_over_average": round(float(top_5_lift), 4),
        "top_10_percent_users": int(top_10_mask.sum()),
        "top_10_percent_conversion_rate": round(top_10_conversion_rate, 8),
        "top_10_percent_lift_over_average": round(float(top_10_lift), 4),
        "uses_scaled_features": use_scaled_features,
    }


def create_prediction_output(
    model_name: str,
    model,
    test_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Create prediction output for sample review and later business use.
    """
    probabilities = model.predict_proba(test_df[FEATURE_COLUMNS])[:, 1]

    prediction_df = test_df[
        [
            ID_COLUMN,
            "treatment",
            "exposure",
            "conversion",
            "visit",
        ]
    ].copy()

    prediction_df["model_name"] = model_name
    prediction_df["conversion_probability"] = probabilities

    prediction_df = prediction_df.sort_values(
        "conversion_probability",
        ascending=False,
    ).reset_index(drop=True)

    prediction_df["score_rank"] = prediction_df.index + 1
    prediction_df["score_percentile"] = (
        100.0 * prediction_df["score_rank"] / len(prediction_df)
    ).round(4)

    return prediction_df


def create_model_comparison(results_df: pd.DataFrame) -> pd.DataFrame:
    """
    Rank models using PR-AUC first because conversion is highly imbalanced.
    """
    comparison = results_df.copy()

    comparison["model_rank"] = comparison["pr_auc"].rank(
        method="dense",
        ascending=False,
    ).astype(int)

    comparison = comparison.sort_values(
        ["model_rank", "roc_auc"],
        ascending=[True, False],
    )

    return comparison


def create_feature_importance_outputs(
    logistic_model: LogisticRegression,
    hgb_model: HistGradientBoostingClassifier,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Create feature importance style outputs.

    Logistic Regression:
    - Uses model coefficients.

    HistGradientBoostingClassifier:
    - Does not expose simple built-in feature_importances_.
    - For this phase, we document that permutation importance can be added later.
    """
    logistic_importance = pd.DataFrame(
        {
            "feature_name": FEATURE_COLUMNS,
            "coefficient": logistic_model.coef_[0],
            "absolute_coefficient": np.abs(logistic_model.coef_[0]),
        }
    ).sort_values("absolute_coefficient", ascending=False)

    hgb_note = pd.DataFrame(
        [
            {
                "model_name": "HistGradientBoostingClassifier",
                "note": "This sklearn model does not expose simple feature_importances_. Permutation importance can be added in a later model explainability phase.",
            }
        ]
    )

    return logistic_importance, hgb_note


def save_outputs(
    logistic_model,
    hgb_model,
    results_df: pd.DataFrame,
    model_comparison: pd.DataFrame,
    logistic_predictions: pd.DataFrame,
    hgb_predictions: pd.DataFrame,
    logistic_importance: pd.DataFrame,
    hgb_note: pd.DataFrame,
) -> Dict[str, Path]:
    """
    Save model artifacts and GitHub-readable reports.
    """
    paths = {
        "logistic_model": MODEL_OUTPUT_DIR / "conversion_logistic_regression.joblib",
        "hgb_model": MODEL_OUTPUT_DIR / "conversion_hist_gradient_boosting.joblib",
        "model_results": PROCESSED_MODEL_DIR / "conversion_model_results.csv",
        "model_comparison": PROCESSED_MODEL_DIR / "conversion_model_comparison.csv",
        "logistic_predictions": PROCESSED_MODEL_DIR / "logistic_conversion_predictions.parquet",
        "hgb_predictions": PROCESSED_MODEL_DIR / "hgb_conversion_predictions.parquet",
        "logistic_importance": PROCESSED_MODEL_DIR / "logistic_feature_importance.csv",
        "hgb_note": PROCESSED_MODEL_DIR / "hgb_feature_importance_note.csv",
        "sample_model_results": SAMPLE_DIR / "conversion_model_results.csv",
        "sample_model_comparison": SAMPLE_DIR / "conversion_model_comparison.csv",
        "sample_logistic_predictions": SAMPLE_DIR / "logistic_conversion_predictions_top_100.csv",
        "sample_hgb_predictions": SAMPLE_DIR / "hgb_conversion_predictions_top_100.csv",
        "sample_logistic_importance": SAMPLE_DIR / "logistic_feature_importance.csv",
        "sample_hgb_note": SAMPLE_DIR / "hgb_feature_importance_note.csv",
    }

    joblib.dump(logistic_model, paths["logistic_model"])
    joblib.dump(hgb_model, paths["hgb_model"])

    results_df.to_csv(paths["model_results"], index=False)
    results_df.to_csv(paths["sample_model_results"], index=False)

    model_comparison.to_csv(paths["model_comparison"], index=False)
    model_comparison.to_csv(paths["sample_model_comparison"], index=False)

    logistic_predictions.to_parquet(paths["logistic_predictions"], index=False)
    hgb_predictions.to_parquet(paths["hgb_predictions"], index=False)

    logistic_predictions.head(100).to_csv(paths["sample_logistic_predictions"], index=False)
    hgb_predictions.head(100).to_csv(paths["sample_hgb_predictions"], index=False)

    logistic_importance.to_csv(paths["logistic_importance"], index=False)
    logistic_importance.to_csv(paths["sample_logistic_importance"], index=False)

    hgb_note.to_csv(paths["hgb_note"], index=False)
    hgb_note.to_csv(paths["sample_hgb_note"], index=False)

    return paths


def main() -> None:
    """
    Run Phase 7 conversion prediction modeling.
    """
    print("Starting Phase 7: ML conversion prediction")

    train_df, test_df, train_scaled_df, test_scaled_df = load_modeling_data()

    validate_training_data(train_df, test_df)

    logistic_model = train_logistic_regression(train_scaled_df)
    hgb_model = train_hist_gradient_boosting(train_df)

    logistic_results = evaluate_model(
        model_name="Logistic Regression",
        model=logistic_model,
        test_df=test_scaled_df,
        use_scaled_features=True,
    )

    hgb_results = evaluate_model(
        model_name="HistGradientBoostingClassifier",
        model=hgb_model,
        test_df=test_df,
        use_scaled_features=False,
    )

    results_df = pd.DataFrame([logistic_results, hgb_results])
    model_comparison = create_model_comparison(results_df)

    print("\nModel results:")
    print(results_df)

    print("\nModel comparison:")
    print(model_comparison)

    logistic_predictions = create_prediction_output(
        model_name="Logistic Regression",
        model=logistic_model,
        test_df=test_scaled_df,
    )

    hgb_predictions = create_prediction_output(
        model_name="HistGradientBoostingClassifier",
        model=hgb_model,
        test_df=test_df,
    )

    logistic_importance, hgb_note = create_feature_importance_outputs(
        logistic_model=logistic_model,
        hgb_model=hgb_model,
    )

    output_paths = save_outputs(
        logistic_model=logistic_model,
        hgb_model=hgb_model,
        results_df=results_df,
        model_comparison=model_comparison,
        logistic_predictions=logistic_predictions,
        hgb_predictions=hgb_predictions,
        logistic_importance=logistic_importance,
        hgb_note=hgb_note,
    )

    print("\nPhase 7 completed successfully.")
    print("\nFiles created:")
    for name, path in output_paths.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()
