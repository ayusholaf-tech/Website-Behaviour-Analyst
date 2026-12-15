-- ============================================================================
-- File: sql/04_ecommerce_analysis.sql
-- Project: Website Traffic and User Behaviour Analysis (Phase 3 - Oracle SQL)
-- Track B: E-Commerce Clickstream & Funnel Analysis (ECOMMERCE_EVENTS)
--
-- EXECUTION PREREQUISITE:
--   All queries in this file REQUIRE that:
--     1. Table ECOMMERCE_EVENTS has been created (sql/01_create_tables.sql).
--     2. All 5 cleaned monthly CSV files (2019-Oct_cleaned.csv through
--        2020-Feb_cleaned.csv, 19,583,742 total rows) have been successfully
--        loaded into ECOMMERCE_EVENTS.
--
-- NOTE: Keep this analysis completely separate from WEBSITE_TRAFFIC_METRICS;
--       there is no common key to join the two datasets.
--       Top-N queries use inline views with ROWNUM for compatibility across
--       Oracle 11g, 12c, 19c, 21c, and 23c.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: Total Events, Date Coverage, Unique Users, and Valid Sessions
-- Purpose: High-level summary of the entire 5-month e-commerce dataset.
--          Excludes NULL and 'unknown_session' when counting distinct valid sessions.
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                                AS total_events,
    MIN(event_time)                                                         AS earliest_event_time,
    MAX(event_time)                                                         AS latest_event_time,
    COUNT(DISTINCT user_id)                                                 AS unique_users,
    COUNT(DISTINCT CASE
        WHEN user_session IS NOT NULL AND user_session <> 'unknown_session'
        THEN user_session
    END)                                                                    AS unique_valid_sessions,
    SUM(CASE
        WHEN user_session IS NULL OR user_session = 'unknown_session' THEN 1
        ELSE 0
    END)                                                                    AS unknown_session_events
FROM ecommerce_events;


-- ----------------------------------------------------------------------------
-- QUERY 2: Event-Type Distribution (Overall Funnel Volume)
-- Purpose: Shows how many times users viewed products, added to cart,
--          removed from cart, or completed a purchase, plus % share.
-- ----------------------------------------------------------------------------
SELECT
    event_type,
    COUNT(*)                                                        AS event_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)              AS event_share_pct
FROM ecommerce_events
GROUP BY event_type
ORDER BY event_count DESC;


-- ----------------------------------------------------------------------------
-- QUERY 3: Monthly Event Trends & Funnel Summary
-- Purpose: Compares monthly activity (2019-10 through 2020-02) across total
--          events, unique users, valid sessions, and each funnel stage.
-- ----------------------------------------------------------------------------
SELECT
    event_month,
    COUNT(*)                                                                AS total_events,
    COUNT(DISTINCT user_id)                                                 AS unique_users,
    COUNT(DISTINCT CASE
        WHEN user_session IS NOT NULL AND user_session <> 'unknown_session'
        THEN user_session
    END)                                                                    AS unique_valid_sessions,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                    AS view_events,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)                    AS cart_events,
    SUM(CASE WHEN event_type = 'remove_from_cart' THEN 1 ELSE 0 END)        AS remove_events,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)                AS purchase_events
FROM ecommerce_events
GROUP BY event_month
ORDER BY event_month;


-- ----------------------------------------------------------------------------
-- QUERY 4: Daily Event Trends
-- Purpose: Tracks day-by-day traffic and purchase volume to spot spikes
--          (for example, promotional days or seasonal peaks).
-- ----------------------------------------------------------------------------
SELECT
    event_date,
    day_of_week,
    COUNT(*)                                                        AS total_events,
    COUNT(DISTINCT user_id)                                         AS daily_active_users,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)            AS view_events,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)            AS cart_events,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)        AS purchase_events
FROM ecommerce_events
GROUP BY event_date, day_of_week
ORDER BY event_date;


-- ----------------------------------------------------------------------------
-- QUERY 5: Traffic & Purchases by Hour of Day (UTC) and Day of Week
-- Purpose: Identifies peak shopping hours (0-23 UTC) and busiest days of
--          the week for user engagement and purchases.
-- ----------------------------------------------------------------------------
SELECT
    event_hour,
    COUNT(*)                                                        AS total_events,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)        AS purchase_events,
    ROUND(
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0),
        2
    )                                                               AS purchase_share_pct
FROM ecommerce_events
GROUP BY event_hour
ORDER BY event_hour;

SELECT
    day_of_week,
    COUNT(*)                                                        AS total_events,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)            AS view_events,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)            AS cart_events,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)        AS purchase_events
FROM ecommerce_events
GROUP BY day_of_week
ORDER BY
    CASE day_of_week
        WHEN 'Monday'    THEN 1
        WHEN 'Tuesday'   THEN 2
        WHEN 'Wednesday' THEN 3
        WHEN 'Thursday'  THEN 4
        WHEN 'Friday'    THEN 5
        WHEN 'Saturday'  THEN 6
        WHEN 'Sunday'    THEN 7
    END;


