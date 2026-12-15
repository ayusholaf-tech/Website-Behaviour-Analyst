# Phase 3: Oracle SQL Design & Analysis Report

**Project Title:** Website Traffic and User Behaviour Analysis  
**Tech Stack:** Python, Oracle SQL, Power BI  
**Phase:** Phase 3 — Oracle SQL Schema, Loading & Analytical Queries  

---

## 1. Execution Status & Important Notice

> [!IMPORTANT]
> **Not Executed Against Oracle Database:** No Oracle CLI client (`sqlplus`, `sql`, `sqlldr`) or Oracle database connection was configured in this environment, and per project rules no guessed credentials were used. Therefore, **none of the SQL scripts were executed in Oracle**, and no query output numbers are claimed or invented here.
>
> All four `.sql` files were statically validated against the actual cleaned CSV headers in `data/Processed/` for balanced quotes/parentheses/comments, Oracle SQL compatibility, and 100% column-name accuracy.

### Prerequisite Dependencies Before Running Queries
- **`sql/03_website_traffic_analysis.sql`** requires that `WEBSITE_TRAFFIC_METRICS` has been created (`sql/01_create_tables.sql`) and successfully loaded with `data/Processed/website_wata_cleaned.csv` (`2,000` rows).
- **`sql/04_ecommerce_analysis.sql`** requires that `ECOMMERCE_EVENTS` has been created (`sql/01_create_tables.sql`) and successfully loaded with all five cleaned monthly CSVs (`2019-Oct_cleaned.csv` through `2020-Feb_cleaned.csv`, `19,583,742` rows total).

---

## 2. Analytical Architecture: Two Separate Oracle Tables

Because `website_wata_cleaned.csv` and the 5-month e-commerce clickstream files share **no common primary or foreign key** (and represent different systems and granularities), they are modeled as two independent tables:

1. **`WEBSITE_TRAFFIC_METRICS`** (Track A — Traffic Channel & Engagement Analysis)
   - Source: `data/Processed/website_wata_cleaned.csv` (`2,000` rows, `11` columns)
2. **`ECOMMERCE_EVENTS`** (Track B — E-Commerce Clickstream & Funnel Analysis)
   - Sources: `data/Processed/2019-Oct_cleaned.csv`, `2019-Nov_cleaned.csv`, `2019-Dec_cleaned.csv`, `2020-Jan_cleaned.csv`, `2020-Feb_cleaned.csv` (`19,583,742` rows total, `14` columns)

---

## 3. Oracle Table Definitions (`sql/01_create_tables.sql`)

### 3.1 Table 1: `WEBSITE_TRAFFIC_METRICS`

| Column Name | Oracle Data Type | Nullable | Purpose & Constraints |
|---|---|---|---|
| `page_views` | `NUMBER(10)` | `NOT NULL` | Integer count of page views |
| `session_duration` | `NUMBER(24, 16)` | `NOT NULL` | High-precision duration preserving original 15–16 decimal digits |
| `bounce_rate` | `NUMBER(20, 18)` | `NOT NULL` | Decimal bounce rate (`0`–`1`) |
| `traffic_source` | `VARCHAR2(30)` | `NOT NULL` | Channel (`Organic`, `Paid`, `Referral`, `Social`, `Direct`) |
| `time_on_page` | `NUMBER(24, 16)` | `NOT NULL` | High-precision time on page preserving original decimal digits |
| `previous_visits` | `NUMBER(10)` | `NOT NULL` | Integer count of prior visits |
| `conversion_rate` | `NUMBER(20, 18)` | `NOT NULL` | Decimal conversion rate |
| `visitor_type` | `VARCHAR2(20)` | `NOT NULL` | `CHECK (visitor_type IN ('New', 'Returning'))` |
| `is_conversion_rate_one` | `NUMBER(1)` | `NOT NULL` | `CHECK (IN (0, 1))` — flags rows where `conversion_rate = 1.0` |
| `is_zero_page_views` | `NUMBER(1)` | `NOT NULL` | `CHECK (IN (0, 1))` — flags rows where `page_views = 0` |
| `is_time_inconsistent` | `NUMBER(1)` | `NOT NULL` | `CHECK (IN (0, 1))` — review flag where `time_on_page > session_duration` |

### 3.2 Table 2: `ECOMMERCE_EVENTS`

