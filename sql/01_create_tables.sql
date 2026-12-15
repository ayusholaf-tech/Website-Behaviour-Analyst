-- ============================================================================
-- File: sql/01_create_tables.sql
-- Project: Website Traffic and User Behaviour Analysis (Phase 3 - Oracle SQL)
-- Purpose: Create two separate Oracle tables for the two analytical tracks:
--            1. WEBSITE_TRAFFIC_METRICS  (from data/Processed/website_wata_cleaned.csv)
--            2. ECOMMERCE_EVENTS         (from data/Processed/2019-Oct_cleaned.csv .. 2020-Feb_cleaned.csv)
--
-- IMPORTANT NOTES:
--   * These two tables are intentionally kept separate because they have no
--     common key and come from different data sources.
--   * Column names match the cleaned CSV headers 1-to-1 for straightforward loading.
--   * Identifiers (product_id, category_id, user_id, user_session) use VARCHAR2
--     to prevent integer overflow (category_id has 19 digits) and preserve IDs.
--   * Compatible with Oracle 11g, 12c, 19c, 21c, and 23c.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- OPTIONAL CLEANUP: Uncomment the lines below only if you want to drop and
-- recreate the tables from scratch.
-- ----------------------------------------------------------------------------
-- DROP TABLE ecommerce_events PURGE;
-- DROP TABLE website_traffic_metrics PURGE;


-- ============================================================================
-- TABLE 1: WEBSITE_TRAFFIC_METRICS
-- Source CSV: data/Processed/website_wata_cleaned.csv (2,000 rows, 11 columns)
-- ============================================================================
CREATE TABLE website_traffic_metrics (
    page_views              NUMBER(10)      NOT NULL,
    session_duration        NUMBER(24, 16)  NOT NULL,
    bounce_rate             NUMBER(20, 18)  NOT NULL,
    traffic_source          VARCHAR2(30)    NOT NULL,
    time_on_page            NUMBER(24, 16)  NOT NULL,
    previous_visits         NUMBER(10)      NOT NULL,
    conversion_rate         NUMBER(20, 18)  NOT NULL,
    visitor_type            VARCHAR2(20)    NOT NULL,
    is_conversion_rate_one  NUMBER(1)       NOT NULL,
    is_zero_page_views      NUMBER(1)       NOT NULL,
    is_time_inconsistent    NUMBER(1)       NOT NULL,
    -- Check constraints ensure flag and category values stay valid
    CONSTRAINT chk_wtm_visitor_type
        CHECK (visitor_type IN ('New', 'Returning')),
    CONSTRAINT chk_wtm_cr_one_flag
        CHECK (is_conversion_rate_one IN (0, 1)),
    CONSTRAINT chk_wtm_zero_pv_flag
        CHECK (is_zero_page_views IN (0, 1)),
    CONSTRAINT chk_wtm_time_review_flag
        CHECK (is_time_inconsistent IN (0, 1))
);

COMMENT ON TABLE website_traffic_metrics IS
    'Cleaned website traffic and engagement metrics from website_wata_cleaned.csv (Track A).';
COMMENT ON COLUMN website_traffic_metrics.is_conversion_rate_one IS
    'Flag (1/0) indicating conversion_rate = 1.0 without assuming capping.';
COMMENT ON COLUMN website_traffic_metrics.is_time_inconsistent IS
    'Review flag (1/0) where time_on_page > session_duration; not an error until units are verified.';


-- ============================================================================
-- TABLE 2: ECOMMERCE_EVENTS
-- Source CSVs: data/Processed/2019-Oct_cleaned.csv through 2020-Feb_cleaned.csv
--              (19,583,742 total rows across 5 monthly files, 14 columns)
-- ============================================================================
CREATE TABLE ecommerce_events (
    event_time      TIMESTAMP(0)    NOT NULL,
    event_date      DATE            NOT NULL,
    event_month     VARCHAR2(7)     NOT NULL,
    event_hour      NUMBER(2)       NOT NULL,
    day_of_week     VARCHAR2(15)    NOT NULL,
    event_type      VARCHAR2(30)    NOT NULL,
    product_id      VARCHAR2(30)    NOT NULL,
    category_id     VARCHAR2(30)    NOT NULL,
    category_code   VARCHAR2(255)   NULL,
    brand           VARCHAR2(100)   NULL,
    price           NUMBER(10, 2)   NOT NULL,
    price_flag      VARCHAR2(15)    NOT NULL,
    user_id         VARCHAR2(30)    NOT NULL,
    user_session    VARCHAR2(64)    NULL,
    -- Check constraints validate derived hour, event type, and price status
    CONSTRAINT chk_ecom_event_hour
        CHECK (event_hour BETWEEN 0 AND 23),
    CONSTRAINT chk_ecom_event_type
        CHECK (event_type IN ('view', 'cart', 'remove_from_cart', 'purchase')),
    CONSTRAINT chk_ecom_price_flag
        CHECK (price_flag IN ('valid', 'zero', 'negative'))
);

COMMENT ON TABLE ecommerce_events IS
    'Cleaned 5-month e-commerce clickstream events from 2019-Oct_cleaned.csv to 2020-Feb_cleaned.csv (Track B).';
COMMENT ON COLUMN ecommerce_events.category_code IS
    'Dot-separated category hierarchy; populated with ''unknown'' in cleaned CSVs when missing in raw data.';
COMMENT ON COLUMN ecommerce_events.brand IS
    'Product brand; populated with ''unknown'' in cleaned CSVs when missing in raw data.';
COMMENT ON COLUMN ecommerce_events.price_flag IS
    'Price classification: valid (>0), zero (=0), or negative (<0, e.g. discount/credit adjustments).';
COMMENT ON COLUMN ecommerce_events.user_session IS
    'Session UUID; populated with ''unknown_session'' in cleaned CSVs when missing in raw data.';

-- Note: Create indexes on ECOMMERCE_EVENTS AFTER loading the 19.58M rows
-- (see sql/02_load_instructions.sql) so bulk loading runs as fast as possible.
