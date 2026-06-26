from pathlib import Path
import json
from typing import Dict, Any, List

import numpy as np
import pandas as pd
from datasets import load_dataset


DATASET_NAME = "criteo/criteo-uplift"

RAW_DIR = Path("data/raw/validation")
PROCESSED_DIR = Path("data/processed/validation")
SAMPLE_DIR = Path("data/samples")

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


FEATURE_DESCRIPTIONS = {
    "f0": "Anonymized user/context feature 0 used as a modeling input.",
    "f1": "Anonymized user/context feature 1 used as a modeling input.",
    "f2": "Anonymized user/context feature 2 used as a modeling input.",
    "f3": "Anonymized user/context feature 3 used as a modeling input.",
    "f4": "Anonymized user/context feature 4 used as a modeling input.",
    "f5": "Anonymized user/context feature 5 used as a modeling input.",
    "f6": "Anonymized user/context feature 6 used as a modeling input.",
    "f7": "Anonymized user/context feature 7 used as a modeling input.",
    "f8": "Anonymized user/context feature 8 used as a modeling input.",
    "f9": "Anonymized user/context feature 9 used as a modeling input.",
    "f10": "Anonymized user/context feature 10 used as a modeling input.",
    "f11": "Anonymized user/context feature 11 used as a modeling input.",
    "treatment": "Campaign assignment indicator. 1 means treatment group, 0 means control group.",
    "conversion": "Primary business outcome. 1 means the user converted, 0 means no conversion.",
    "visit": "Secondary engagement outcome. 1 means the user visited, 0 means no visit.",
    "exposure": "Ad exposure indicator. 1 means the user was exposed to an ad, 0 means not exposed.",
}


def load_huggingface_dataset():
    """
    Load the Criteo Uplift dataset using Hugging Face Arrow format.

    Why this method is used:
    - Streaming reads rows in dataset order.
    - The streamed first rows were not representative.
    - Arrow format allows random row selection without converting the full dataset to pandas.
    """
    print(f"Loading Hugging Face dataset: {DATASET_NAME}")
    dataset = load_dataset(DATASET_NAME, split="train")
    return dataset


def random_sample_from_dataset(dataset, sample_size: int, seed: int = 42) -> pd.DataFrame:
    """
    Randomly sample rows from the full Hugging Face dataset.

    This avoids ordered sampling bias from streaming mode.
    """
    total_rows = len(dataset)
    sample_size = min(sample_size, total_rows)

    rng = np.random.default_rng(seed)
    random_indices = rng.choice(total_rows, size=sample_size, replace=False)
    random_indices = [int(index) for index in random_indices]

    df = dataset.select(random_indices).to_pandas()
    return df


def create_balanced_ab_sample(
    dataset,
    target_per_group: int = 5000,
    candidate_sizes: List[int] = [100000, 250000, 500000],
) -> pd.DataFrame:
    """
    Create a balanced sample for A/B testing validation.

    Required output:
    - 5,000 control users where treatment = 0
    - 5,000 treatment users where treatment = 1
    """
    for candidate_size in candidate_sizes:
        print(f"\nTrying random candidate sample size: {candidate_size}")

        candidate_df = random_sample_from_dataset(dataset, sample_size=candidate_size)

        if "treatment" not in candidate_df.columns:
            raise ValueError("Column 'treatment' not found. Cannot create A/B sample.")

        treatment_counts = candidate_df["treatment"].value_counts().sort_index().to_dict()
        print(f"Candidate treatment counts: {treatment_counts}")

        control_df = candidate_df[candidate_df["treatment"] == 0].head(target_per_group)
        treatment_df = candidate_df[candidate_df["treatment"] == 1].head(target_per_group)

        print(f"Control rows available: {len(control_df)}")
        print(f"Treatment rows available: {len(treatment_df)}")

        if len(control_df) >= target_per_group and len(treatment_df) >= target_per_group:
            balanced_df = pd.concat([control_df, treatment_df], ignore_index=True)
            balanced_df = balanced_df.sample(frac=1, random_state=42).reset_index(drop=True)
            print("Balanced A/B sample created successfully.")
            return balanced_df

        print("Not enough rows from both groups. Trying larger candidate sample...")

    raise ValueError("Could not create balanced sample. Increase candidate size.")


