from pathlib import Path
from typing import Dict, List

import duckdb
import pandas as pd
import numpy as np
from scipy.stats import norm


DB_PATH = Path("data/processed/criteo/criteo_marketing.duckdb")

EXPERIMENT_DIR = Path("data/processed/experiments")
SAMPLE_DIR = Path("data/samples")
REPORT_DIR = Path("reports")

EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


METRICS = {
    "conversion": {
        "column": "conversion",
        "business_meaning": "Main business outcome. It shows whether the user converted.",
    },
    "visit": {
        "column": "visit",
        "business_meaning": "Secondary engagement outcome. It shows whether the user visited.",
    },
}


def load_metric_group_counts(connection: duckdb.DuckDBPyConnection, metric_name: str, metric_column: str) -> pd.DataFrame:
    """
    Load treatment/control group counts for one binary metric.

    For A/B testing, we need:
    - total users in control group
    - total users in treatment group
    - successful events in control group
    - successful events in treatment group
    """
    query = f"""
        SELECT
            '{metric_name}' AS metric,
            treatment,
            CASE
                WHEN treatment = 0 THEN 'Control group'
                WHEN treatment = 1 THEN 'Treatment group'
            END AS group_name,
            COUNT(*) AS users,
            SUM({metric_column}) AS successes,
            AVG({metric_column}) AS rate
        FROM criteo_events
        GROUP BY treatment
        ORDER BY treatment
    """

    df = connection.execute(query).df()

    required_groups = set(df["treatment"].tolist())
    if required_groups != {0, 1}:
        raise ValueError(
            f"A/B test requires both treatment groups 0 and 1. Found groups: {required_groups}"
        )

    return df


def run_two_proportion_z_test(metric_name: str, group_counts: pd.DataFrame, alpha: float = 0.05) -> Dict:
    """
    Run two-proportion z-test.

    Null hypothesis:
    Treatment rate = Control rate

    Alternative hypothesis:
    Treatment rate is different from Control rate

    In this project, we mainly care whether treatment rate is higher,
    but two-sided test is used as a standard conservative approach.
    """
    control = group_counts[group_counts["treatment"] == 0].iloc[0]
    treatment = group_counts[group_counts["treatment"] == 1].iloc[0]

    control_users = int(control["users"])
    treatment_users = int(treatment["users"])

    control_successes = int(control["successes"])
    treatment_successes = int(treatment["successes"])

    control_rate = control_successes / control_users
    treatment_rate = treatment_successes / treatment_users

    absolute_lift = treatment_rate - control_rate

    if control_rate == 0:
        relative_lift_percent = np.nan
    else:
        relative_lift_percent = 100.0 * absolute_lift / control_rate

    pooled_rate = (control_successes + treatment_successes) / (control_users + treatment_users)

    pooled_standard_error = np.sqrt(
        pooled_rate
        * (1 - pooled_rate)
        * ((1 / control_users) + (1 / treatment_users))
    )

    if pooled_standard_error == 0:
        z_score = np.nan
        p_value = np.nan
    else:
        z_score = absolute_lift / pooled_standard_error
        p_value = 2 * norm.sf(abs(z_score))

    unpooled_standard_error = np.sqrt(
        (control_rate * (1 - control_rate) / control_users)
        + (treatment_rate * (1 - treatment_rate) / treatment_users)
    )

    critical_value = norm.ppf(1 - alpha / 2)

    confidence_interval_lower = absolute_lift - critical_value * unpooled_standard_error
    confidence_interval_upper = absolute_lift + critical_value * unpooled_standard_error

    incremental_events_per_100k_users = absolute_lift * 100000
    estimated_incremental_events_in_treatment_group = absolute_lift * treatment_users

    is_statistically_significant = bool(p_value < alpha)

    business_conclusion = create_business_conclusion(
        metric_name=metric_name,
        absolute_lift=absolute_lift,
        p_value=p_value,
        is_statistically_significant=is_statistically_significant,
    )

    return {
        "metric": metric_name,
        "control_users": control_users,
        "treatment_users": treatment_users,
        "control_successes": control_successes,
        "treatment_successes": treatment_successes,
        "control_rate": round(control_rate, 8),
        "treatment_rate": round(treatment_rate, 8),
        "absolute_lift": round(absolute_lift, 8),
        "relative_lift_percent": round(relative_lift_percent, 4),
        "z_score": round(float(z_score), 6),
        "p_value": float(p_value),
        "alpha": alpha,
        "is_statistically_significant": is_statistically_significant,
        "confidence_level": "95%",
        "confidence_interval_lower": round(float(confidence_interval_lower), 8),
        "confidence_interval_upper": round(float(confidence_interval_upper), 8),
        "incremental_events_per_100k_users": round(float(incremental_events_per_100k_users), 2),
        "estimated_incremental_events_in_treatment_group": round(
            float(estimated_incremental_events_in_treatment_group),
            2,
        ),
        "business_conclusion": business_conclusion,
    }


