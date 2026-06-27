from pathlib import Path
import json
from typing import Dict

import duckdb
import numpy as np
import pandas as pd
from datasets import load_dataset


DATASET_NAME = "criteo/criteo-uplift"

PROCESSED_DIR = Path("data/processed/criteo")
SAMPLE_DIR = Path("data/samples")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


REQUIRED_COLUMNS = [
    "f0",
    "f1",
    "f2",
    "f3",
    "f4",
    "f5",
    "f6",
    "f7",
    "f8",
    "f9",
    "f10",
    "f11",
    "treatment",
    "conversion",
    "visit",
    "exposure",
]

FEATURE_COLUMNS = [f"f{i}" for i in range(12)]
BINARY_COLUMNS = ["treatment", "conversion", "visit", "exposure"]


def load_criteo_dataset():
    """
    Load Criteo Uplift dataset from Hugging Face.

    This returns an Arrow-backed Hugging Face dataset.
    We do not immediately convert the full dataset to pandas because the
    full dataset has more than 13 million rows.
    """
    print(f"Loading dataset from Hugging Face: {DATASET_NAME}")
    dataset = load_dataset(DATASET_NAME, split="train")
    return dataset


def create_natural_random_sample(dataset, sample_size: int = 500000, seed: int = 42) -> pd.DataFrame:
    """
    Create a natural random sample from the full dataset.

    Why natural sample:
    - It keeps the original dataset distribution.
    - It is better for realistic EDA and campaign overview.
    - Balanced sample from Phase 2 is only for validation and controlled testing.

    For laptop performance, we start with 500,000 rows.
    """
    total_rows = len(dataset)
    sample_size = min(sample_size, total_rows)

    print(f"Full dataset rows: {total_rows}")
    print(f"Creating natural random sample: {sample_size} rows")

    rng = np.random.default_rng(seed)
    random_indices = rng.choice(total_rows, size=sample_size, replace=False)
    random_indices = [int(index) for index in random_indices]

    df = dataset.select(random_indices).to_pandas()
    return df


def validate_schema(df: pd.DataFrame) -> None:
    """
    Validate that all required project columns exist.
    """
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    print("Schema validation passed. All required columns are present.")


def clean_criteo_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean Criteo data for analytical use.

    Cleaning steps:
    1. Keep required columns only.
    2. Convert f0 to f11 into float32.
    3. Convert treatment, conversion, visit, exposure into int8.
    4. Remove rows with missing required values.
    5. Audit duplicate-looking rows without removing them.
    6. Add row_id for tracking.
    """
    print("Starting data cleaning...")

    cleaned = df[REQUIRED_COLUMNS].copy()

    for column in FEATURE_COLUMNS:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce").astype("float32")

    for column in BINARY_COLUMNS:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    rows_before_missing_drop = len(cleaned)
    cleaned = cleaned.dropna(subset=REQUIRED_COLUMNS)
    rows_after_missing_drop = len(cleaned)
    missing_rows_dropped = rows_before_missing_drop - rows_after_missing_drop

    for column in BINARY_COLUMNS:
        cleaned[column] = cleaned[column].astype("int8")

    duplicate_like_row_count = int(cleaned.duplicated().sum())
    duplicate_like_row_rate = duplicate_like_row_count / len(cleaned) if len(cleaned) > 0 else 0

    cleaned.insert(0, "row_id", range(1, len(cleaned) + 1))

    print(f"Rows before missing-value drop: {rows_before_missing_drop}")
    print(f"Rows after missing-value drop: {rows_after_missing_drop}")
    print(f"Rows dropped due to missing values: {missing_rows_dropped}")
    print(f"Duplicate-like rows found but kept: {duplicate_like_row_count}")
    print(f"Duplicate-like row rate: {duplicate_like_row_rate:.6f}")
    print(f"Final cleaned rows: {len(cleaned)}")

    return cleaned


def get_binary_column_meaning(column: str) -> str:
    """
    Explain business meaning of binary columns.
    """
    meanings = {
        "treatment": "1 means treatment group, 0 means control group.",
        "conversion": "1 means user converted, 0 means user did not convert.",
        "visit": "1 means user visited, 0 means user did not visit.",
        "exposure": "1 means user was exposed to an ad, 0 means user was not exposed.",
    }
    return meanings.get(column, "Binary indicator column.")


def validate_binary_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate that binary columns contain only 0 and 1.
    """
    records = []

    for column in BINARY_COLUMNS:
        unique_values = sorted(df[column].dropna().unique().tolist())
        is_valid_binary = set(unique_values).issubset({0, 1})

        records.append(
            {
                "column_name": column,
                "unique_values": json.dumps([int(value) for value in unique_values]),
                "is_valid_binary": is_valid_binary,
                "business_meaning": get_binary_column_meaning(column),
            }
        )

        if not is_valid_binary:
            raise ValueError(f"Column {column} has non-binary values: {unique_values}")

    print("Binary column validation passed.")
    return pd.DataFrame(records)


def create_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create column-level data quality report.

    This report helps us understand:
    - data type
    - missing values
    - unique values
    - min/max/mean/std for numeric columns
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


