from pathlib import Path
from typing import Dict

import duckdb
import pandas as pd


DB_PATH = Path("data/processed/criteo/criteo_marketing.duckdb")
EDA_DIR = Path("data/processed/eda")
SAMPLE_DIR = Path("data/samples")
SQL_DIR = Path("sql")

EDA_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
SQL_DIR.mkdir(parents=True, exist_ok=True)


def save_query_result(
    connection: duckdb.DuckDBPyConnection,
    query_name: str,
    query: str,
    save_sample_copy: bool = False,
) -> pd.DataFrame:
    """
    Run SQL query, save result as CSV, and return dataframe.
    """
    print(f"\nRunning query: {query_name}")

    df = connection.execute(query).df()

    output_path = EDA_DIR / f"{query_name}.csv"
    df.to_csv(output_path, index=False)

    if save_sample_copy:
        sample_path = SAMPLE_DIR / f"{query_name}.csv"
        df.to_csv(sample_path, index=False)
        print(f"Saved GitHub sample copy: {sample_path}")

    print(f"Saved local output: {output_path}")
    print(df)

    return df


def get_queries() -> Dict[str, str]:
    """
    Store all SQL EDA queries.

    These queries are used for early campaign understanding.
    Final statistical testing will be done in Phase 5.
    """
    feature_summary_union = "\nUNION ALL\n".join(
        [
            f"""
            SELECT
                'f{i}' AS feature_name,
                MIN(f{i}) AS min_value,
                MAX(f{i}) AS max_value,
                AVG(f{i}) AS mean_value,
                STDDEV_SAMP(f{i}) AS std_value,
                APPROX_COUNT_DISTINCT(f{i}) AS approx_unique_count
            FROM criteo_events
            """
            for i in range(12)
        ]
    )

    queries = {
        "criteo_table_health_check": """
            SELECT
                COUNT(*) AS total_rows,
                COUNT(DISTINCT row_id) AS unique_row_ids,
                MIN(row_id) AS min_row_id,
                MAX(row_id) AS max_row_id,
                COUNT(*) - COUNT(DISTINCT row_id) AS duplicate_row_id_count
            FROM criteo_events;
        """,

        "criteo_treatment_distribution": """
            SELECT
                treatment,
                CASE
                    WHEN treatment = 0 THEN 'Control group'
                    WHEN treatment = 1 THEN 'Treatment group'
                END AS group_name,
                COUNT(*) AS row_count,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS row_share_percent
            FROM criteo_events
            GROUP BY treatment
            ORDER BY treatment;
        """,

        "criteo_campaign_kpi_summary": """
            WITH group_rates AS (
                SELECT
                    treatment,
                    COUNT(*) AS row_count,
                    SUM(conversion) AS conversions,
                    AVG(conversion) AS conversion_rate,
                    SUM(visit) AS visits,
                    AVG(visit) AS visit_rate,
                    SUM(exposure) AS exposed_users,
                    AVG(exposure) AS exposure_rate
                FROM criteo_events
                GROUP BY treatment
            ),
            pivoted AS (
                SELECT
                    MAX(CASE WHEN treatment = 0 THEN row_count END) AS control_users,
                    MAX(CASE WHEN treatment = 1 THEN row_count END) AS treatment_users,

                    MAX(CASE WHEN treatment = 0 THEN conversion_rate END) AS control_conversion_rate,
                    MAX(CASE WHEN treatment = 1 THEN conversion_rate END) AS treatment_conversion_rate,

                    MAX(CASE WHEN treatment = 0 THEN visit_rate END) AS control_visit_rate,
                    MAX(CASE WHEN treatment = 1 THEN visit_rate END) AS treatment_visit_rate,

                    MAX(CASE WHEN treatment = 0 THEN exposure_rate END) AS control_exposure_rate,
                    MAX(CASE WHEN treatment = 1 THEN exposure_rate END) AS treatment_exposure_rate
                FROM group_rates
            )
            SELECT
                'conversion' AS metric,
                control_users,
                treatment_users,
                ROUND(control_conversion_rate, 6) AS control_rate,
                ROUND(treatment_conversion_rate, 6) AS treatment_rate,
                ROUND(treatment_conversion_rate - control_conversion_rate, 6) AS absolute_lift,
                ROUND(
                    CASE
                        WHEN control_conversion_rate = 0 THEN NULL
                        ELSE 100.0 * (treatment_conversion_rate - control_conversion_rate) / control_conversion_rate
                    END,
                    4
                ) AS relative_lift_percent,
                ROUND(100000 * (treatment_conversion_rate - control_conversion_rate), 2) AS incremental_events_per_100k_users,
                'Measures whether treatment users converted more than control users.' AS business_meaning
            FROM pivoted

            UNION ALL

            SELECT
                'visit' AS metric,
                control_users,
                treatment_users,
                ROUND(control_visit_rate, 6) AS control_rate,
                ROUND(treatment_visit_rate, 6) AS treatment_rate,
                ROUND(treatment_visit_rate - control_visit_rate, 6) AS absolute_lift,
                ROUND(
                    CASE
                        WHEN control_visit_rate = 0 THEN NULL
                        ELSE 100.0 * (treatment_visit_rate - control_visit_rate) / control_visit_rate
                    END,
                    4
                ) AS relative_lift_percent,
                ROUND(100000 * (treatment_visit_rate - control_visit_rate), 2) AS incremental_events_per_100k_users,
                'Measures whether treatment users visited more than control users.' AS business_meaning
            FROM pivoted;
        """,

        "criteo_exposure_diagnostics": """
            SELECT
                treatment,
                CASE
                    WHEN treatment = 0 THEN 'Control group'
                    WHEN treatment = 1 THEN 'Treatment group'
                END AS group_name,
                COUNT(*) AS row_count,
                SUM(exposure) AS exposed_users,
                ROUND(AVG(exposure), 6) AS exposure_rate,
                ROUND(AVG(conversion), 6) AS overall_conversion_rate,
                ROUND(AVG(visit), 6) AS overall_visit_rate,
                ROUND(AVG(CASE WHEN exposure = 1 THEN conversion ELSE NULL END), 6) AS conversion_rate_exposed_users,
                ROUND(AVG(CASE WHEN exposure = 0 THEN conversion ELSE NULL END), 6) AS conversion_rate_non_exposed_users,
                ROUND(AVG(CASE WHEN exposure = 1 THEN visit ELSE NULL END), 6) AS visit_rate_exposed_users,
                ROUND(AVG(CASE WHEN exposure = 0 THEN visit ELSE NULL END), 6) AS visit_rate_non_exposed_users
            FROM criteo_events
            GROUP BY treatment
            ORDER BY treatment;
        """,

        "criteo_binary_outcome_distribution": """
            SELECT
                'treatment' AS column_name,
                treatment AS value,
                COUNT(*) AS row_count,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS row_share_percent
            FROM criteo_events
            GROUP BY treatment

            UNION ALL

            SELECT
                'conversion' AS column_name,
                conversion AS value,
                COUNT(*) AS row_count,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS row_share_percent
            FROM criteo_events
            GROUP BY conversion

            UNION ALL

            SELECT
                'visit' AS column_name,
                visit AS value,
                COUNT(*) AS row_count,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS row_share_percent
            FROM criteo_events
            GROUP BY visit

            UNION ALL

            SELECT
                'exposure' AS column_name,
                exposure AS value,
                COUNT(*) AS row_count,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS row_share_percent
            FROM criteo_events
            GROUP BY exposure

            ORDER BY column_name, value;
        """,

        "criteo_feature_summary": feature_summary_union + " ORDER BY feature_name;",
    }

    return queries


