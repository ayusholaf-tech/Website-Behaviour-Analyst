# Final Project Report: Website Traffic and User Behaviour Analysis

---

## 1. Title Page

- **Project Title:** Website Traffic and User Behaviour Analysis  
- **Program:** Bachelor of Technology (B.Tech) — Capstone / Academic Data Analytics Project  
- **Primary Technologies:** Python (3.11.9), Oracle SQL, Microsoft Power BI  
- **Date:** December 2026  
- **Repository Root:** `E:\Website-Behaviour-Analysi`  

---

## 2. Abstract

Modern web platforms and online retail stores generate large volumes of traffic and clickstream event data that require structured cleaning, scalable processing, and clear analytical separation before meaningful insights can be drawn. This B.Tech project implements an end-to-end analytics pipeline across two independent datasets: **Track A (`website_wata.csv`)**, a 2,000-record marketing channel and engagement dataset, and **Track B (`2019-Oct.csv` through `2020-Feb.csv`)**, a 20.69-million-row (~2.43 GB) five-month e-commerce clickstream dataset. Because the two datasets share no common primary key, timestamp, or source system, they are maintained as two strictly separate analytical tracks throughout data cleaning, Oracle SQL modeling, Python Exploratory Data Analysis (EDA), and Power BI preparation.

Using chunk-based streaming in Python, exact duplicate telemetry bursts (`1,109,098` rows, `5.36%`) were removed from the e-commerce logs after investigation, yielding `19,583,742` cleaned events, while all `2,000` Track A records were preserved with transparent quality and review flags. Disk-backed SQLite aggregation during Python EDA computed exact unique metrics (`1,639,358` unique users, `4,535,941` valid sessions, and a `3.43%` true session-level purchase conversion rate) without exceeding system RAM. Finally, eleven compact Star Schema CSV tables (`7,085` rows total), `40` DAX measures, and complete Power BI Desktop build instructions were generated and reconciled 100% with Phase 4 results.

---

## 3. Introduction

Understanding how users arrive at a website and how they behave once inside is central to web analytics and e-commerce decision-making. Marketing teams evaluate acquisition channels (`Organic`, `Paid`, `Referral`, `Social`, `Direct`) using visit-level engagement indicators such as page views, bounce rate, session duration, and conversion rate. Meanwhile, e-commerce product and operations teams analyze granular clickstream events (`view`, `cart`, `remove_from_cart`, `purchase`) to measure shopping funnel drop-offs, peak shopping hours, brand demand, and revenue trends.

At scale (~2.43 GB of raw CSVs across five months), standard single-shot in-memory tools can fail or become slow. This project demonstrates how **Python** chunking and disk-backed **SQLite** handle multi-million-row clickstream datasets safely on commodity hardware, how **Oracle SQL** provides structured relational querying and bulk loading (`SQL*Loader`), and how **Power BI** consumes pre-aggregated Star Schema tables for responsive interactive reporting.

---

## 4. Problem Statement

Raw website and e-commerce datasets frequently contain missing attributes, duplicate event logs, unverified measurement units, anomalous prices, and inconsistent product metadata. Furthermore, combining unrelated datasets without a valid join key produces fabricated results, and confusing aggregate event ratios (e.g., total purchases divided by total views) with session-level conversion rates leads to misleading business conclusions.

There is a need for a reproducible, memory-efficient analytics pipeline that:
1. Audits and cleans multi-month web and e-commerce datasets without altering original raw data.
2. Keeps structurally unrelated datasets separate across storage, SQL, Python EDA, and BI layers.
3. Prepares Oracle SQL schemas, loading scripts, Python visualizations, and Power BI-ready aggregated models with full numerical reconciliation.

---

## 5. Project Objectives

1. **Data Discovery (Phase 1):** Inspect raw CSV schemas, sizes, data types, missing values, duplicates, KPIs, and joinability.
2. **Data Cleaning & Validation (Phase 2):** Clean `website_wata.csv` and all five monthly e-commerce CSVs using memory-safe chunked processing while preserving raw files and original measurements.
3. **Oracle SQL Design & Analysis (Phase 3):** Define normalized Oracle tables (`WEBSITE_TRAFFIC_METRICS` and `ECOMMERCE_EVENTS`), create bulk-load instructions (`SQL*Loader` and SQL Developer), and author beginner-friendly analytical SQL queries.
4. **Python Exploratory Data Analysis (Phase 4):** Analyze both tracks with Pandas, NumPy, Matplotlib, Seaborn, and disk-backed SQLite, generating summary JSON metrics, an executed notebook, and publication-grade charts.
5. **Power BI Preparation (Phase 5):** Produce compact, validated Star Schema CSV exports, DAX measures, data model specifications, and step-by-step Power BI Desktop assembly instructions.
6. **Final Academic Documentation & Audit (Phase 6):** Compile the complete project report, technical docs, presentation outline, viva Q&A, and an honest audit of completed vs. pending execution items.

