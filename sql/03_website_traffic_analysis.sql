-- ============================================================================
-- File: sql/03_website_traffic_analysis.sql
-- Project: Website Traffic and User Behaviour Analysis (Phase 3 - Oracle SQL)
-- Track A: Website Traffic & Engagement Analysis (WEBSITE_TRAFFIC_METRICS)
--
-- EXECUTION PREREQUISITE:
--   All queries in this file REQUIRE that:
--     1. Table WEBSITE_TRAFFIC_METRICS has been created (sql/01_create_tables.sql).
--     2. Cleaned data from data/Processed/website_wata_cleaned.csv (2,000 rows)
--        has been successfully loaded into WEBSITE_TRAFFIC_METRICS.
--
-- NOTE: Keep this analysis completely separate from ECOMMERCE_EVENTS; there is
--       no common key to join the two datasets.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: Total Records & Overall Engagement Summary
-- Purpose: Shows total number of traffic records and overall averages for
--          page views, session duration, bounce rate, time on page, previous
--          visits, and conversion rate.
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                AS total_records,
    ROUND(AVG(page_views), 2)               AS avg_page_views,
    ROUND(AVG(session_duration), 4)         AS avg_session_duration,
    ROUND(AVG(bounce_rate), 4)              AS avg_bounce_rate,
    ROUND(AVG(time_on_page), 4)             AS avg_time_on_page,
    ROUND(AVG(previous_visits), 2)          AS avg_previous_visits,
    ROUND(AVG(conversion_rate), 4)          AS avg_conversion_rate
FROM website_traffic_metrics;


-- ----------------------------------------------------------------------------
-- QUERY 2: Min, Average, and Max Ranges for Key Metrics
-- Purpose: Checks the spread (minimum, average, maximum) of page views and
--          session duration to understand typical vs. extreme visits.
-- ----------------------------------------------------------------------------
SELECT
    MIN(page_views)                         AS min_page_views,
    ROUND(AVG(page_views), 2)               AS avg_page_views,
    MAX(page_views)                         AS max_page_views,
    ROUND(MIN(session_duration), 4)         AS min_session_duration,
    ROUND(AVG(session_duration), 4)         AS avg_session_duration,
    ROUND(MAX(session_duration), 4)         AS max_session_duration,
    ROUND(MIN(conversion_rate), 4)          AS min_conversion_rate,
    ROUND(MAX(conversion_rate), 4)          AS max_conversion_rate
FROM website_traffic_metrics;


-- ----------------------------------------------------------------------------
-- QUERY 3: Traffic Source Analysis
-- Purpose: Compares each marketing channel (Organic, Paid, Referral, Social,
--          Direct) on total visits, % share of traffic, engagement, and
--          conversion rate.
-- ----------------------------------------------------------------------------
SELECT
    traffic_source,
    COUNT(*)                                                        AS total_visits,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)              AS traffic_share_pct,
    ROUND(AVG(page_views), 2)                                       AS avg_page_views,
    ROUND(AVG(session_duration), 4)                                 AS avg_session_duration,
    ROUND(AVG(bounce_rate), 4)                                      AS avg_bounce_rate,
    ROUND(AVG(time_on_page), 4)                                     AS avg_time_on_page,
    ROUND(AVG(conversion_rate), 4)                                  AS avg_conversion_rate
FROM website_traffic_metrics
GROUP BY traffic_source
ORDER BY total_visits DESC;


-- ----------------------------------------------------------------------------
-- QUERY 4: New vs. Returning Visitors Analysis
-- Purpose: Compares first-time visitors (visitor_type = 'New', previous_visits = 0)
--          against repeat visitors (visitor_type = 'Returning', previous_visits >= 1).
-- ----------------------------------------------------------------------------
SELECT
    visitor_type,
    COUNT(*)                                                        AS total_visits,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)              AS visitor_share_pct,
    ROUND(AVG(page_views), 2)                                       AS avg_page_views,
    ROUND(AVG(session_duration), 4)                                 AS avg_session_duration,
    ROUND(AVG(bounce_rate), 4)                                      AS avg_bounce_rate,
    ROUND(AVG(conversion_rate), 4)                                  AS avg_conversion_rate
FROM website_traffic_metrics
GROUP BY visitor_type
ORDER BY total_visits DESC;