-- ----------------------------------------------------------------------------
-- QUERY 6: Event-Based Funnel Ratios (View -> Cart -> Purchase)
-- Purpose: Computes EVENT-BASED funnel ratios per month (for example,
--          total cart events divided by total view events).
-- IMPORTANT DISTINCTION:
--   These are aggregate event-count ratios, NOT true session-level conversion
--   rates, because a single user session can contain multiple views, cart
--   additions, or purchases. For true session-level conversion (% of valid
--   sessions that result in a purchase), see QUERY 11B.
-- ----------------------------------------------------------------------------
SELECT
    event_month,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)            AS views,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)            AS carts,
    SUM(CASE WHEN event_type = 'remove_from_cart' THEN 1 ELSE 0 END) AS removals,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)        AS purchases,
    ROUND(
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END), 0),
        2
    )                                                               AS cart_to_view_event_ratio_pct,
    ROUND(
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END), 0),
        2
    )                                                               AS purchase_to_cart_event_ratio_pct,
    ROUND(
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END), 0),
        2
    )                                                               AS purchase_to_view_event_ratio_pct
FROM ecommerce_events
GROUP BY event_month
ORDER BY event_month;


-- ----------------------------------------------------------------------------
-- QUERY 7: Top 10 Most Purchased Products (with Valid Prices)
-- Purpose: Ranks products by total purchases and gross valid revenue,
--          also showing total views and cart additions for each product.
-- ----------------------------------------------------------------------------
SELECT *
FROM (
    SELECT
        product_id,
        COALESCE(MAX(CASE WHEN brand IS NOT NULL AND brand <> 'unknown' THEN brand END), 'unknown') AS brand,
        MAX(category_id)                                                    AS category_id,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                AS total_views,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)                AS total_carts,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS total_purchases,
        ROUND(SUM(CASE
            WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
            ELSE 0
        END), 2)                                                            AS gross_valid_revenue
    FROM ecommerce_events
    GROUP BY product_id
    ORDER BY total_purchases DESC
)
WHERE ROWNUM <= 10;


-- ----------------------------------------------------------------------------
-- QUERY 8: Brand Analysis (Top 15 Named Brands + Unknown/NULL Brand Comparison)
-- Purpose: Evaluates product engagement and valid-price purchase totals by
--          brand. Both queries handle NULL and 'unknown' consistently because
--          brand is defined as a nullable column in 01_create_tables.sql.
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN brand IS NULL OR brand = 'unknown' THEN 'Unknown / Missing Brand'
        ELSE 'Named Brand'
    END                                                                     AS brand_status,
    COUNT(*)                                                                AS total_events,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)                AS total_purchases,
    ROUND(SUM(CASE
        WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
        ELSE 0
    END), 2)                                                                AS valid_purchase_amount
FROM ecommerce_events
GROUP BY
    CASE
        WHEN brand IS NULL OR brand = 'unknown' THEN 'Unknown / Missing Brand'
        ELSE 'Named Brand'
    END;

SELECT *
FROM (
    SELECT
        brand,
        COUNT(*)                                                            AS total_events,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                AS total_views,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)                AS total_carts,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS total_purchases,
        ROUND(SUM(CASE
            WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
            ELSE 0
        END), 2)                                                            AS valid_purchase_amount
    FROM ecommerce_events
    WHERE brand IS NOT NULL
      AND brand <> 'unknown'
    GROUP BY brand
    ORDER BY valid_purchase_amount DESC
)
WHERE ROWNUM <= 15;


-- ----------------------------------------------------------------------------
-- QUERY 9: Category Analysis (by category_id and Known category_code)
-- Purpose: Because category_code is 'unknown' for 98.25% of rows, query 9A
--          ranks top 15 categories by category_id, while 9B summarizes the
--          populated category_code values (where category_code <> 'unknown').
-- ----------------------------------------------------------------------------
-- 9A: Top 15 Category IDs by Gross Valid Revenue
SELECT *
FROM (
    SELECT
        category_id,
        COALESCE(MAX(CASE WHEN category_code IS NOT NULL AND category_code <> 'unknown' THEN category_code END), 'unknown') AS sample_category_code,
        COUNT(*)                                                            AS total_events,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                AS total_views,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS total_purchases,
        ROUND(SUM(CASE
            WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
            ELSE 0
        END), 2)                                                            AS gross_valid_revenue
    FROM ecommerce_events
    GROUP BY category_id
    ORDER BY gross_valid_revenue DESC
)
WHERE ROWNUM <= 15;

-- 9B: Top 15 Named Category Codes (Excluding 'unknown')
SELECT *
FROM (
    SELECT
        category_code,
        COUNT(*)                                                            AS total_events,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                AS total_views,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS total_purchases,
        ROUND(SUM(CASE
            WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
            ELSE 0
        END), 2)                                                            AS gross_valid_revenue
    FROM ecommerce_events
    WHERE category_code IS NOT NULL
      AND category_code <> 'unknown'
    GROUP BY category_code
    ORDER BY total_events DESC
)
WHERE ROWNUM <= 15;


