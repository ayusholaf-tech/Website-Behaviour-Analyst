-- ============================================================================
-- File: sql/02_load_instructions.sql
-- Project: Website Traffic and User Behaviour Analysis (Phase 3 - Oracle SQL)
-- Purpose: Instructions, SQL*Loader templates, post-load indexes, and load
--          verification queries for loading the cleaned CSVs from data/Processed/.
--
-- PREREQUISITE:
--   Run sql/01_create_tables.sql first so WEBSITE_TRAFFIC_METRICS and
--   ECOMMERCE_EVENTS exist in your Oracle schema.
--
-- VERIFIED CSV TIMESTAMP & DATE FORMATS (checked against cleaned CSVs):
--   * event_time : 'YYYY-MM-DD HH:MM:SS' (e.g. 2019-10-01 00:00:00)
--                  -> Oracle format mask: "YYYY-MM-DD HH24:MI:SS"
--   * event_date : 'YYYY-MM-DD'          (e.g. 2019-10-01)
--                  -> Oracle format mask: "YYYY-MM-DD"
--
-- IMPORTANT WARNINGS:
--   * Load ONLY the cleaned files from data/Processed/. Keep data/Raw/ and
--     data/Processed/ CSV files completely unchanged.
--   * WARNING AGAINST DUPLICATE LOADS: Both SQL Developer Import ("Insert")
--     and SQL*Loader ("APPEND") add rows without checking if a file was already
--     loaded. NEVER load the same monthly CSV file twice, or you will create
--     duplicate rows in Oracle. If a load fails midway or you need to reload,
--     run TRUNCATE TABLE <table_name>; (or delete that month) first, and verify
--     row counts after every file.
--   * Do NOT run sql/03_website_traffic_analysis.sql or
--     sql/04_ecommerce_analysis.sql until the tables below are populated.
-- ============================================================================


-- ============================================================================
-- METHOD 1: ORACLE SQL DEVELOPER (GUI Import Data Wizard)
-- Best for: data/Processed/website_wata_cleaned.csv (2,000 rows)
-- Note: For the 19,583,742 e-commerce rows across 5 monthly files, Method 2
--       (SQL*Loader) is strongly recommended over SQL Developer GUI import.
-- ============================================================================
/*
Steps for SQL Developer Import (website_wata_cleaned.csv):
  1. Open Oracle SQL Developer and connect to your Oracle database.
  2. In the Connections pane, expand your user -> Tables.
  3. Right-click WEBSITE_TRAFFIC_METRICS -> choose "Import Data...".
  4. Browse and select:
       E:\Website-Behaviour-Analysi\data\Processed\website_wata_cleaned.csv
  5. Format settings:
       - Format: csv
       - Header: Checked (skips row 1 header automatically)
       - Encoding: UTF-8
       - Left/Right Enclosure: " (double quote)
  6. Import Method: Insert.
  7. Choose Columns: Select all 11 columns.
  8. Column Definition / Mapping: Verify all 11 CSV columns map 1-to-1 to the
     matching column names in WEBSITE_TRAFFIC_METRICS.
  9. Click Next -> Finish. Expect 2,000 rows inserted.

If loading the 5 monthly e-commerce CSV files via SQL Developer Import:
  - Import each of the 5 files ONE BY ONE into ECOMMERCE_EVENTS (never twice):
      1. data\Processed\2019-Oct_cleaned.csv  (3,889,128 rows)
      2. data\Processed\2019-Nov_cleaned.csv  (4,389,144 rows)
      3. data\Processed\2019-Dec_cleaned.csv  (3,349,426 rows)
      4. data\Processed\2020-Jan_cleaned.csv  (4,039,652 rows)
      5. data\Processed\2020-Feb_cleaned.csv  (3,916,392 rows)
  - Make sure "Header" is CHECKED for EVERY file so row 1 is skipped each time.
  - Set Date/Timestamp format masks in Step 4 ("Column Definition"):
      * event_time : Format = YYYY-MM-DD HH24:MI:SS
      * event_date : Format = YYYY-MM-DD
*/