def create_business_conclusion(
    metric_name: str,
    absolute_lift: float,
    p_value: float,
    is_statistically_significant: bool,
) -> str:
    """
    Create plain-English business conclusion for test result.
    """
    if is_statistically_significant and absolute_lift > 0:
        return (
            f"The treatment group shows a statistically significant positive lift in {metric_name}. "
            f"The campaign appears to improve {metric_name} compared with the control group."
        )

    if is_statistically_significant and absolute_lift < 0:
        return (
            f"The treatment group shows a statistically significant negative lift in {metric_name}. "
            f"The campaign may be hurting {metric_name} compared with the control group."
        )

    return (
        f"The observed lift in {metric_name} is not statistically significant at the selected alpha level. "
        f"The difference may be due to random variation."
    )


def create_business_report(results_df: pd.DataFrame, group_counts_df: pd.DataFrame) -> str:
    """
    Create a simple markdown business report.
    """
    lines: List[str] = []

    lines.append("# Phase 5 A/B Testing Business Report")
    lines.append("")
    lines.append("## Objective")
    lines.append("")
    lines.append(
        "This report checks whether the treatment group performed significantly better than the control group."
    )
    lines.append("")
    lines.append("The tests are performed on the cleaned DuckDB analytical table created in Phase 3.")
    lines.append("")
    lines.append("## Method")
    lines.append("")
    lines.append("- Test used: Two-proportion z-test")
    lines.append("- Confidence level: 95%")
    lines.append("- Alpha: 0.05")
    lines.append("- Tested metrics: conversion and visit")
    lines.append("")
    lines.append("## Group Counts")
    lines.append("")
    lines.append(group_counts_df.to_markdown(index=False))
    lines.append("")
    lines.append("## A/B Test Results")
    lines.append("")
    report_columns = [
        "metric",
        "control_rate",
        "treatment_rate",
        "absolute_lift",
        "relative_lift_percent",
        "p_value",
        "is_statistically_significant",
        "incremental_events_per_100k_users",
        "estimated_incremental_events_in_treatment_group",
    ]
    lines.append(results_df[report_columns].to_markdown(index=False))
    lines.append("")
    lines.append("## Business Conclusions")
    lines.append("")

    for _, row in results_df.iterrows():
        lines.append(f"### {row['metric'].title()}")
        lines.append("")
        lines.append(row["business_conclusion"])
        lines.append("")

    lines.append("## Important Note")
    lines.append("")
    lines.append(
        "This phase validates campaign lift statistically, but it does not yet decide which individual users should be targeted. "
        "That will be handled later using uplift modeling."
    )

    return "\n".join(lines)


def main() -> None:
    """
    Run Phase 5 A/B testing.
    """
    print("Starting Phase 5: A/B testing and statistical validation")

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DB_PATH}. Run Phase 3 ETL first."
        )

    connection = duckdb.connect(str(DB_PATH))

    all_group_counts = []
    all_results = []

    for metric_name, metric_config in METRICS.items():
        print(f"\nRunning A/B test for metric: {metric_name}")

        group_counts = load_metric_group_counts(
            connection=connection,
            metric_name=metric_name,
            metric_column=metric_config["column"],
        )

        print("\nGroup counts:")
        print(group_counts)

        result = run_two_proportion_z_test(
            metric_name=metric_name,
            group_counts=group_counts,
            alpha=0.05,
        )

        all_group_counts.append(group_counts)
        all_results.append(result)

        print("\nA/B test result:")
        print(pd.DataFrame([result]))

    connection.close()

    group_counts_df = pd.concat(all_group_counts, ignore_index=True)
    results_df = pd.DataFrame(all_results)

    local_group_counts_path = EXPERIMENT_DIR / "ab_test_group_counts.csv"
    sample_group_counts_path = SAMPLE_DIR / "ab_test_group_counts.csv"

    local_results_path = EXPERIMENT_DIR / "ab_test_results.csv"
    sample_results_path = SAMPLE_DIR / "ab_test_results.csv"

    group_counts_df.to_csv(local_group_counts_path, index=False)
    group_counts_df.to_csv(sample_group_counts_path, index=False)

    results_df.to_csv(local_results_path, index=False)
    results_df.to_csv(sample_results_path, index=False)

    report_text = create_business_report(results_df, group_counts_df)

    report_path = REPORT_DIR / "ab_test_business_report.md"
    sample_report_path = SAMPLE_DIR / "ab_test_business_report.md"

    report_path.write_text(report_text, encoding="utf-8")
    sample_report_path.write_text(report_text, encoding="utf-8")

    print("\nPhase 5 completed successfully.")
    print("\nFiles created:")
    print(f"- {local_group_counts_path}")
    print(f"- {sample_group_counts_path}")
    print(f"- {local_results_path}")
    print(f"- {sample_results_path}")
    print(f"- {report_path}")
    print(f"- {sample_report_path}")


if __name__ == "__main__":
    main()