| Column Name | Oracle Data Type | Nullable | Purpose & Constraints |
|---|---|---|---|
| `event_time` | `TIMESTAMP(0)` | `NOT NULL` | Exact UTC timestamp (`YYYY-MM-DD HH24:MI:SS`) |
| `event_date` | `DATE` | `NOT NULL` | Calendar date (`YYYY-MM-DD`) |
| `event_month` | `VARCHAR2(7)` | `NOT NULL` | Month key (`YYYY-MM`) |
| `event_hour` | `NUMBER(2)` | `NOT NULL` | Hour of day (`CHECK (event_hour BETWEEN 0 AND 23)`) |
| `day_of_week` | `VARCHAR2(15)` | `NOT NULL` | Weekday name (`Monday`–`Sunday`) |
| `event_type` | `VARCHAR2(30)` | `NOT NULL` | `CHECK (IN ('view', 'cart', 'remove_from_cart', 'purchase'))` |
| `product_id` | `VARCHAR2(30)` | `NOT NULL` | Product identifier stored safely as `VARCHAR2` |
| `category_id` | `VARCHAR2(30)` | `NOT NULL` | 19-digit category ID stored as `VARCHAR2` to avoid overflow |
| `category_code` | `VARCHAR2(255)` | `NULL` | Nullable hierarchical category path (`'unknown'` in cleaned CSVs) |
| `brand` | `VARCHAR2(100)` | `NULL` | Nullable brand name (`'unknown'` in cleaned CSVs) |
| `price` | `NUMBER(10, 2)` | `NOT NULL` | Product price (`-79.37` to `307.60`; negative prices flagged for investigation) |
| `price_flag` | `VARCHAR2(15)` | `NOT NULL` | `CHECK (IN ('valid', 'zero', 'negative'))` |
| `user_id` | `VARCHAR2(30)` | `NOT NULL` | Customer identifier stored as `VARCHAR2` |
| `user_session` | `VARCHAR2(64)` | `NULL` | Nullable session UUID (`'unknown_session'` in cleaned CSVs) |

---

## 4. Data Loading Guide (`sql/02_load_instructions.sql`)

1. **Small Table (`WEBSITE_TRAFFIC_METRICS` — 2,000 rows):**
   - Easily loaded using **Oracle SQL Developer → Import Data...** on `data/Processed/website_wata_cleaned.csv`, or via the provided `load_wata.ctl` SQL*Loader template.
2. **Large Table (`ECOMMERCE_EVENTS` — 19,583,742 rows across 5 files):**
   - **Recommended:** Load each of the 5 monthly CSV files **separately** using **Oracle SQL*Loader (`sqlldr`)** with `skip=1` on every command so every file's header row is skipped (`2019-Oct_cleaned.csv` through `2020-Feb_cleaned.csv`). Conventional path (`OPTIONS (ERRORS=100)`) is configured by default because `ECOMMERCE_EVENTS` defines `CHECK` constraints (`DIRECT=TRUE` can optionally be added if `CHECK` constraints are temporarily disabled and re-enabled after loading).
   - Do **not** load the same file twice (`APPEND` does not deduplicate rows).
   - Verified format masks matching the cleaned CSVs: `TIMESTAMP "YYYY-MM-DD HH24:MI:SS"` for `event_time` and `DATE "YYYY-MM-DD"` for `event_date`.
3. **Post-Load Indexing & Verification:**
   - Run the `CREATE INDEX` statements in `sql/02_load_instructions.sql` **after** loading all rows to maximize load speed.
   - Run the included `COUNT(*)` verification queries to confirm `2,000` rows in `WEBSITE_TRAFFIC_METRICS` and `19,583,742` rows in `ECOMMERCE_EVENTS`.

---

## 5. Summary of Analytical SQL Scripts

### 5.1 Website Traffic Analysis (`sql/03_website_traffic_analysis.sql` — 9 Queries)
1. **Total Records & Overall Summary:** Record count and averages for `page_views`, `session_duration`, `bounce_rate`, `time_on_page`, `previous_visits`, and `conversion_rate`.
2. **Metric Ranges:** Min, average, and max bounds for `page_views`, `session_duration`, and `conversion_rate`.
3. **Traffic Source Analysis:** Visits, `%` share (`SUM(COUNT(*)) OVER ()`), engagement averages, and conversion rate by `traffic_source`.
4. **New vs. Returning Visitors:** Comparison of `visitor_type` (`New` vs. `Returning`).
5. **Previous Visits Breakdown:** Engagement and conversion across `previous_visits` counts (`0` to `9`).
6. **Conversion-Rate Analysis:** Comparison of `Conversion Rate = 1.0` vs. `Conversion Rate != 1.0` (`is_conversion_rate_one = 1` vs. `0`).
7. **Channel × Visitor Matrix:** Combined `traffic_source` and `visitor_type` conversion analysis.
8. **Data-Quality & Review Flag Counts:** Counts and `%` for `is_conversion_rate_one`, `is_zero_page_views`, and `is_time_inconsistent`.
9. **Review-Flag Sensitivity Check:** Compares averages for `is_time_inconsistent = 0` vs. `1`.