---

## 6. Scope of the Project

- **In Scope:**
  - Read-only inspection and chunked preprocessing of all six raw CSV files (`data/Raw/`).
  - Independent two-track analysis: **Track A** (`website_wata_cleaned.csv`) and **Track B** (`2019-Oct_cleaned.csv` to `2020-Feb_cleaned.csv`).
  - Static validation of Oracle SQL DDL, load scripts, and analytical queries (`sql/`).
  - Live execution of Python EDA (`src/phase4_analysis.py`) and Power BI dataset preparation (`src/phase5_prepare_powerbi_data.py`).
  - Complete academic reporting, data dictionary, architecture guide, and viva preparation.
- **Out of Scope / Environment Boundaries:**
  - Live execution against an Oracle Database server (no Oracle CLI client or database instance was configured in the local workspace environment).
  - Authoring a binary `.pbix` file directly outside the Windows Power BI Desktop GUI.
  - Merging Track A and Track B (explicitly excluded because no common key exists).

---

## 7. Technologies Used

| Technology | Version / Role | Purpose in Project |
|---|---|---|
| **Python** | `3.11.9` | Core scripting, chunked CSV cleaning, validation, SQLite aggregation |
| **Pandas & NumPy** | `3.1.2` / `2.4.6` | Chunked DataFrame processing, grouping, statistical summaries |
| **Matplotlib & Seaborn** | `3.11.2` / `0.13.2` | Track A and Track B exploratory visualizations (`dashboard/eda_charts/`) |
| **SQLite (`sqlite3`)** | Built-in Python stdlib | Disk-backed exact user and session bitmask aggregation in Phase 4 |
| **Jupyter (`nbconvert`/`ipykernel`)** | `7.18.0` / `7.4.0` | Live-executed EDA notebook (`notebooks/phase4_exploratory_analysis.ipynb`) |
| **Oracle SQL & SQL\*Loader** | Oracle 11g–23c compatible | Relational DDL, bulk-loading templates, and analytical SQL scripts (`sql/`) |
| **Microsoft Power BI** | Desktop Star Schema & DAX | 3-page dashboard architecture, `11` aggregated CSVs, `40` DAX measures |

---

## 8. System Requirements

### Software Requirements
- **Operating System:** Windows 10 / 11 (64-bit)
- **Python Environment:** Python 3.11+ with `pandas`, `numpy`, `matplotlib`, `seaborn`, `nbformat`, `nbconvert`, `ipykernel`
- **Database (for running Phase 3 SQL):** Oracle Database (11g XE / 19c / 21c XE / 23c) with Oracle SQL Developer or Oracle Instant Client (`sqlldr`, `sqlplus`)
- **BI Tool (for assembling `.pbix`):** Microsoft Power BI Desktop (Windows)

### Hardware Requirements
- **CPU:** Multi-core x64 processor (Intel i5 / Ryzen 5 or higher recommended)
- **RAM:** Minimum 8 GB RAM (chunked `100,000`–`250,000` row streaming + disk-backed SQLite keeps peak Python memory bounded)
- **Storage:** At least 10 GB free disk space (~2.43 GB raw CSVs + ~3.13 GB cleaned CSVs + temporary SQLite workspace + outputs)

---

## 9. Dataset Description

### 9.1 Track A: Website Traffic Dataset (`data/Raw/website_wata.csv`)
- **Size:** `149,345` bytes (`2,000` rows × `7` raw columns; `11` columns after Phase 2 enrichment)
- **Granularity:** Visit / session summary metrics without user IDs or timestamps.
- **Columns:** `Page Views`, `Session Duration`, `Bounce Rate`, `Traffic Source` (`Organic`, `Paid`, `Referral`, `Social`, `Direct`), `Time on Page`, `Previous Visits`, `Conversion Rate`.

