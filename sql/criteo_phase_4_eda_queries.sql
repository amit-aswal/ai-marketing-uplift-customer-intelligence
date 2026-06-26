-- Phase 4: SQL EDA and Campaign KPI Queries
-- Dataset: Criteo Uplift Dataset
-- Database table: criteo_events

-- Query: criteo_table_health_check
SELECT
                COUNT(*) AS total_rows,
                COUNT(DISTINCT row_id) AS unique_row_ids,
                MIN(row_id) AS min_row_id,
                MAX(row_id) AS max_row_id,
                COUNT(*) - COUNT(DISTINCT row_id) AS duplicate_row_id_count
            FROM criteo_events;

-- Query: criteo_treatment_distribution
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

-- Query: criteo_campaign_kpi_summary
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

-- Query: criteo_exposure_diagnostics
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

-- Query: criteo_binary_outcome_distribution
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

-- Query: criteo_feature_summary
SELECT
                'f0' AS feature_name,
                MIN(f0) AS min_value,
                MAX(f0) AS max_value,
                AVG(f0) AS mean_value,
                STDDEV_SAMP(f0) AS std_value,
                APPROX_COUNT_DISTINCT(f0) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f1' AS feature_name,
                MIN(f1) AS min_value,
                MAX(f1) AS max_value,
                AVG(f1) AS mean_value,
                STDDEV_SAMP(f1) AS std_value,
                APPROX_COUNT_DISTINCT(f1) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f2' AS feature_name,
                MIN(f2) AS min_value,
                MAX(f2) AS max_value,
                AVG(f2) AS mean_value,
                STDDEV_SAMP(f2) AS std_value,
                APPROX_COUNT_DISTINCT(f2) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f3' AS feature_name,
                MIN(f3) AS min_value,
                MAX(f3) AS max_value,
                AVG(f3) AS mean_value,
                STDDEV_SAMP(f3) AS std_value,
                APPROX_COUNT_DISTINCT(f3) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f4' AS feature_name,
                MIN(f4) AS min_value,
                MAX(f4) AS max_value,
                AVG(f4) AS mean_value,
                STDDEV_SAMP(f4) AS std_value,
                APPROX_COUNT_DISTINCT(f4) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f5' AS feature_name,
                MIN(f5) AS min_value,
                MAX(f5) AS max_value,
                AVG(f5) AS mean_value,
                STDDEV_SAMP(f5) AS std_value,
                APPROX_COUNT_DISTINCT(f5) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f6' AS feature_name,
                MIN(f6) AS min_value,
                MAX(f6) AS max_value,
                AVG(f6) AS mean_value,
                STDDEV_SAMP(f6) AS std_value,
                APPROX_COUNT_DISTINCT(f6) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f7' AS feature_name,
                MIN(f7) AS min_value,
                MAX(f7) AS max_value,
                AVG(f7) AS mean_value,
                STDDEV_SAMP(f7) AS std_value,
                APPROX_COUNT_DISTINCT(f7) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f8' AS feature_name,
                MIN(f8) AS min_value,
                MAX(f8) AS max_value,
                AVG(f8) AS mean_value,
                STDDEV_SAMP(f8) AS std_value,
                APPROX_COUNT_DISTINCT(f8) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f9' AS feature_name,
                MIN(f9) AS min_value,
                MAX(f9) AS max_value,
                AVG(f9) AS mean_value,
                STDDEV_SAMP(f9) AS std_value,
                APPROX_COUNT_DISTINCT(f9) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f10' AS feature_name,
                MIN(f10) AS min_value,
                MAX(f10) AS max_value,
                AVG(f10) AS mean_value,
                STDDEV_SAMP(f10) AS std_value,
                APPROX_COUNT_DISTINCT(f10) AS approx_unique_count
            FROM criteo_events
            
UNION ALL

            SELECT
                'f11' AS feature_name,
                MIN(f11) AS min_value,
                MAX(f11) AS max_value,
                AVG(f11) AS mean_value,
                STDDEV_SAMP(f11) AS std_value,
                APPROX_COUNT_DISTINCT(f11) AS approx_unique_count
            FROM criteo_events
             ORDER BY feature_name;

