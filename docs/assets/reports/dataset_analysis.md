# Phase 1: Dataset Inspection & Analysis Report

**Project Title:** Website Traffic and User Behaviour Analysis  
**Tech Stack:** Python, Oracle SQL, Power BI  
**Phase:** Phase 1 — Data Discovery & Initial Inspection (Read-Only)

---

## 1. Project Folder & Raw Dataset Verification

All expected project directories (`data/Raw`, `data/Processed`, `notebooks`, `src`, `sql`, `dashboard`, `reports`) and `README.md` exist in the workspace, and all six raw CSV files were verified inside `data/Raw/`:

| # | File Name | File Size (Bytes) | Approx. Size |
|---|---|---:|---:|
| 1 | `website_wata.csv` | 149,345 | ~146 KB |
| 2 | `2019-Oct.csv` | 482,542,278 | ~460 MB |
| 3 | `2019-Nov.csv` | 545,839,412 | ~521 MB |
| 4 | `2019-Dec.csv` | 415,302,972 | ~396 MB |
| 5 | `2020-Jan.csv` | 501,792,804 | ~479 MB |
| 6 | `2020-Feb.csv` | 488,799,986 | ~466 MB |

> [!NOTE]
> Per Phase 1 scope, only `website_wata.csv` and `2019-Oct.csv` were inspected in detail. `2019-Oct.csv` was processed using line-by-line streaming in Python so the full file was never loaded into memory at once. None of the original CSV files were modified, moved, or renamed.

---

## 2. Detailed Inspection: `website_wata.csv`

### 2.1 Shape (Rows & Columns)
- **Total Rows (excluding header):** `2,000`
- **Total Columns:** `7`

### 2.2 Column Names & Data Types

| # | Column Name | Observed CSV / Python Type | Equivalent Pandas Dtype | Suggested Oracle SQL Type |
|---|---|---|---:|---|
| 1 | `Page Views` | Integer (`int`) | `int64` | `NUMBER(10)` |
| 2 | `Session Duration` | Decimal (`float`) | `float64` | `NUMBER(12, 6)` |
| 3 | `Bounce Rate` | Decimal (`float`) | `float64` | `NUMBER(10, 6)` |
| 4 | `Traffic Source` | Text (`str`) | `object` / `string` | `VARCHAR2(50)` |
| 5 | `Time on Page` | Decimal (`float`) | `float64` | `NUMBER(12, 6)` |
| 6 | `Previous Visits` | Integer (`int`) | `int64` | `NUMBER(10)` |
| 7 | `Conversion Rate` | Decimal (`float`) | `float64` | `NUMBER(10, 6)` |

### 2.3 First Five Records

| Row | Page Views | Session Duration | Bounce Rate | Traffic Source | Time on Page | Previous Visits | Conversion Rate |
|---:|---:|---:|---:|---|---:|---:|---:|
| 1 | 5 | 11.051381236591851 | 0.23065193661382505 | Organic | 3.8904600704749965 | 3 | 1.0 |
| 2 | 4 | 3.429315699032408 | 0.39100133385417046 | Social | 8.478174486998954 | 0 | 1.0 |
| 3 | 4 | 1.621052045863385 | 0.39798610649429295 | Organic | 9.636169627400937 | 2 | 1.0 |
| 4 | 5 | 3.6292789551861424 | 0.18045768470522203 | Organic | 2.071924676446509 | 3 | 1.0 |
| 5 | 5 | 4.235843279057931 | 0.29154087350930313 | Paid | 1.9606538296835623 | 5 | 1.0 |

### 2.4 Missing Values & Duplicate Records
- **Missing Values:** `0` missing values across all 7 columns (`0.00%`).
- **Duplicate Rows:** `0` exact duplicate rows found.
- **Additional Observed Distributions & Ranges:**
  - `Traffic Source` has 5 distinct categories: `Organic` (786), `Paid` (428), `Referral` (301), `Social` (269), `Direct` (216).
  - `Page Views` ranges from `0` to `14` (15 unique values).
  - `Session Duration` ranges from `0.0036` to `20.2905`.
  - `Bounce Rate` ranges from `0.0079` to `0.8449`.
  - `Time on Page` ranges from `0.0685` to `24.7962`.
  - `Previous Visits` ranges from `0` to `9` (10 unique values).
  - `Conversion Rate` ranges from `0.3437` to `1.0` (`1,773` out of `2,000` rows have a value of `1.0`).