### 9.2 Track B: E-Commerce Clickstream Dataset (`2019-Oct.csv` to `2020-Feb.csv`)
- **Size:** ~2.43 GB total across 5 monthly CSVs (`20,692,840` raw rows; `19,583,742` cleaned rows × `14` columns)
- **Granularity:** Individual clickstream events (`view`, `cart`, `remove_from_cart`, `purchase`) with UTC timestamps (`2019-10-01 00:00:00` to `2020-02-29 23:59:59`).
- **Raw Columns:** `event_time`, `event_type`, `product_id`, `category_id`, `category_code`, `brand`, `price`, `user_id`, `user_session`.

### 9.3 Why Track A and Track B Are Kept Separate
Track A has no `user_id`, `user_session`, `product_id`, `category_id`, or `event_time`; Track B has no `Traffic Source`, `Bounce Rate`, `Session Duration`, or `Conversion Rate`. Because there is no common key or overlapping timestamp, joining them would produce meaningless synthetic matches.

---

## 10. Project Methodology

The project followed a six-phase structured lifecycle:
1. **Phase 1 — Discovery:** Streamed `2019-Oct.csv` and inspected `website_wata.csv` to document row counts, types, missingness, duplicates, anomalies, and KPIs (`reports/dataset_analysis.md`).
2. **Phase 2 — Cleaning & Preprocessing:** Built `src/clean_website_wata.py`, `src/clean_ecommerce.py`, and `src/validate_cleaned.py` to clean all six raw files in `100,000`-row chunks without altering raw inputs.
3. **Phase 3 — Oracle SQL Modeling:** Authored `sql/01_create_tables.sql` through `sql/04_ecommerce_analysis.sql` and validated syntax/column alignment statically.
4. **Phase 4 — Python EDA:** Executed `src/phase4_analysis.py` (`250,000`-row chunks + disk-backed SQLite) and `notebooks/phase4_exploratory_analysis.ipynb`, saving 9 charts and `reports/phase4_eda_results.json`.
5. **Phase 5 — Power BI Preparation:** Built `src/phase5_prepare_powerbi_data.py` to export 11 validated Star Schema CSVs (`7,085` rows), `40` DAX measures (`dashboard/dax_measures.dax`), and Power BI Desktop build documentation.
6. **Phase 6 — Reporting & Audit:** Synthesized all verified results into the Final Project Report, supporting technical documentation, presentation outline, viva Q&A, and Final Project Audit.

---

## 11. Data Cleaning and Preprocessing

### 11.1 Track A (`src/clean_website_wata.py`)
- Preserved **100% of original records (`2,000` rows)** and exact original numeric strings (`0` missing values, `0` exact duplicates detected, `0` removed).
- Standardized column names to `snake_case` and added `visitor_type` (`New` vs. `Returning`), `is_conversion_rate_one` (`1,773` rows = `88.65%`), `is_zero_page_views` (`14` rows = `0.70%`), and `is_time_inconsistent` (`1,295` rows = `64.75%`, kept strictly as a **review flag** pending unit/definition verification).

### 11.2 Track B (`src/clean_ecommerce.py`, `100,000`-row chunks)
- **Track B (`src/clean_ecommerce.py`, `100,000`-row chunks):**
  - **Duplicate Investigation & Removal (`20,692,840` → `19,583,742` rows):** Investigation of `2019-Oct.csv` showed `86.57%` of exact duplicate rows were `remove_from_cart` and `13.21%` were `cart` bursts logged in the same second. Across all 5 months, `1,109,098` exact full-row duplicates (`5.36%`) were removed using collision-free 128-bit `blake2b` hashing and `0` invalid timestamps were dropped, retaining `19,583,742` rows (`94.64%`):
    - `2019-Oct.csv`: `4,102,283` raw − `213,155` duplicates = `3,889,128` cleaned
    - `2019-Nov.csv`: `4,635,837` raw − `246,693` duplicates = `4,389,144` cleaned
    - `2019-Dec.csv`: `3,533,286` raw − `183,860` duplicates = `3,349,426` cleaned
    - `2020-Jan.csv`: `4,264,752` raw − `225,100` duplicates = `4,039,652` cleaned
    - `2020-Feb.csv`: `4,156,682` raw − `240,290` duplicates = `3,916,392` cleaned
