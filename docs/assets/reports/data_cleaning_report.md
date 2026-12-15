# Phase 2: Data Cleaning & Preparation Report

**Project Title:** Website Traffic and User Behaviour Analysis  
**Tech Stack:** Python, Oracle SQL, Power BI  
**Phase:** Phase 2 — Data Cleaning & Preparation  
**Cleaning Scripts:** `src/clean_website_wata.py`, `src/clean_ecommerce.py`  
**Validation Script:** `src/validate_cleaned.py`

---

## 1. Overview & Key Principles Followed

1. **Raw Files Protected:** All six original CSV files in `data/Raw/` were read in read-only mode and remain completely unchanged.
2. **Datasets Kept Separate:** `website_wata.csv` and the 5-month e-commerce dataset (`2019-Oct.csv` to `2020-Feb.csv`) have no common primary/foreign key and were cleaned into separate files inside `data/Processed/`.
3. **Memory-Safe Chunk Processing:** The 5 large e-commerce CSVs (~2.43 GB total raw size, 20.69 million rows) were processed one file at a time in **chunks of 100,000 rows** using Python streaming (`src/clean_ecommerce.py`), avoiding high RAM consumption.
4. **No Oracle SQL or Power BI Yet:** Phase 2 stops cleanly after generating and validating the processed CSV datasets.

---

## 2. Task 1: Cleaning `website_wata.csv`

### 2.1 Data Types & Consistency Checks
- **Rows & Columns (Raw):** `2,000` rows × `7` columns (`0` missing values, `0` exact duplicate rows, `0` leading/trailing whitespace issues).
- **Range Checks:**
  - `Page Views < 0`: `0` rows
  - `Session Duration <= 0`: `0` rows
  - `Bounce Rate < 0` or `> 1`: `0` rows
  - `Time on Page <= 0`: `0` rows
  - `Previous Visits < 0`: `0` rows
  - `Conversion Rate < 0` or `> 1`: `0` rows

### 2.2 Investigation: Why Are 88.65% of `Conversion Rate` Values Exactly `1.0`?
Out of `2,000` rows, **`1,773` rows (`88.65%`) have `Conversion Rate = 1.0`**, while only **`227` rows (`11.35%`) have `Conversion Rate < 1.0`** (ranging from `0.3437` to `0.9998`, average `0.8420`).

Comparing the two groups reveals why:
- **Group `Conversion Rate == 1.0` (`n = 1,773`):**
  - Average `Page Views`: `5.06` (max `14`)
  - Average `Session Duration`: `3.26` (max `20.29`)
  - Average `Time on Page`: `4.30` (max `24.80`)
  - Average `Previous Visits`: `2.06` (max `9`)
- **Group `Conversion Rate < 1.0` (`n = 227`):**
  - Average `Page Views`: `4.06` (max `8`)
  - Average `Session Duration`: `1.17` (max `5.43`)
  - Average `Time on Page`: `1.89` (max `6.17`)
  - Average `Previous Visits`: `1.38` (max `6`)

**Observation:** Rows with `Conversion Rate == 1.0` have higher average `Session Duration`, `Time on Page`, `Page Views`, and `Previous Visits` than rows with `< 1.0`. While this pattern is consistent with a threshold or upper-bound effect, a value of `1.0` alone does not prove that the dataset was artificially capped. Therefore, these records are flagged neutrally (`is_conversion_rate_one`) rather than assumed to be capped.

### 2.3 Investigation: Other Observations for Review
1. **`Page Views == 0` (`14` rows, `0.70%`):** These rows still have positive `Session Duration`, positive `Time on Page`, and high `Conversion Rate` (up to `1.0`), which warrants flagging for review.
2. **`Time on Page > Session Duration` (`1,295` rows, `64.75%`):** More than half of the records show `Time on Page` numerically greater than `Session Duration` (for example, `Session Duration = 1.62` while `Time on Page = 9.64`). Because the units and definitions of `Session Duration` and `Time on Page` are not verified in the source metadata (e.g., whether they use different time units or aggregation definitions), this is kept strictly as a **review flag** (`is_time_inconsistent`) rather than classifying it as a confirmed data error.

### 2.4 Cleaning Decisions for `website_wata.csv`
All `2,000` original records and all original numeric measurements were preserved intact (zero duplicate rows detected; duplicate counting is reported in `reports/website_wata_cleaning_summary.json` without removing any rows):
- **Standardized column names (`snake_case`):** `page_views`, `session_duration`, `bounce_rate`, `traffic_source`, `time_on_page`, `previous_visits`, `conversion_rate`.
- **Standardized text formatting:** Trimmed whitespace and normalized `traffic_source` (`Organic`, `Paid`, `Referral`, `Social`, `Direct`).
- **Added analytical & review flag columns:**
  - `visitor_type`: `'New'` (`282` rows where `previous_visits == 0`) or `'Returning'` (`1,718` rows where `previous_visits >= 1`).
  - `is_conversion_rate_one`: `1` if `conversion_rate == 1.0` (`1,773` rows), else `0` (`227` rows).
  - `is_zero_page_views`: `1` if `page_views == 0` (`14` rows), else `0`.
  - `is_time_inconsistent`: Review flag (`1` if `time_on_page > session_duration`, `1,295` rows; else `0`) — not treated as a confirmed data error pending unit/definition verification.