def infer_feature_type(column: str) -> str:
    """
    Assign project-level feature type.
    """
    if column.startswith("f"):
        return "anonymized_numeric_feature"
    if column == "treatment":
        return "experiment_group_indicator"
    if column in ["conversion", "visit"]:
        return "binary_outcome"
    if column == "exposure":
        return "ad_exposure_indicator"
    return "unknown"


def get_business_use(column: str) -> str:
    """
    Explain how each column will be used in the project.
    """
    if column.startswith("f"):
        return "Used as model input for conversion prediction, user segmentation, and uplift modeling."
    if column == "treatment":
        return "Used to split users into treatment and control groups for A/B testing."
    if column == "conversion":
        return "Primary outcome for measuring campaign effectiveness."
    if column == "visit":
        return "Secondary outcome for measuring campaign-driven engagement."
    if column == "exposure":
        return "Used for exposure diagnostics. Main A/B testing will use treatment assignment."
    return "Used for validation and exploratory analysis."


def build_feature_dictionary(columns: List[str]) -> pd.DataFrame:
    """
    Create feature dictionary with feature meaning and business use.
    """
    records = []

    for column in columns:
        records.append(
            {
                "feature_name": column,
                "feature_type": infer_feature_type(column),
                "feature_description": FEATURE_DESCRIPTIONS.get(
                    column,
                    "Feature available in dataset. Exact business meaning is anonymized.",
                ),
                "business_use": get_business_use(column),
            }
        )

    return pd.DataFrame(records)


def create_column_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create column-level data quality report.
    """
    records = []

    for column in df.columns:
        record = {
            "column_name": column,
            "dtype": str(df[column].dtype),
            "missing_count": int(df[column].isna().sum()),
            "missing_rate": round(float(df[column].isna().mean()), 6),
            "unique_count": int(df[column].nunique(dropna=True)),
        }

        if pd.api.types.is_numeric_dtype(df[column]):
            record.update(
                {
                    "min_value": round(float(df[column].min()), 6),
                    "max_value": round(float(df[column].max()), 6),
                    "mean_value": round(float(df[column].mean()), 6),
                    "std_value": round(float(df[column].std()), 6),
                }
            )
        else:
            record.update(
                {
                    "min_value": "",
                    "max_value": "",
                    "mean_value": "",
                    "std_value": "",
                }
            )

        records.append(record)

    return pd.DataFrame(records)


def create_treatment_group_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create treatment/control summary for validation.
    """
    agg_dict = {
        "row_count": ("treatment", "count"),
        "conversion_rate": ("conversion", "mean"),
        "visit_rate": ("visit", "mean"),
    }

    if "exposure" in df.columns:
        agg_dict["exposure_rate"] = ("exposure", "mean")

    group_summary = (
        df.groupby("treatment", as_index=False)
        .agg(**agg_dict)
        .sort_values("treatment")
    )

    for column in ["conversion_rate", "visit_rate", "exposure_rate"]:
        if column in group_summary.columns:
            group_summary[column] = group_summary[column].round(6)

    group_summary["group_name"] = group_summary["treatment"].map(
        {
            0: "Control group",
            1: "Treatment group",
        }
    )

    ordered_columns = ["treatment", "group_name", "row_count"]
    for column in ["conversion_rate", "visit_rate", "exposure_rate"]:
        if column in group_summary.columns:
            ordered_columns.append(column)

    return group_summary[ordered_columns]