- **Missing Value Imputation:** Replaced empty strings with `'unknown'` in `category_code` (`19,240,810` rows) and `brand` (`8,265,149` rows), and `'unknown_session'` in `user_session` (`4,085` rows), avoiding dropping valid user/purchase records.
- **Negative Prices Preserved:** Preserved all negative prices (`124` cleaned rows, `119` on `purchase`, down to `-79.37`) and added `price_flag` (`valid`, `zero`, `negative`) rather than replacing negative prices with zero.
- **Datetime Enrichment:** Validated UTC `event_time` (`0` invalid timestamps) and derived `event_date`, `event_month`, `event_hour`, and `day_of_week`.

---

## 12. Oracle SQL Analysis

Four Oracle 11g–23c compatible scripts were authored in `sql/`:
- **`01_create_tables.sql`:** Defines `WEBSITE_TRAFFIC_METRICS` (`11` columns, high-precision `NUMBER(24, 16)` / `NUMBER(20, 18)`) and `ECOMMERCE_EVENTS` (`14` columns, `TIMESTAMP(0)` for `event_time`, `DATE` for `event_date`, `VARCHAR2` for `product_id`, `category_id`, `user_id`, `user_session`, and nullable `category_code`, `brand`, `user_session`).
- **`02_load_instructions.sql`:** Explains GUI Import (SQL Developer) and `SQL*Loader` (conventional path `OPTIONS (ERRORS=100)` compatible with `CHECK` constraints, plus optional `DIRECT=TRUE` note, separate command per monthly CSV with `skip=1`, explicit warning against duplicate loads), post-load indexes, and row-count checks.
- **`03_website_traffic_analysis.sql`:** `9` queries covering totals, engagement averages/ranges, traffic source comparison, New vs. Returning visitors, `previous_visits`, `Conversion Rate = 1.0` vs. `!= 1.0`, channel × visitor matrix, and flag counts.
- **`04_ecommerce_analysis.sql`:** `16` queries covering totals, event distribution, monthly/daily/hourly/weekday trends, event-based funnel ratios (explicitly distinguished from session conversion), top products/brands/categories (explicitly handling `NULL` and `'unknown'`), price-flag breakdown (negative prices isolated as values requiring investigation), and user/session conversion.

> **Verification Status:** Static validation (ad-hoc `validate_sql.py` check and in-memory SQL parser dry-run) passed with `0` syntax or column-name errors. Live execution against an Oracle database was **not** performed because no Oracle instance/credentials are configured in this environment.

---

## 13. Python Exploratory Data Analysis

`src/phase4_analysis.py` processed Track A in Pandas (`2,000` rows) and Track B in `250,000`-row chunks (`81` chunks total) paired with a temporary disk-backed SQLite database (`user_agg` and `session_agg` tables) to compute exact deduplicated user and valid session metrics in `341.33s`. All `9` exploratory charts were generated dynamically in `dashboard/eda_charts/` and verified metrics saved in `reports/phase4_eda_results.json`.

---

## 14. Power BI Data Preparation

To avoid importing `19.58M` rows into Power BI Desktop, `src/phase5_prepare_powerbi_data.py` exported **11 compact Star Schema CSVs** (`7,085` rows total, `0` nulls) into `dashboard/powerbi_data/`:
- **Track A:** `pbi_website_traffic.csv` (`2,000` rows, including unit-neutral `duration_bucket` and review-flag labels).
- **Track B:** `pbi_dim_calendar_month.csv` (`5` rows) linked `1:*` to `pbi_ecom_daily_events.csv` (`1,084` rows), `pbi_ecom_hourly_patterns.csv` (`3,360` rows), `pbi_ecom_price_distribution.csv` (`104` rows), `pbi_ecom_brands.csv` (`135` rows), `pbi_ecom_categories.csv` (`130` rows), `pbi_ecom_category_codes.csv` (`59` rows), `pbi_ecom_top_products.csv` (`202` rows with `metadata_conflict_flag`), and `pbi_ecom_user_session_monthly.csv` (`5` rows), plus standalone `pbi_ecom_user_session_overall.csv` (`1` row).
- All `17/17` validation checks in `validate_powerbi_exports()` and all `94` `Table[Column]` references across `dax_measures.dax` (`48`) and `powerbi_layout_and_guide.md` (`46`) passed.

---

## 15. Dashboard Design and Visualizations