def create_duplicate_policy_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create duplicate policy report.

    Important:
    - The Criteo dataset does not provide a visible unique user ID.
    - Exact duplicate-looking rows may still represent different users.
    - Therefore, duplicate-looking rows are audited but not removed.
    """
    analysis_columns = [column for column in df.columns if column != "row_id"]
    duplicate_like_count = int(df.duplicated(subset=analysis_columns).sum())
    total_rows = int(len(df))
    duplicate_like_rate = duplicate_like_count / total_rows if total_rows > 0 else 0

    return pd.DataFrame(
        [
            {
                "policy_item": "duplicate_handling",
                "value": "duplicate-looking rows audited but kept",
                "reason": "No visible unique user ID exists in the dataset. Exact duplicate-looking rows may represent different users.",
            },
            {
                "policy_item": "total_rows_checked",
                "value": total_rows,
                "reason": "Rows checked after missing-value cleaning.",
            },
            {
                "policy_item": "duplicate_like_rows",
                "value": duplicate_like_count,
                "reason": "Rows that look identical across feature and outcome columns.",
            },
            {
                "policy_item": "duplicate_like_row_rate",
                "value": round(float(duplicate_like_rate), 6),
                "reason": "Share of duplicate-looking rows in the cleaned analytical sample.",
            },
        ]
    )


def create_ab_readiness_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create treatment/control readiness summary.

    This is not the final A/B test.
    It only confirms whether data is ready for A/B testing.
    """
    summary = (
        df.groupby("treatment", as_index=False)
        .agg(
            row_count=("row_id", "count"),
            conversion_rate=("conversion", "mean"),
            visit_rate=("visit", "mean"),
            exposure_rate=("exposure", "mean"),
        )
        .sort_values("treatment")
    )

    summary["group_name"] = summary["treatment"].map(
        {
            0: "Control group",
            1: "Treatment group",
        }
    )

    for column in ["conversion_rate", "visit_rate", "exposure_rate"]:
        summary[column] = summary[column].round(6)

    return summary[
        [
            "treatment",
            "group_name",
            "row_count",
            "conversion_rate",
            "visit_rate",
            "exposure_rate",
        ]
    ]


def save_outputs(cleaned_df: pd.DataFrame) -> Dict[str, Path]:
    """
    Save all ETL outputs.

    Files saved:
    - clean Parquet file
    - 100-row GitHub preview CSV
    - data quality report
    - binary validation report
    - A/B readiness summary
    - DuckDB database
    """
    parquet_path = PROCESSED_DIR / "criteo_analytical_sample.parquet"
    preview_path = SAMPLE_DIR / "criteo_etl_preview_100.csv"
    quality_report_path = PROCESSED_DIR / "criteo_etl_quality_report.csv"
    duplicate_policy_path = PROCESSED_DIR / "criteo_duplicate_policy_report.csv"
    binary_validation_path = PROCESSED_DIR / "criteo_binary_validation_report.csv"
    ab_readiness_path = PROCESSED_DIR / "criteo_ab_readiness_summary.csv"
    duckdb_path = PROCESSED_DIR / "criteo_marketing.duckdb"

    cleaned_df.to_parquet(parquet_path, index=False)
    cleaned_df.head(100).to_csv(preview_path, index=False)

    quality_report = create_quality_report(cleaned_df)
    quality_report.to_csv(quality_report_path, index=False)

    duplicate_policy = create_duplicate_policy_report(cleaned_df)
    duplicate_policy.to_csv(duplicate_policy_path, index=False)

    binary_validation = validate_binary_columns(cleaned_df)
    binary_validation.to_csv(binary_validation_path, index=False)

    ab_readiness = create_ab_readiness_summary(cleaned_df)
    ab_readiness.to_csv(ab_readiness_path, index=False)

    print("Creating DuckDB database...")

    parquet_abs_path = parquet_path.resolve().as_posix()
    duckdb_abs_path = duckdb_path.resolve().as_posix()

    connection = duckdb.connect(duckdb_abs_path)

    connection.execute("DROP TABLE IF EXISTS criteo_events")
    connection.execute(
        f"""
        CREATE TABLE criteo_events AS
        SELECT *
        FROM read_parquet('{parquet_abs_path}')
        """
    )

    connection.execute("DROP VIEW IF EXISTS ab_readiness_summary")
    connection.execute(
        """
        CREATE VIEW ab_readiness_summary AS
        SELECT
            treatment,
            CASE
                WHEN treatment = 0 THEN 'Control group'
                WHEN treatment = 1 THEN 'Treatment group'
            END AS group_name,
            COUNT(*) AS row_count,
            AVG(conversion) AS conversion_rate,
            AVG(visit) AS visit_rate,
            AVG(exposure) AS exposure_rate
        FROM criteo_events
        GROUP BY treatment
        ORDER BY treatment
        """
    )

    row_count = connection.execute("SELECT COUNT(*) FROM criteo_events").fetchone()[0]
    print(f"DuckDB table created. criteo_events row count: {row_count}")

    connection.close()

    return {
        "parquet_path": parquet_path,
        "preview_path": preview_path,
        "quality_report_path": quality_report_path,
        "duplicate_policy_path": duplicate_policy_path,
        "binary_validation_path": binary_validation_path,
        "ab_readiness_path": ab_readiness_path,
        "duckdb_path": duckdb_path,
    }


def main() -> None:
    """
    Build clean analytical layer for Criteo Uplift dataset.
    """
    print("Starting Phase 3: ETL and clean analytical layer")

    dataset = load_criteo_dataset()

    raw_df = create_natural_random_sample(dataset, sample_size=500000)

    print("\nRaw sample loaded.")
    print(f"Raw sample shape: {raw_df.shape}")

    validate_schema(raw_df)

    cleaned_df = clean_criteo_data(raw_df)

    print("\nCleaned dataset shape:")
    print(cleaned_df.shape)

    print("\nCleaned dataset preview:")
    print(cleaned_df.head())

    print("\nA/B readiness summary:")
    ab_summary = create_ab_readiness_summary(cleaned_df)
    print(ab_summary)

    output_paths = save_outputs(cleaned_df)

    print("\nPhase 3 completed successfully.")
    print("\nFiles created:")
    for name, path in output_paths.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()