def create_validation_summary(dataset, df: pd.DataFrame) -> pd.DataFrame:
    """
    Create dataset-level validation summary.
    """
    records = []

    records.append(
        {
            "metric": "dataset_name",
            "value": DATASET_NAME,
            "meaning": "Dataset used for marketing experimentation and uplift modeling.",
        }
    )

    records.append(
        {
            "metric": "full_dataset_rows",
            "value": len(dataset),
            "meaning": "Total rows available in the Hugging Face dataset.",
        }
    )

    records.append(
        {
            "metric": "sample_rows",
            "value": len(df),
            "meaning": "Rows extracted for local validation and GitHub-readable sample.",
        }
    )

    records.append(
        {
            "metric": "column_count",
            "value": len(df.columns),
            "meaning": "Number of columns found in the sample.",
        }
    )

    records.append(
        {
            "metric": "columns",
            "value": ", ".join(df.columns),
            "meaning": "Available dataset columns.",
        }
    )

    records.append(
        {
            "metric": "treatment_unique_values",
            "value": json.dumps(sorted([int(x) for x in df["treatment"].unique().tolist()])),
            "meaning": "Confirms both treatment and control groups exist.",
        }
    )

    for column in ["treatment", "conversion", "visit", "exposure"]:
        if column in df.columns:
            records.append(
                {
                    "metric": f"{column}_mean",
                    "value": round(float(df[column].mean()), 6),
                    "meaning": f"Average value of {column}. For binary columns, this is the rate.",
                }
            )

    records.append(
        {
            "metric": "missing_values_by_column",
            "value": json.dumps(df.isna().sum().to_dict()),
            "meaning": "Missing value count by column in the sample.",
        }
    )

    return pd.DataFrame(records)


def main() -> None:
    """
    Run Phase 2 dataset audit and sample extraction.
    """
    print("Starting Phase 2: Criteo dataset audit and sample extraction")

    dataset = load_huggingface_dataset()

    print("\nDataset metadata loaded.")
    print(f"Full dataset rows: {len(dataset)}")
    print(f"Dataset columns: {dataset.column_names}")

    balanced_df = create_balanced_ab_sample(dataset, target_per_group=5000)

    print("\nBalanced sample created.")
    print(f"Balanced sample rows: {len(balanced_df)}")
    print("\nTreatment distribution:")
    print(balanced_df["treatment"].value_counts().sort_index())

    print("\nFirst 5 rows:")
    print(balanced_df.head())

    sample_csv_path = SAMPLE_DIR / "criteo_uplift_balanced_sample_10000.csv"
    balanced_df.to_csv(sample_csv_path, index=False)

    raw_parquet_path = RAW_DIR / "criteo_uplift_balanced_validation_sample.parquet"
    balanced_df.to_parquet(raw_parquet_path, index=False)

    feature_dictionary = build_feature_dictionary(list(balanced_df.columns))
    feature_dictionary_path = SAMPLE_DIR / "criteo_feature_dictionary.csv"
    feature_dictionary.to_csv(feature_dictionary_path, index=False)

    quality_report = create_column_quality_report(balanced_df)
    quality_report_path = PROCESSED_DIR / "criteo_column_quality_report.csv"
    quality_report.to_csv(quality_report_path, index=False)

    group_summary = create_treatment_group_summary(balanced_df)
    group_summary_path = PROCESSED_DIR / "criteo_treatment_group_summary.csv"
    group_summary.to_csv(group_summary_path, index=False)

    validation_summary = create_validation_summary(dataset, balanced_df)
    validation_summary_path = PROCESSED_DIR / "criteo_validation_summary.csv"
    validation_summary.to_csv(validation_summary_path, index=False)

    print("\nTreatment/Control Summary:")
    print(group_summary)

    print("\nColumn Quality Report:")
    print(quality_report)

    print("\nValidation Summary:")
    print(validation_summary)

    print("\nPhase 2 completed successfully.")
    print("\nFiles created:")
    print(f"- {sample_csv_path}")
    print(f"- {raw_parquet_path}")
    print(f"- {feature_dictionary_path}")
    print(f"- {quality_report_path}")
    print(f"- {group_summary_path}")
    print(f"- {validation_summary_path}")


if __name__ == "__main__":
    main()