- **Saved outputs:** `data/Processed/website_wata_cleaned.csv` (`2,000` rows × `11` columns) and `reports/website_wata_cleaning_summary.json`.

---

## 3. Task 2: Cleaning the 5-Month E-Commerce Kaggle Dataset

Processed files: `2019-Oct.csv`, `2019-Nov.csv`, `2019-Dec.csv`, `2020-Jan.csv`, and `2020-Feb.csv`.

### 3.1 Investigation of Duplicate Records (Before Removal)
A detailed check on `2019-Oct.csv` found `213,155` extra exact duplicate rows across `205,082` duplicated row patterns. Breaking down those duplicates by `event_type`:
- `remove_from_cart`: `184,531` (`86.57%` of all duplicates)
- `cart`: `28,167` (`13.21%`)
- `purchase`: `343` (`0.16%`)
- `view`: `114` (`0.05%`)

**Why do they occur?** The raw Kaggle dataset logs timestamps at 1-second precision and has **no `quantity` column**. When a user rapidly clicks "remove" or "add to cart" multiple times within the same second (or telemetry fires duplicate events in the same second), identical rows with the exact same `event_time`, `event_type`, `product_id`, `user_id`, and `user_session` are written.

**Decision:** Exact full-row duplicates across all 9 raw columns were removed using collision-free 128-bit `blake2b` row hashing during chunked streaming (`1,109,098` duplicate rows removed across the 5 months, `5.36%` of raw rows). Removing exact duplicates prevents double-counting rapid telemetry clicks in funnel analysis, while noting the minor trade-off that multiple units of the exact same product bought/added in the exact same second collapse to one event row.

### 3.2 Investigation of Negative & Zero Prices
Inspection across all five raw files found **`131` rows with `price < 0`** (`0.0006%` of 20.69M rows) and **`104,157` rows with `price == 0`**:
- **Negative prices in raw files:**
  - `2019-Oct.csv`: `20` rows (all `purchase`; sample `category_id = 1487580014042939619`, prices such as `-7.94`, `-15.87`, `-23.81`, `-47.62`)
  - `2019-Nov.csv`: `17` rows (all `purchase`)
  - `2019-Dec.csv`: `18` rows (all `purchase`)
  - `2020-Jan.csv`: `39` rows (`36` `purchase`, `2` `view`, `1` `remove_from_cart`)
  - `2020-Feb.csv`: `37` rows (`35` `purchase`, `2` `remove_from_cart`)
- **Why do negative prices occur?** Because almost all negative-price rows (`126` out of `131`) are `purchase` events with fixed-denomination negative amounts (e.g., `-7.94`, `-15.87`, `-23.81`, `-47.62`), they represent **discount coupons, gift certificates, or checkout credit deductions** rather than positive-priced products.

**Decision:** Following project rules, **negative prices were NOT replaced with zero**. The original `price` values were preserved, and a new `price_flag` column (`valid`, `zero`, `negative`) was added so Oracle SQL and Power BI queries can clearly separate **Gross Product Revenue** (`price_flag = 'valid'`) from **Net Checkout Revenue** (including `negative` adjustments).

### 3.3 Handling Missing Values
- **`category_code` (~98.35% missing in raw files):** Filled empty values with `'unknown'` instead of dropping rows (dropping would discard 98%+ of all user behaviour data).
- **`brand` (~40.4%–43.9% missing in raw files):** Filled empty values with `'unknown'` so SQL `GROUP BY brand` and Power BI charts account for unbranded items cleanly.
- **`user_session` (~0.015%–0.031% missing in raw files):** Filled empty values with `'unknown_session'` rather than deleting valid `user_id` and purchase events.
- **`event_time`, `event_type`, `product_id`, `category_id`, `price`, `user_id`:** `0` missing values across all five raw files.

### 3.4 Datetime Conversion, Standardized Columns & Derived Features
- Parsed `event_time` from `'YYYY-MM-DD HH:MM:SS UTC'` into validated `YYYY-MM-DD HH:MM:SS` UTC strings (`0` invalid timestamps encountered across all 5 files).
- Kept standardized `snake_case` column names and preserved `product_id`, `category_id`, `user_id`, and `user_session`.
- Added 5 new analytical columns:
  1. `event_date` (`YYYY-MM-DD`)
  2. `event_month` (`YYYY-MM`)
  3. `event_hour` (`0`–`23`)
  4. `day_of_week` (`Monday`–`Sunday`)
  5. `price_flag` (`valid`, `zero`, `negative`)