-- ----------------------------------------------------------------------------
-- QUERY 10: Price & Revenue Analysis (Treating Negative Prices Carefully)
-- Purpose: Uses price_flag ('valid', 'zero', 'negative') so negative-price
--          rows are isolated and reported separately as values requiring
--          investigation (for example, to verify whether they stem from
--          refunds, promotional entries, or data anomalies) rather than
--          replacing them with zero or mixing them into positive item prices.
-- ----------------------------------------------------------------------------
-- 10A: Event Counts and Price Ranges by price_flag and event_type
SELECT
    price_flag,
    event_type,
    COUNT(*)                                AS event_count,
    ROUND(MIN(price), 2)                    AS min_price,
    ROUND(AVG(price), 2)                    AS avg_price,
    ROUND(MAX(price), 2)                    AS max_price,
    ROUND(SUM(price), 2)                    AS sum_price
FROM ecommerce_events
GROUP BY price_flag, event_type
ORDER BY price_flag, event_type;

-- 10B: Monthly Valid Purchase Totals vs. Negative-Price Rows Requiring Investigation
SELECT
    event_month,
    SUM(CASE WHEN event_type = 'purchase' AND price_flag = 'valid' THEN 1 ELSE 0 END)    AS valid_purchase_items,
    ROUND(SUM(CASE
        WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
        ELSE 0
    END), 2)                                                                             AS valid_purchase_revenue,
    SUM(CASE WHEN event_type = 'purchase' AND price_flag = 'negative' THEN 1 ELSE 0 END) AS negative_price_purchase_rows,
    ROUND(SUM(CASE
        WHEN event_type = 'purchase' AND price_flag = 'negative' THEN price
        ELSE 0
    END), 2)                                                                             AS negative_price_sum,
    ROUND(SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END), 2)               AS total_purchase_sum_incl_neg,
    ROUND(AVG(CASE
        WHEN event_type = 'purchase' AND price_flag = 'valid' THEN price
    END), 2)                                                                             AS avg_valid_purchased_item_price
FROM ecommerce_events
GROUP BY event_month
ORDER BY event_month;


-- ----------------------------------------------------------------------------
-- QUERY 11: Basic User Behaviour & Session-Level Conversion Analysis
-- Purpose: 11A computes user-level engagement averages and repeat-buyer counts.
--          11B computes the true SESSION-LEVEL conversion rate (% of valid
--          sessions that contain at least one purchase event), in contrast to
--          the aggregate event-count funnel ratios in QUERY 6.
-- ----------------------------------------------------------------------------
-- 11A: User Engagement & Repeat Purchaser Summary
SELECT
    COUNT(*)                                                                AS total_users,
    ROUND(AVG(total_events), 2)                                             AS avg_events_per_user,
    ROUND(AVG(valid_sessions), 2)                                           AS avg_sessions_per_user,
    SUM(CASE WHEN purchase_events >= 1 THEN 1 ELSE 0 END)                   AS buying_users,
    SUM(CASE WHEN purchase_sessions >= 2 THEN 1 ELSE 0 END)                 AS repeat_session_buyers,
    SUM(CASE WHEN active_purchase_months >= 2 THEN 1 ELSE 0 END)            AS multi_month_buyers
FROM (
    SELECT
        user_id,
        COUNT(*)                                                            AS total_events,
        COUNT(DISTINCT CASE
            WHEN user_session IS NOT NULL AND user_session <> 'unknown_session'
            THEN user_session
        END)                                                                AS valid_sessions,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS purchase_events,
        COUNT(DISTINCT CASE
            WHEN event_type = 'purchase'
             AND user_session IS NOT NULL
             AND user_session <> 'unknown_session'
            THEN user_session
        END)                                                                AS purchase_sessions,
        COUNT(DISTINCT CASE
            WHEN event_type = 'purchase' THEN event_month
        END)                                                                AS active_purchase_months
    FROM ecommerce_events
    GROUP BY user_id
);

-- 11B: True Session-Level Conversion Rate (Valid Sessions Only)
SELECT
    COUNT(*)                                                                AS total_valid_sessions,
    SUM(has_view)                                                           AS sessions_with_view,
    SUM(has_cart)                                                           AS sessions_with_cart,
    SUM(has_purchase)                                                       AS sessions_with_purchase,
    ROUND(SUM(has_purchase) * 100.0 / NULLIF(COUNT(*), 0), 2)               AS session_conversion_rate_pct,
    ROUND(AVG(session_events), 2)                                           AS avg_events_per_session
FROM (
    SELECT
        user_session,
        COUNT(*)                                                            AS session_events,
        MAX(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)                AS has_view,
        MAX(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)                AS has_cart,
        MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)            AS has_purchase
    FROM ecommerce_events
    WHERE user_session IS NOT NULL
      AND user_session <> 'unknown_session'
    GROUP BY user_session
);
