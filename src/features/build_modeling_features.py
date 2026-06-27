from pathlib import Path
from typing import Dict, List

import duckdb
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


DB_PATH = Path("data/processed/criteo/criteo_marketing.duckdb")

MODELING_DIR = Path("data/processed/modeling")
SAMPLE_DIR = Path("data/samples")

MODELING_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


FEATURE_COLUMNS = [f"f{i}" for i in range(12)]
TARGET_COLUMNS = ["conversion", "visit"]
EXPERIMENT_COLUMNS = ["treatment", "exposure"]
ID_COLUMN = "row_id"


def load_clean_analytical_data() -> pd.DataFrame:
    """
    Load the clean analytical table from DuckDB.

    This table was created in Phase 3 after ETL and duplicate-policy correction.
    """
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DB_PATH}. Run Phase 3 ETL first."
        )

    print(f"Loading clean data from DuckDB: {DB_PATH}")

    query = f"""
        SELECT
            {ID_COLUMN},
            {", ".join(FEATURE_COLUMNS)},
            treatment,
            exposure,
            conversion,
            visit
        FROM criteo_events
        ORDER BY row_id
    """

    connection = duckdb.connect(str(DB_PATH))
    df = connection.execute(query).df()
    connection.close()

    print(f"Loaded rows: {len(df)}")
    print(f"Loaded columns: {len(df.columns)}")

    return df


def validate_modeling_schema(df: pd.DataFrame) -> None:
    """
    Validate that required columns exist before feature engineering.
    """
    required_columns = [ID_COLUMN] + FEATURE_COLUMNS + EXPERIMENT_COLUMNS + TARGET_COLUMNS
    missing_columns = [column for column in required_columns if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns for modeling: {missing_columns}")

    print("Modeling schema validation passed.")


def create_stratification_column(df: pd.DataFrame) -> pd.Series:
    """
    Create stratification column for train/test split.

    Why:
    - conversion is rare
    - treatment/control groups are imbalanced
    - stratification helps preserve treatment + conversion combination in train/test
    """
    return (
        df["treatment"].astype(str)
        + "_"
        + df["conversion"].astype(str)
    )


def create_train_test_split(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42):
    """
    Create train/test split.

    Stratification is based on treatment + conversion.

    This helps preserve:
    - treatment/control distribution
    - conversion rate distribution
    - rare conversion cases
    """
    print("Creating train/test split...")

    stratify_column = create_stratification_column(df)

    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify_column,
    )

    train_df = train_df.sort_values(ID_COLUMN).reset_index(drop=True)
    test_df = test_df.sort_values(ID_COLUMN).reset_index(drop=True)

    print(f"Train rows: {len(train_df)}")
    print(f"Test rows: {len(test_df)}")

    return train_df, test_df


def scale_features(train_df: pd.DataFrame, test_df: pd.DataFrame):
    """
    Standardize f0 to f11 using training data only.

    Why training data only:
    - prevents data leakage
    - test data should not influence preprocessing parameters
    """
    print("Scaling numeric features using StandardScaler...")

    scaler = StandardScaler()

    train_scaled = train_df.copy()
    test_scaled = test_df.copy()

    train_scaled[FEATURE_COLUMNS] = scaler.fit_transform(train_df[FEATURE_COLUMNS])
    test_scaled[FEATURE_COLUMNS] = scaler.transform(test_df[FEATURE_COLUMNS])

    scaling_params = pd.DataFrame(
        {
            "feature_name": FEATURE_COLUMNS,
            "mean_used_for_scaling": scaler.mean_,
            "scale_used_for_scaling": scaler.scale_,
        }
    )

    print("Feature scaling completed without data leakage.")

    return train_scaled, test_scaled, scaling_params