**Final Cleaned E-Commerce Schema (`14` columns):**
`event_time`, `event_date`, `event_month`, `event_hour`, `day_of_week`, `event_type`, `product_id`, `category_id`, `category_code`, `brand`, `price`, `price_flag`, `user_id`, `user_session`

---

## 4. Task 4: Validation Results

### 4.1 Row Count Comparison (Original vs. Cleaned)

| Dataset | Raw Rows | Duplicates Removed | Cleaned Rows | Retention % | Chunks (100k/chunk) |
|---|---:|---:|---:|---:|---:|
| `website_wata.csv` | 2,000 | 0 | 2,000 | 100.00% | — |
| `2019-Oct.csv` | 4,102,283 | 213,155 | 3,889,128 | 94.80% | 42 |
| `2019-Nov.csv` | 4,635,837 | 246,693 | 4,389,144 | 94.68% | 47 |
| `2019-Dec.csv` | 3,533,286 | 183,860 | 3,349,426 | 94.80% | 36 |
| `2020-Jan.csv` | 4,264,752 | 225,100 | 4,039,652 | 94.72% | 43 |
| `2020-Feb.csv` | 4,156,682 | 240,290 | 3,916,392 | 94.22% | 42 |
| **E-Commerce Total (5 Months)** | **20,692,840** | **1,109,098** | **19,583,742** | **94.64%** | **210** |

### 4.2 Missing Values Imputed & Remaining Missing Check
Validation via `src/validate_cleaned.py` checked every cell of every cleaned file:

| Cleaned File | `category_code` Filled | `brand` Filled | `user_session` Filled | Remaining Missing Cells | Type Errors |
|---|---:|---:|---:|---:|---:|
| `website_wata_cleaned.csv` | — | — | — | **0** | **0** |
| `2019-Oct_cleaned.csv` | 3,823,749 | 1,571,314 | 574 | **0** | **0** |
| `2019-Nov_cleaned.csv` | 4,315,582 | 1,879,959 | 755 | **0** | **0** |
| `2019-Dec_cleaned.csv` | 3,292,700 | 1,428,211 | 714 | **0** | **0** |
| `2020-Jan_cleaned.csv` | 3,967,172 | 1,678,594 | 1,136 | **0** | **0** |
| `2020-Feb_cleaned.csv` | 3,841,607 | 1,707,071 | 906 | **0** | **0** |

### 4.3 Price Flag & Event Type Verification (Cleaned E-Commerce Data)

| Month | `view` | `cart` | `remove_from_cart` | `purchase` | `valid` Price | `zero` Price | `negative` Price |
|---|---:|---:|---:|---:|---:|---:|---:|
| `2019-10` | 1,862,050 | 1,204,218 | 577,579 | 245,281 | 3,883,082 | 6,026 | 20 |
| `2019-11` | 2,075,993 | 1,289,632 | 701,250 | 322,269 | 4,377,673 | 11,455 | 16 |
| `2019-12` | 1,728,221 | 911,641 | 496,498 | 213,066 | 3,341,889 | 7,520 | 17 |
| `2020-01` | 2,037,501 | 1,128,662 | 609,884 | 263,605 | 4,032,102 | 7,513 | 37 |
| `2020-02` | 1,953,025 | 1,118,838 | 602,648 | 241,881 | 3,862,546 | 53,812 | 34 |

### 4.4 Remaining Data Quality Notes for Downstream Analysis (Phase 3+)
Even after cleaning, analysts using Oracle SQL and Power BI should keep these documented caveats in mind:
1. **`website_wata_cleaned.csv`:**
   - `88.65%` of `conversion_rate` values equal `1.0` (`is_conversion_rate_one = 1`).
   - `64.75%` of rows have `time_on_page > session_duration` (`is_time_inconsistent = 1`, kept strictly as a review flag until units/definitions are verified), and `14` rows have `page_views = 0` (`is_zero_page_views = 1`).
2. **E-Commerce Cleaned Files (`2019-Oct` to `2020-Feb`):**
   - `category_code` is `'unknown'` for `~98.35%` of records; category-level analysis should primarily group by `category_id` rather than relying solely on `category_code`.
   - `brand` is `'unknown'` for `~40%–44%` of records.
   - `124` cleaned rows across the 5 months have negative `price` (`price_flag = 'negative'`), representing discount/credit items; exclude `price_flag = 'negative'` when reporting gross product sales, or include them when reporting net checkout totals.
   - `86,326` cleaned rows have `price = 0.00` (`price_flag = 'zero'`, with a noticeable jump to `53,812` zero-price events in `2020-02`).
   - `4,085` cleaned rows have `user_session = 'unknown_session'`; exclude `'unknown_session'` when computing per-session averages or session funnel metrics.
   - Because the raw data has no `quantity` column, exact duplicate removal collapses multi-unit actions logged in the exact same second.

---

*Phase 2 complete. Cleaned datasets validated (`0` missing cells, `0` type errors).*