### 2.5 Meaning of Each Column
1. **`Page Views`:** Number of pages viewed during the visit/session.
2. **`Session Duration`:** Total length of the user's session (continuous numeric value, typically measured in minutes given the observed range `0.004` to `20.29`).
3. **`Bounce Rate`:** Proportion/score representing single-page or non-engaged exits (values between `0` and `1`, observed `0.0079` to `0.8449`).
4. **`Traffic Source`:** Acquisition channel that brought the visitor to the website (`Organic`, `Paid`, `Referral`, `Social`, `Direct`).
5. **`Time on Page`:** Average or recorded time spent on a page during the visit (continuous numeric value, observed `0.0685` to `24.7962`).
6. **`Previous Visits`:** Number of prior visits made by the user before the current session (`0` means first-time visitor).
7. **`Conversion Rate`:** Numeric conversion metric (values between `0.3437` and `1.0`) indicating conversion level/probability for that record.

---

## 3. Detailed Inspection: `2019-Oct.csv`

### 3.1 Shape (Rows & Columns)
- **Total Rows (excluding header):** `4,102,283`
- **Total Columns:** `9`

### 3.2 Column Names & Data Types

| # | Column Name | Observed CSV / Python Type | Equivalent Pandas Dtype | Suggested Oracle SQL Type |
|---|---|---|---:|---|
| 1 | `event_time` | Timestamp string (`str`, UTC) | `object` -> `datetime64[ns, UTC]` | `TIMESTAMP WITH TIME ZONE` (or `TIMESTAMP`) |
| 2 | `event_type` | Text (`str`) | `object` / `category` | `VARCHAR2(30)` |
| 3 | `product_id` | Integer (`int`) | `int64` | `NUMBER(12)` |
| 4 | `category_id` | Integer (`int`) | `int64` | `NUMBER(22)` |
| 5 | `category_code` | Text (`str`, mostly empty) | `object` | `VARCHAR2(255)` |
| 6 | `brand` | Text (`str`, partially empty) | `object` | `VARCHAR2(100)` |
| 7 | `price` | Decimal (`float`) | `float64` | `NUMBER(10, 2)` |
| 8 | `user_id` | Integer (`int`) | `int64` | `NUMBER(12)` |
| 9 | `user_session` | UUID string (`str`, rarely empty) | `object` | `VARCHAR2(64)` |

### 3.3 First Five Records

| Row | event_time | event_type | product_id | category_id | category_code | brand | price | user_id | user_session |
|---:|---|---|---:|---:|---|---|---:|---:|---|
| 1 | 2019-10-01 00:00:00 UTC | cart | 5773203 | 1487580005134238553 | *(empty)* | runail | 2.62 | 463240011 | 26dd6e6e-4dac-4778-8d2c-92e149dab885 |
| 2 | 2019-10-01 00:00:03 UTC | cart | 5773353 | 1487580005134238553 | *(empty)* | runail | 2.62 | 463240011 | 26dd6e6e-4dac-4778-8d2c-92e149dab885 |
| 3 | 2019-10-01 00:00:07 UTC | cart | 5881589 | 2151191071051219817 | *(empty)* | lovely | 13.48 | 429681830 | 49e8d843-adf3-428b-a2c3-fe8bc6a307c9 |
| 4 | 2019-10-01 00:00:07 UTC | cart | 5723490 | 1487580005134238553 | *(empty)* | runail | 2.62 | 463240011 | 26dd6e6e-4dac-4778-8d2c-92e149dab885 |
| 5 | 2019-10-01 00:00:15 UTC | cart | 5881449 | 1487580013522845895 | *(empty)* | lovely | 0.56 | 429681830 | 49e8d843-adf3-428b-a2c3-fe8bc6a307c9 |