-- ============================================================================
-- METHOD 2: ORACLE SQL*LOADER (Recommended for all files, especially 19.58M rows)
-- Run from Command Prompt / PowerShell where Oracle Client (sqlldr) is installed.
-- Replace <USERNAME>, <PASSWORD>, and <SERVICE_NAME> with your actual Oracle
-- credentials (for example: myuser/mypassword@localhost:1521/XEPDB1).
-- ============================================================================
/*
--- 2A. Control file for website_wata_cleaned.csv (save as load_wata.ctl) ---

OPTIONS (SKIP=1, ERRORS=50)
LOAD DATA
CHARACTERSET UTF8
INFILE 'E:\Website-Behaviour-Analysi\data\Processed\website_wata_cleaned.csv'
APPEND
INTO TABLE website_traffic_metrics
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    page_views,
    session_duration,
    bounce_rate,
    traffic_source,
    time_on_page,
    previous_visits,
    conversion_rate,
    visitor_type,
    is_conversion_rate_one,
    is_zero_page_views,
    is_time_inconsistent
)

Run command (loads 2,000 rows; SKIP=1 skips the CSV header row):
  sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_wata.ctl log=load_wata.log


--- 2B. Reusable control file for ECOMMERCE_EVENTS (save as load_ecom.ctl) ---
WHY LOAD EACH MONTHLY FILE SEPARATELY?
  In SQL*Loader, putting multiple INFILE lines in one control file causes
  SKIP=1 to skip the header row of the FIRST file only, while files 2-5
  would fail or insert their header row as bad data.
  Therefore, omit INFILE from load_ecom.ctl (or override it via data=) and
  run sqlldr 5 separate times with skip=1 on EVERY command!

Save the following as load_ecom.ctl (note: conventional path is used by default
because ECOMMERCE_EVENTS defines CHECK constraints; if you want DIRECT=TRUE
for faster loading, disable the 3 CHECK constraints first and re-enable them
after all 5 files are loaded):

OPTIONS (ERRORS=100)
LOAD DATA
CHARACTERSET UTF8
APPEND
INTO TABLE ecommerce_events
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    event_time      TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    event_date      DATE "YYYY-MM-DD",
    event_month,
    event_hour,
    day_of_week,
    event_type,
    product_id,
    category_id,
    category_code,
    brand,
    price,
    price_flag,
    user_id,
    user_session
)

Run each of the 5 monthly files SEPARATELY (do NOT run any command twice):

  1) October 2019 (skips header via skip=1; expects 3,889,128 rows):
     sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_ecom.ctl data=E:\Website-Behaviour-Analysi\data\Processed\2019-Oct_cleaned.csv skip=1 log=load_2019_oct.log

  2) November 2019 (skips header via skip=1; expects 4,389,144 rows):
     sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_ecom.ctl data=E:\Website-Behaviour-Analysi\data\Processed\2019-Nov_cleaned.csv skip=1 log=load_2019_nov.log

  3) December 2019 (skips header via skip=1; expects 3,349,426 rows):
     sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_ecom.ctl data=E:\Website-Behaviour-Analysi\data\Processed\2019-Dec_cleaned.csv skip=1 log=load_2019_dec.log

  4) January 2020 (skips header via skip=1; expects 4,039,652 rows):
     sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_ecom.ctl data=E:\Website-Behaviour-Analysi\data\Processed\2020-Jan_cleaned.csv skip=1 log=load_2020_jan.log

  5) February 2020 (skips header via skip=1; expects 3,916,392 rows):
     sqlldr userid=<USERNAME>/<PASSWORD>@<SERVICE_NAME> control=load_ecom.ctl data=E:\Website-Behaviour-Analysi\data\Processed\2020-Feb_cleaned.csv skip=1 log=load_2020_feb.log

Check each .log file after running to confirm 0 rejected rows and check
"Rows successfully loaded" before proceeding to the next file.
*/


-- ============================================================================
-- STEP 3 (RUN IN ORACLE AFTER DATA LOAD): CREATE PERFORMANCE INDEXES
-- Creating indexes AFTER loading 19,583,742 rows makes both loading and
-- indexing much faster.
-- ============================================================================
CREATE INDEX idx_wtm_traffic_source
    ON website_traffic_metrics (traffic_source);

CREATE INDEX idx_ecom_month_type
    ON ecommerce_events (event_month, event_type);

CREATE INDEX idx_ecom_date_type
    ON ecommerce_events (event_date, event_type);

CREATE INDEX idx_ecom_user_id
    ON ecommerce_events (user_id);

CREATE INDEX idx_ecom_product_id
    ON ecommerce_events (product_id);

CREATE INDEX idx_ecom_brand
    ON ecommerce_events (brand);


-- ============================================================================
-- STEP 4 (RUN IN ORACLE AFTER DATA LOAD): VERIFY LOADED ROW COUNTS
-- Expected results once all cleaned CSVs are loaded once each:
--   WEBSITE_TRAFFIC_METRICS : 2,000 rows
--   ECOMMERCE_EVENTS        : 19,583,742 rows total
--     2019-10 -> 3,889,128
--     2019-11 -> 4,389,144
--     2019-12 -> 3,349,426
--     2020-01 -> 4,039,652
--     2020-02 -> 3,916,392
--   Sum: 3,889,128 + 4,389,144 + 3,349,426 + 4,039,652 + 3,916,392 = 19,583,742
-- ============================================================================
SELECT COUNT(*) AS total_website_traffic_rows
FROM website_traffic_metrics;

SELECT
    event_month,
    COUNT(*) AS row_count
FROM ecommerce_events
GROUP BY event_month
ORDER BY event_month;

SELECT COUNT(*) AS total_ecommerce_rows
FROM ecommerce_events;