A three-page academic dashboard architecture was designed (`dashboard/powerbi_layout_and_guide.md`) using a unified palette (`#1B365D` Navy, `#2B7BBA` Steel Blue, `#1B9E77` Teal, `#D95F02` Amber, `#6C757D` Neutral Slate):
- **Page 1 — `Website Traffic Analysis` (`pbi_website_traffic`):** 5 KPI cards, 4 slicers (`traffic_source`, `visitor_type`, `conversion_rate_group`, `time_review_flag_status`), and 6 visuals covering channel share, visitor comparison, `previous_visits`, scatter relationships (`page_views` and `session_duration` vs. `conversion_rate`), and quality/review flags.
- **Page 2 — `E-commerce Analysis` (`pbi_dim_calendar_month` + Track B Product/Brand/Category/Price tables):** 5 KPI cards (Total Events, Purchases, Valid Purchase Revenue, Purchase-to-View Event Ratio, Negative-Price Purchases), Month/Brand Status/Price Flag slicers, and 7 visuals covering event distribution, monthly trends, Top 10 viewed/purchased products, Top 10 named brands + `'unknown'` share, Top 10 `category_id`s, and ordered price bands (`valid`/`zero`/`negative`).
- **Page 3 — `User and Session Behaviour` (`pbi_dim_calendar_month` + User/Session/Temporal tables):** 5 KPI cards (Unique Users `1.64M`, Valid Sessions `4.54M`, True Session Conversion `3.43%`, Buying Users `110,518`, Avg Events & Sessions/User), Month/Event Type/Weekday slicers, and 5 visuals covering hourly (`0..23 UTC`) and weekday patterns, daily activity trends, event-count funnel ratios explicitly separated from `3.43%` session conversion, and monthly user/session summary table.

---

## 16. Results and Findings

### 16.1 Track A — Website Traffic Findings (`n = 2,000`)
- **Overall Averages:** Total Page Views = `9,901` (mean `4.95`), Session Duration = `3.0220` (`0.0036`–`20.2905`), Bounce Rate = `0.2848`, Time on Page = `4.0274`, Previous Visits = `1.98`, Conversion Rate = `0.9821`.
- **Traffic Sources:** `Organic` leads volume (`786` visits, `39.30%`), followed by `Paid` (`428`, `21.40%`), `Referral` (`301`, `15.05%`), `Social` (`269`, `13.45%`), and `Direct` (`216`, `10.80%`). `Referral` exhibits the lowest average bounce rate (`0.2663`) and highest average conversion rate (`0.9877`).
- **Visitor Behaviour:** Returning visitors account for `85.90%` (`1,718` visits; `89.99%` with `conversion_rate = 1.0`), compared to `14.10%` New visitors (`282` visits; `80.50%` with `conversion_rate = 1.0`).
- **Conversion Rate Pattern:** `1,773` records (`88.65%`) have `conversion_rate = 1.0` (mean `session_duration = 3.2590`, mean `time_on_page = 4.3013`), whereas `227` records (`11.35%`) have `conversion_rate != 1.0` (range `0.3437`–`0.9998`, mean `0.8420`, mean `session_duration = 1.1711`). Engagement features have near-zero pairwise correlations (`-0.03` to `+0.04`), while `conversion_rate` correlates mildly with `time_on_page` (`+0.23`) and `session_duration` (`+0.18`). Correlation does not imply causation.