### 3.4 Missing Values & Duplicate Records
- **Missing Values:**
  - `event_time`: `0` (`0.0000%`)
  - `event_type`: `0` (`0.0000%`)
  - `product_id`: `0` (`0.0000%`)
  - `category_id`: `0` (`0.0000%`)
  - `category_code`: `4,034,806` missing out of `4,102,283` (`98.3551%` missing; only `67,477` rows have a value)
  - `brand`: `1,659,261` missing out of `4,102,283` (`40.4473%` missing; `2,443,022` rows have a value)
  - `price`: `0` (`0.0000%`)
  - `user_id`: `0` (`0.0000%`)
  - `user_session`: `637` missing out of `4,102,283` (`0.0155%` missing)
- **Duplicate Rows:**
  - `213,155` extra exact duplicate rows across `205,082` duplicated row patterns.
- **Additional Observed Ranges & Distributions:**
  - `event_time` range: `2019-10-01 00:00:00 UTC` to `2019-10-31 23:59:54 UTC`.
  - `event_type` breakdown:
    - `view`: `1,862,164`
    - `cart`: `1,232,385`
    - `remove_from_cart`: `762,110`
    - `purchase`: `245,624`
  - `price` range: `-79.37` to `307.60` (note: negative prices exist in raw data and will need investigation/handling during Phase 2 cleaning).
  - Sample non-empty `category_code` values: `appliances.environment.vacuum`, `stationery.cartrige`, `apparel.glove`, `accessories.bag`, `furniture.living_room.cabinet`.

### 3.5 Meaning of Each Column
1. **`event_time`:** Exact UTC date and time when the user action occurred.
2. **`event_type`:** Type of user interaction on the e-commerce site (`view`, `cart`, `remove_from_cart`, `purchase`).
3. **`product_id`:** Unique numeric identifier of the product being interacted with.
4. **`category_id`:** Numeric identifier of the product's category (note: `category_id` is stored as a 19-digit integer in this file, so Oracle SQL needs at least `NUMBER(22)` or `VARCHAR2`).
5. **`category_code`:** Dot-separated category hierarchy text (e.g., `appliances.environment.vacuum`); mostly missing (`98.36%`).
6. **`brand`:** Brand name of the product (e.g., `runail`, `lovely`); missing in `40.45%` of rows.
7. **`price`:** Listed price of the product at the time of the event (contains some negative values down to `-79.37`, which should be inspected before revenue calculations).
8. **`user_id`:** Unique numeric identifier of the customer/user.
9. **`user_session`:** Unique UUID string identifying a single browsing session (a user can have multiple sessions across time).

---

## 4. Useful KPIs for the Project

Because the two datasets measure different aspects of website behaviour, KPIs should be defined per dataset:

### 4.1 KPIs from `website_wata.csv` (Traffic Channel & Engagement Analysis)
1. **Traffic Share by Source (%):** Percentage of visits coming from each `Traffic Source` (`Organic`, `Paid`, `Referral`, `Social`, `Direct`).
2. **Average Bounce Rate by Traffic Source:** Identifies which acquisition channels bring less-engaged traffic.
3. **Average Session Duration & Time on Page by Traffic Source:** Measures depth of user engagement across channels.
4. **Average Page Views per Session:** Indicates browsing depth across channels or visitor segments.
5. **New vs. Returning Visitor Split:** Comparing users with `Previous Visits = 0` vs. `Previous Visits >= 1` on Bounce Rate and Conversion Rate.
6. **Average Conversion Rate by Traffic Source & Engagement Level:** Shows which traffic sources and session durations convert best.

### 4.2 KPIs from `2019-Oct.csv` (and the 5-Month E-Commerce Event Logs)
1. **Total Traffic & Volume Metrics:**
   - Total Events, Monthly/Daily Active Users (`COUNT(DISTINCT user_id)`), and Total Sessions (`COUNT(DISTINCT user_session)`).