def write_sql_reference_file(queries: Dict[str, str]) -> None:
    """
    Save SQL queries into a .sql file for documentation and recruiter review.
    """
    sql_file_path = SQL_DIR / "criteo_phase_4_eda_queries.sql"

    with open(sql_file_path, "w", encoding="utf-8") as file:
        file.write("-- Phase 4: SQL EDA and Campaign KPI Queries\n")
        file.write("-- Dataset: Criteo Uplift Dataset\n")
        file.write("-- Database table: criteo_events\n\n")

        for query_name, query in queries.items():
            file.write(f"-- Query: {query_name}\n")
            file.write(query.strip())
            file.write("\n\n")

    print(f"\nSQL reference file created: {sql_file_path}")


def main() -> None:
    """
    Run Phase 4 SQL EDA.
    """
    print("Starting Phase 4: SQL EDA and campaign KPI analysis")

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DB_PATH}. Run Phase 3 ETL first."
        )

    connection = duckdb.connect(str(DB_PATH))

    queries = get_queries()
    write_sql_reference_file(queries)

    save_query_result(
        connection,
        "criteo_table_health_check",
        queries["criteo_table_health_check"],
        save_sample_copy=True,
    )

    save_query_result(
        connection,
        "criteo_treatment_distribution",
        queries["criteo_treatment_distribution"],
        save_sample_copy=True,
    )

    save_query_result(
        connection,
        "criteo_campaign_kpi_summary",
        queries["criteo_campaign_kpi_summary"],
        save_sample_copy=True,
    )

    save_query_result(
        connection,
        "criteo_exposure_diagnostics",
        queries["criteo_exposure_diagnostics"],
        save_sample_copy=True,
    )

    save_query_result(
        connection,
        "criteo_binary_outcome_distribution",
        queries["criteo_binary_outcome_distribution"],
        save_sample_copy=True,
    )

    save_query_result(
        connection,
        "criteo_feature_summary",
        queries["criteo_feature_summary"],
        save_sample_copy=True,
    )

    connection.close()

    print("\nPhase 4 SQL EDA completed successfully.")
    print("\nOutputs created in:")
    print(f"- Local EDA folder: {EDA_DIR}")
    print(f"- GitHub sample folder: {SAMPLE_DIR}")
    print(f"- SQL file: {SQL_DIR / 'criteo_phase_4_eda_queries.sql'}")


if __name__ == "__main__":
    main()