-- ----------------------------------------------------------------------------
-- QUERY 5: Engagement & Conversion by Number of Previous Visits
-- Purpose: Checks whether users who visit the site more times have higher
--          session duration or conversion rates.
-- ----------------------------------------------------------------------------
SELECT
    previous_visits,
    COUNT(*)                                AS total_visits,
    ROUND(AVG(page_views), 2)               AS avg_page_views,
    ROUND(AVG(session_duration), 4)         AS avg_session_duration,
    ROUND(AVG(bounce_rate), 4)              AS avg_bounce_rate,
    ROUND(AVG(conversion_rate), 4)          AS avg_conversion_rate
FROM website_traffic_metrics
GROUP BY previous_visits
ORDER BY previous_visits;


-- ----------------------------------------------------------------------------
-- QUERY 6: Conversion-Rate Analysis (conversion_rate = 1.0 vs. != 1.0)
-- Purpose: Compares the 88.65% of records where conversion_rate = 1.0 against
--          all records where conversion_rate != 1.0 to see how engagement
--          metrics differ between the two groups (without assuming every
--          non-1.0 value is below 1.0).
-- ----------------------------------------------------------------------------
SELECT
    is_conversion_rate_one,
    CASE
        WHEN is_conversion_rate_one = 1 THEN 'Conversion Rate = 1.0'
        ELSE 'Conversion Rate != 1.0'
    END                                                             AS conversion_group,
    COUNT(*)                                                        AS record_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)              AS record_pct,
    ROUND(AVG(page_views), 2)                                       AS avg_page_views,
    ROUND(AVG(session_duration), 4)                                 AS avg_session_duration,
    ROUND(AVG(time_on_page), 4)                                     AS avg_time_on_page,
    ROUND(AVG(bounce_rate), 4)                                      AS avg_bounce_rate,
    ROUND(AVG(previous_visits), 2)                                  AS avg_previous_visits,
    ROUND(AVG(conversion_rate), 4)                                  AS avg_conversion_rate
FROM website_traffic_metrics
GROUP BY is_conversion_rate_one
ORDER BY is_conversion_rate_one DESC;


-- ----------------------------------------------------------------------------
-- QUERY 7: Conversion Rate by Traffic Source and Visitor Type
-- Purpose: Combines marketing channel and new/returning status to identify which
--          channel-visitor segments convert best.
-- ----------------------------------------------------------------------------
SELECT
    traffic_source,
    visitor_type,
    COUNT(*)                                AS total_visits,
    ROUND(AVG(conversion_rate), 4)          AS avg_conversion_rate,
    SUM(is_conversion_rate_one)             AS count_cr_equals_one,
    ROUND(SUM(is_conversion_rate_one) * 100.0 / COUNT(*), 2) AS pct_cr_equals_one
FROM website_traffic_metrics
GROUP BY traffic_source, visitor_type
ORDER BY traffic_source, visitor_type;


-- ----------------------------------------------------------------------------
-- QUERY 8: Data-Quality & Review Flag Counts
-- Purpose: Counts how many rows triggered each Phase 2 analytical/review flag:
--            * is_conversion_rate_one : conversion_rate = 1.0
--            * is_zero_page_views     : page_views = 0
--            * is_time_inconsistent   : review flag (time_on_page > session_duration)
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                        AS total_records,
    SUM(is_conversion_rate_one)                                     AS cnt_conversion_rate_one,
    ROUND(SUM(is_conversion_rate_one) * 100.0 / COUNT(*), 2)        AS pct_conversion_rate_one,
    SUM(is_zero_page_views)                                         AS cnt_zero_page_views,
    ROUND(SUM(is_zero_page_views) * 100.0 / COUNT(*), 2)            AS pct_zero_page_views,
    SUM(is_time_inconsistent)                                       AS cnt_time_review_flag,
    ROUND(SUM(is_time_inconsistent) * 100.0 / COUNT(*), 2)          AS pct_time_review_flag
FROM website_traffic_metrics;


-- ----------------------------------------------------------------------------
-- QUERY 9: Sensitivity Check by Review Flag (is_time_inconsistent)
-- Purpose: Compares metrics for rows where time_on_page <= session_duration (0)
--          vs. rows flagged for review where time_on_page > session_duration (1).
-- ----------------------------------------------------------------------------
SELECT
    is_time_inconsistent,
    COUNT(*)                                AS record_count,
    ROUND(AVG(page_views), 2)               AS avg_page_views,
    ROUND(AVG(session_duration), 4)         AS avg_session_duration,
    ROUND(AVG(time_on_page), 4)             AS avg_time_on_page,
    ROUND(AVG(conversion_rate), 4)          AS avg_conversion_rate
FROM website_traffic_metrics
GROUP BY is_time_inconsistent
ORDER BY is_time_inconsistent;