def create_split_summary(train_df: pd.DataFrame, test_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create train/test distribution summary.
    """
    records = []

    for split_name, split_df in [("train", train_df), ("test", test_df)]:
        total_rows = len(split_df)

        records.append(
            {
                "split": split_name,
                "group": "overall",
                "rows": total_rows,
                "row_share_percent": 100.0,
                "conversion_rate": round(float(split_df["conversion"].mean()), 8),
                "visit_rate": round(float(split_df["visit"].mean()), 8),
                "exposure_rate": round(float(split_df["exposure"].mean()), 8),
            }
        )

        treatment_summary = (
            split_df.groupby("treatment", as_index=False)
            .agg(
                rows=(ID_COLUMN, "count"),
                conversion_rate=("conversion", "mean"),
                visit_rate=("visit", "mean"),
                exposure_rate=("exposure", "mean"),
            )
            .sort_values("treatment")
        )

        for _, row in treatment_summary.iterrows():
            group_name = "control" if int(row["treatment"]) == 0 else "treatment"
            records.append(
                {
                    "split": split_name,
                    "group": group_name,
                    "rows": int(row["rows"]),
                    "row_share_percent": round(100.0 * int(row["rows"]) / total_rows, 4),
                    "conversion_rate": round(float(row["conversion_rate"]), 8),
                    "visit_rate": round(float(row["visit_rate"]), 8),
                    "exposure_rate": round(float(row["exposure_rate"]), 8),
                }
            )

    return pd.DataFrame(records)


def create_feature_summary(train_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create feature summary using training data only.

    Training data is used because model preprocessing decisions should be based on train data.
    """
    records = []

    for column in FEATURE_COLUMNS:
        records.append(
            {
                "feature_name": column,
                "dtype": str(train_df[column].dtype),
                "missing_count_train": int(train_df[column].isna().sum()),
                "missing_rate_train": round(float(train_df[column].isna().mean()), 8),
                "min_train": round(float(train_df[column].min()), 6),
                "max_train": round(float(train_df[column].max()), 6),
                "mean_train": round(float(train_df[column].mean()), 6),
                "std_train": round(float(train_df[column].std()), 6),
                "business_note": "Anonymized numeric feature used as ML input.",
            }
        )

    return pd.DataFrame(records)


def create_class_balance_summary(train_df: pd.DataFrame, test_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create class balance summary for conversion and visit targets.
    """
    records = []

    for split_name, split_df in [("train", train_df), ("test", test_df)]:
        for target in TARGET_COLUMNS:
            value_counts = split_df[target].value_counts().sort_index()

            for value, count in value_counts.items():
                records.append(
                    {
                        "split": split_name,
                        "target": target,
                        "target_value": int(value),
                        "row_count": int(count),
                        "row_share_percent": round(100.0 * int(count) / len(split_df), 6),
                    }
                )

    return pd.DataFrame(records)


def save_outputs(
    full_df: pd.DataFrame,
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    train_scaled: pd.DataFrame,
    test_scaled: pd.DataFrame,
    scaling_params: pd.DataFrame,
) -> Dict[str, Path]:
    """
    Save modeling outputs.
    """
    paths = {
        "modeling_dataset": MODELING_DIR / "criteo_modeling_dataset.parquet",
        "train_dataset": MODELING_DIR / "criteo_train.parquet",
        "test_dataset": MODELING_DIR / "criteo_test.parquet",
        "train_scaled_dataset": MODELING_DIR / "criteo_train_scaled.parquet",
        "test_scaled_dataset": MODELING_DIR / "criteo_test_scaled.parquet",
        "scaling_params": MODELING_DIR / "criteo_feature_scaling_params.csv",
        "split_summary": MODELING_DIR / "criteo_modeling_split_summary.csv",
        "feature_summary": MODELING_DIR / "criteo_modeling_feature_summary.csv",
        "class_balance_summary": MODELING_DIR / "criteo_class_balance_summary.csv",
        "preview_100": SAMPLE_DIR / "criteo_modeling_preview_100.csv",
        "sample_split_summary": SAMPLE_DIR / "criteo_modeling_split_summary.csv",
        "sample_feature_summary": SAMPLE_DIR / "criteo_modeling_feature_summary.csv",
        "sample_class_balance_summary": SAMPLE_DIR / "criteo_class_balance_summary.csv",
    }

    full_df.to_parquet(paths["modeling_dataset"], index=False)
    train_df.to_parquet(paths["train_dataset"], index=False)
    test_df.to_parquet(paths["test_dataset"], index=False)
    train_scaled.to_parquet(paths["train_scaled_dataset"], index=False)
    test_scaled.to_parquet(paths["test_scaled_dataset"], index=False)

    scaling_params.to_csv(paths["scaling_params"], index=False)

    split_summary = create_split_summary(train_df, test_df)
    split_summary.to_csv(paths["split_summary"], index=False)
    split_summary.to_csv(paths["sample_split_summary"], index=False)

    feature_summary = create_feature_summary(train_df)
    feature_summary.to_csv(paths["feature_summary"], index=False)
    feature_summary.to_csv(paths["sample_feature_summary"], index=False)

    class_balance_summary = create_class_balance_summary(train_df, test_df)
    class_balance_summary.to_csv(paths["class_balance_summary"], index=False)
    class_balance_summary.to_csv(paths["sample_class_balance_summary"], index=False)

    full_df.head(100).to_csv(paths["preview_100"], index=False)

    return paths


def main() -> None:
    """
    Run Phase 6 feature engineering.
    """
    print("Starting Phase 6: Feature engineering for ML and uplift modeling")

    full_df = load_clean_analytical_data()

    validate_modeling_schema(full_df)

    print("\nModeling dataset preview:")
    print(full_df.head())

    train_df, test_df = create_train_test_split(full_df, test_size=0.2, random_state=42)

    train_scaled, test_scaled, scaling_params = scale_features(train_df, test_df)

    print("\nTrain/Test split summary:")
    split_summary = create_split_summary(train_df, test_df)
    print(split_summary)

    print("\nClass balance summary:")
    class_balance_summary = create_class_balance_summary(train_df, test_df)
    print(class_balance_summary)

    output_paths = save_outputs(
        full_df=full_df,
        train_df=train_df,
        test_df=test_df,
        train_scaled=train_scaled,
        test_scaled=test_scaled,
        scaling_params=scaling_params,
    )

    print("\nPhase 6 completed successfully.")
    print("\nFiles created:")
    for name, path in output_paths.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()