### 16.2 Track B — E-Commerce Clickstream Findings (`19,583,742` Cleaned Events)
- **Event Distribution:** `view` = `9,656,790` (`49.31%`), `cart` = `5,652,991` (`28.87%`), `remove_from_cart` = `2,987,859` (`15.26%`), `purchase` = `1,286,102` (`6.57%`).
- **Users & Sessions (Distinct from Event Counts):** Exact SQLite aggregation identified **`1,639,358` unique users** (`11.95` events/user, `2.77` valid sessions/user), of whom **`110,518` (`6.74%`)** made at least one purchase. Across **`4,535,941` valid sessions** (excluding `4,085` `'unknown_session'` rows), **`155,617` sessions included a purchase**, yielding a **true session-level conversion rate of `3.43%`**. By contrast, aggregate event ratios (`cart/view = 58.54%`, `purchase/cart = 22.75%`, `purchase/view = 13.32%`) are higher because purchasing sessions average multiple purchased items.
- **Temporal Patterns:** `2019-11` was the peak month (`4,389,144` events, `322,269` purchases, `$1,530,831.06` valid purchase revenue), with a sharp single-day peak on **`2019-11-22`** (`255,966` events, `22,779` purchases). `2020-01` recorded the highest monthly unique users (`410,073`). Activity peaks at **`19:00 UTC`** (`1,287,480` events) and is highest on **Thursday** (`2,972,446` events) and lowest on **Saturday** (`2,510,940`).
- **Products, Brands, Categories & Prices:** Top product by purchases is `5809910` (`7,549` purchases, `$39,202.47`). Top named brands by valid purchase revenue are `runail` (`$343,306.15`) and `grattol` (`$266,295.94`), while `'unknown'` brand accounts for `42.20%` of events (`8,265,149`) and `$2,563,155.51` revenue. `category_code` is `'unknown'` for `98.25%` of events (`19,240,810`), making `category_id` essential (`1487580005092295511` leads with `$418,307.97`). Valid-price purchases total `$6,348,267.70` (`1,285,982` events), zero-price events total `86,326` (`1` purchase), and `124` negative-price events (`119` on `purchase`, sum `-$3,674.64`, min `-79.37`) remain isolated as values requiring investigation. Product metadata audit found `13,552` of `54,571` products have mixed `'unknown'` vs. named brand labels across events.

---

## 17. Challenges and Limitations

1. **No Common Key Across Datasets:** Track A and Track B cannot be joined, requiring parallel dashboards rather than a unified attribution model.
2. **Track A Synthetic-Like Properties & Unverified Units:** `88.65%` of `conversion_rate` values equal `1.0`, `64.75%` of rows have `time_on_page > session_duration` (kept as a review flag because measurement units are unverified), and `14` rows have `page_views = 0`.
3. **High Missingness in Track B Catalog Attributes:** `98.25%` missing `category_code` and `42.20%` missing `brand` limit text-based merchandising analysis; product metadata also shows intermittent `'unknown'` brand entries (`13,552` products).
4. **No Quantity Column & UTC Timestamps:** Exact full-row deduplication prevents telemetry double-counting but can collapse genuine multi-unit actions in the same second; UTC timestamps lack local store timezone metadata.
5. **Negative Prices Unverified:** `124` negative-price events (`119` purchases) lack explicit transaction-type metadata and require business investigation before netting against revenue.
6. **Execution Environment Boundaries:** Oracle SQL scripts were statically validated rather than run on a live Oracle server, and the Power BI `.pbix` file must be assembled manually in Power BI Desktop.

---

## 18. Conclusion

This project successfully delivered an end-to-end, reproducible analytics workflow for Website Traffic and User Behaviour Analysis across **Python**, **Oracle SQL**, and **Power BI**. By respecting data boundaries (no forced joins, unit-neutral bucketing, preserving negative prices, and separating event ratios from session conversion), and by solving scale limits through chunked CSV streaming and disk-backed SQLite aggregation, the project converts over 20.69 million raw records into verified analytical summaries and compact BI-ready tables.

---

## 19. Future Scope

1. Execute `sql/01_create_tables.sql` through `sql/04_ecommerce_analysis.sql` on an active Oracle 19c/21c instance and capture live query timings and execution plans.
2. Assemble and publish `dashboard/website_behaviour_analysis.pbix` in Power BI Desktop / Power BI Service with scheduled refresh.
3. Obtain store catalog metadata to backfill `'unknown'` brands/categories and clarify the business cause of the `124` negative-price records.
4. Build customer-retention cohort models and basket/association-rule analysis (`apriori` / `FP-Growth`) on multi-item purchase sessions (`product_id` co-occurrence).

---

## 20. References

1. Project Phase Reports: `reports/dataset_analysis.md`, `reports/data_cleaning_report.md`, `reports/sql_analysis_report.md`, `reports/phase4_eda_report.md`, `reports/powerbi_dashboard_report.md`.
2. Python Software Foundation — Python 3.11 Documentation (`csv`, `sqlite3`, `hashlib`, `pathlib`).
3. Pandas Development Team — Pandas 3.x IO & Chunked Processing Documentation (`pandas.read_csv`).
4. Oracle Corporation — Oracle Database SQL Language Reference & SQL\*Loader Utilities Guide.
5. Microsoft Learn — Power BI Star Schema Modeling & DAX Function Reference (`DIVIDE`, `HASONEVALUE`, `CALCULATE`).
