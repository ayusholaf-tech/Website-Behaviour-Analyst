# Project Data Dictionary

**Project:** Website Traffic and User Behaviour Analysis  

---

## 1. Track A — Cleaned Website Traffic Dataset (`data/Processed/website_wata_cleaned.csv`)

**Rows:** `2,000` | **Columns:** `11` (`16` in `dashboard/powerbi_data/pbi_website_traffic.csv`)

| Column Name | Type (Pandas / Oracle) | Description | Source / Rule |
|---|---|---|---|
| `page_views` | `int64` / `NUMBER(10)` | Number of pages viewed during the visit (`0`–`14`) | Preserved from raw `Page Views` |
| `session_duration` | `float64` / `NUMBER(24,16)` | Continuous session length (`0.0036`–`20.2905`; unit unverified) | Preserved from raw `Session Duration` |
| `bounce_rate` | `float64` / `NUMBER(20,18)` | Bounce proportion (`0.0079`–`0.8449`) | Preserved from raw `Bounce Rate` |
| `traffic_source` | `str` / `VARCHAR2(30)` | Channel: `Organic`, `Paid`, `Referral`, `Social`, `Direct` | Trimmed & title-cased |
| `time_on_page` | `float64` / `NUMBER(24,16)` | Time on page metric (`0.0685`–`24.7962`; unit unverified) | Preserved from raw `Time on Page` |
| `previous_visits` | `int64` / `NUMBER(10)` | Prior visits (`0`–`9`) | Preserved from raw `Previous Visits` |
| `conversion_rate` | `float64` / `NUMBER(20,18)` | Conversion rate (`0.3437`–`1.0`) | Preserved from raw `Conversion Rate` |
| `visitor_type` | `str` / `VARCHAR2(20)` | `New` (`previous_visits = 0`) or `Returning` (`>= 1`) | Derived in Phase 2 |
| `is_conversion_rate_one` | `int64` / `NUMBER(1)` | `1` if `conversion_rate = 1.0`, else `0` | Derived in Phase 2 (neutral flag) |
| `is_zero_page_views` | `int64` / `NUMBER(1)` | `1` if `page_views = 0`, else `0` | Derived in Phase 2 |
| `is_time_inconsistent` | `int64` / `NUMBER(1)` | `1` if `time_on_page > session_duration`, else `0` | **Review flag only** (units unverified) |

**Extra Power BI Columns (`pbi_website_traffic.csv`):** `record_id` (`1..2000`), `conversion_rate_group`, `zero_page_views_flag`, `time_review_flag_status`, `duration_bucket` (`0.00 - 1.00`, `1.01 - 3.00`, `3.01 - 6.00`, `6.01 - 25.00`, etc.).

---

## 2. Track B — Cleaned E-Commerce Events (`data/Processed/*_cleaned.csv`)

**Total Rows:** `19,583,742` across 5 files (`2019-Oct_cleaned.csv` to `2020-Feb_cleaned.csv`) | **Columns:** `14`

| Column Name | Type (Pandas / Oracle) | Nullable in Oracle | Description |
|---|---|---|---|
| `event_time` | `str` -> `TIMESTAMP(0)` | `NOT NULL` | UTC timestamp (`YYYY-MM-DD HH:MM:SS`) |
| `event_date` | `str` -> `DATE` | `NOT NULL` | Calendar date (`YYYY-MM-DD`) |
| `event_month` | `str` / `VARCHAR2(7)` | `NOT NULL` | Month key (`2019-10` to `2020-02`) |
| `event_hour` | `int8` / `NUMBER(2)` | `NOT NULL` | Hour of day in UTC (`0`–`23`) |
| `day_of_week` | `str` / `VARCHAR2(15)` | `NOT NULL` | Weekday name (`Monday`–`Sunday`) |
| `event_type` | `str` / `VARCHAR2(30)` | `NOT NULL` | `view`, `cart`, `remove_from_cart`, or `purchase` |
| `product_id` | `int64` / `VARCHAR2(30)` | `NOT NULL` | Product identifier |
| `category_id` | `str` / `VARCHAR2(30)` | `NOT NULL` | 19-digit category ID stored as text (`VARCHAR2`) |
| `category_code` | `str` / `VARCHAR2(255)` | `NULL` | Dot-separated category path; `'unknown'` if missing (`98.25%`) |
| `brand` | `str` / `VARCHAR2(100)` | `NULL` | Brand name (lowercase); `'unknown'` if missing (`42.20%`) |
| `price` | `float64` / `NUMBER(10,2)` | `NOT NULL` | Item price (`-79.37` to `307.60`; negative values preserved) |
| `price_flag` | `str` / `VARCHAR2(15)` | `NOT NULL` | `valid` (`>0`), `zero` (`=0`), or `negative` (`<0`) |
| `user_id` | `int64` / `VARCHAR2(30)` | `NOT NULL` | Customer identifier |
| `user_session` | `str` / `VARCHAR2(64)` | `NULL` | Session UUID; `'unknown_session'` if missing (`0.02%`) |

---

## 3. Power BI Star Schema Tables (`dashboard/powerbi_data/`)

Full column-by-column definitions for all 11 Power BI CSVs are maintained in `dashboard/data_model.md` and `reports/powerbi_data_manifest.json` (`7,085` rows total, `0` nulls).