2. **E-Commerce Conversion Funnel KPIs:**
   - **View-to-Cart Rate:** `cart` events / `view` events (or % of sessions with `view` that also have `cart`).
   - **Cart-to-Purchase Rate:** `purchase` events / `cart` events.
   - **Overall View-to-Purchase Conversion Rate:** `purchase` events / `view` events (or % of sessions ending in a `purchase`).
   - **Cart Abandonment / Removal Rate:** `remove_from_cart` events relative to `cart` events.
3. **Revenue & Product Performance KPIs:**
   - **Total Revenue (GMV):** Sum of `price` where `event_type = 'purchase'` (after handling negative/invalid prices in Phase 2).
   - **Average Order / Session Value:** Total purchase revenue divided by unique purchasing sessions.
   - **Top Brands & Top Products:** Ranked by views, cart additions, purchases, and total revenue.
4. **Temporal & Retention KPIs:**
   - **Peak Traffic Hours & Days of Week:** Event and purchase volume by hour of day / day of week from `event_time`.
   - **Repeat Buyer Rate:** % of purchasing users with purchases across multiple sessions or months (once `2019-Nov` through `2020-Feb` are included in later phases).

---

## 5. Comparison of Both Datasets & Differences

| Dimension | `website_wata.csv` | `2019-Oct.csv` (E-Commerce Logs) |
|---|---|---|
| **Size** | Very small (`2,000` rows, ~146 KB) | Very large (`4,102,283` rows in Oct alone, ~460 MB) |
| **Granularity** | Session-level / pre-summarized visit metrics | Event-level (every individual click/action: view, cart, remove, purchase) |
| **Domain Focus** | General web traffic & marketing channel performance | E-commerce product & shopping-funnel behaviour |
| **Time Information** | None (no date or timestamp column) | Exact UTC timestamps (`2019-10-01` to `2019-10-31`) |
| **User / Session IDs** | None | Both `user_id` and `user_session` present |
| **Marketing Channel** | Yes (`Traffic Source`: Organic, Paid, Referral, Social, Direct) | No traffic source / referral channel column |
| **Product & Revenue Info** | None | Yes (`product_id`, `category_id`, `category_code`, `brand`, `price`) |
| **Missing Values** | None (`0%`) | High missingness in `category_code` (`98.36%`) and `brand` (`40.45%`), minor in `user_session` (`0.02%`) |
| **Duplicate Rows** | `0` duplicates | `213,155` extra exact duplicate rows |
| **Data Quality Anomalies** | `Conversion Rate` has minimum `0.3437` and `88.65%` values equal to `1.0` | `price` contains negative values (`-79.37`) and `category_code` is mostly empty |

---

## 6. Can Both Datasets Be Meaningfully Connected?

**No — these two datasets CANNOT be merged or joined.**

### Reasons:
1. **No Common Primary or Foreign Key:**
   - `website_wata.csv` has **no** `user_id`, `user_session`, `product_id`, `category_id`, or `event_time` column.
   - `2019-Oct.csv` has **no** `Traffic Source`, `Bounce Rate`, `Session Duration`, or `Conversion Rate` column.
2. **No Shared Time Period:**
   - `2019-Oct.csv` covers October 2019 (`2019-10-01` to `2019-10-31`).
   - `website_wata.csv` contains no date or timestamp column at all, so there is no way to even align them by date.
3. **Different Source Systems & Granularity:**
   - `website_wata.csv` represents aggregated/summary visit metrics by traffic channel, whereas `2019-Oct.csv` is raw clickstream event logs from an online store.
   - Joining them without a valid key would produce meaningless Cartesian/fabricated matches.

### Recommended Architecture for Subsequent Phases:
Keep them as **two separate analytical tracks** in Oracle SQL and Power BI:
- **Track A (Channel & Engagement Overview):** Powered by `website_wata.csv` — answers *"Which traffic sources drive longer sessions, lower bounce rates, and higher conversion?"*
- **Track B (E-Commerce Funnel, Product & User Behaviour):** Powered by `2019-Oct.csv` through `2020-Feb.csv` — answers *"How do users move from view -> cart -> purchase, what products/brands generate revenue, and when do users shop?"*

---

*Phase 1 complete. Waiting for user approval before beginning Phase 2 (data cleaning, schema design, or SQL/dashboard implementation).*