### 5.2 E-Commerce Analysis (`sql/04_ecommerce_analysis.sql` — 16 SQL Statements)
1. **Overall Summary:** Total events, `MIN`/`MAX` `event_time`, `COUNT(DISTINCT user_id)`, and valid `user_session` count (excluding `'unknown_session'`).
2. **Event-Type Distribution:** Counts and `%` share across `view`, `cart`, `remove_from_cart`, and `purchase`.
3. **Monthly Trends:** Monthly totals, unique users, valid sessions, and funnel stage counts (`2019-10` to `2020-02`).
4. **Daily Trends:** Day-by-day events, daily active users, and purchase counts.
5. **Hourly & Day-of-Week Trends:** Peak UTC shopping hours (`0`–`23`) and Monday–Sunday activity.
6. **Event-Based Funnel Ratios:** Monthly event-count ratios (`cart/view`, `purchase/cart`, `purchase/view`) using `NULLIF` to guard against divide-by-zero (distinct from true session-level conversion rates in Query 11B).
7. **Top 10 Purchased Products:** Ranked by purchase count and valid-price purchase amount (`ROWNUM <= 10` for Oracle 11g–23c compatibility).
8. **Brand Analysis:** Named vs. `Unknown / Missing Brand` comparison (explicitly handling both `NULL` and `'unknown'`), plus Top 15 named brands (`WHERE brand IS NOT NULL AND brand <> 'unknown'`).
9. **Category Analysis:** Top 15 categories by `category_id` (since `category_code` is mostly `'unknown'`), plus Top 15 populated `category_code` values.
10. **Price & Revenue Analysis (Negative Prices Treated Carefully):**
    - Breakdown by `price_flag` (`valid`, `zero`, `negative`) and `event_type`.
    - Monthly **Valid Purchase Revenue** (`price_flag = 'valid'`) separated from **Negative-Price Rows Requiring Investigation** (`price_flag = 'negative'`), plus combined purchase sum and average valid purchased item price.
11. **User Behaviour & True Session-Level Conversion:** Average events/sessions per user, repeat purchasers (multi-session and multi-month), and true session-level conversion rate (`%` of valid non-`NULL`/non-`'unknown_session'` sessions with a purchase).

---

## 6. Validation Performed

Static validation (ad-hoc `validate_sql.py` check during Phase 3, re-verified during final audit) checked all 4 SQL files against the actual cleaned CSV headers:
- **`01_create_tables.sql`:** `14` active statements; 100% column-name match with `website_wata_cleaned.csv` (`11` columns) and `*_cleaned.csv` (`14` columns).
- **`02_load_instructions.sql`:** `9` active statements (post-load indexes and row-count checks); balanced quotes, parentheses, and comments.
- **`03_website_traffic_analysis.sql`:** `9` active queries; no outdated/unstandardized column names; Oracle-valid syntax.
- **`04_ecommerce_analysis.sql`:** `16` active queries; Oracle 11g–23c compatible (`ROWNUM` inline views, no `LIMIT` or `FROM table AS alias`).

---

## 7. How to Run Phase 3 Scripts in Oracle

1. Connect to Oracle in **SQL Developer** or **SQL*Plus**.
2. Run `sql/01_create_tables.sql` to create `WEBSITE_TRAFFIC_METRICS` and `ECOMMERCE_EVENTS`.
3. Follow `sql/02_load_instructions.sql` to load `data/Processed/website_wata_cleaned.csv` and the five `data/Processed/*_cleaned.csv` files, then run the post-load indexes and verification `SELECT COUNT(*)` queries.
4. Once both tables show the expected row counts (`2,000` and `19,583,742`), run `sql/03_website_traffic_analysis.sql` and `sql/04_ecommerce_analysis.sql`.

---

*Phase 3 complete. Proceeded to Phase 4 (Python EDA) and Phase 5 (Power BI data preparation).*
