# Phase 4: Exploratory Data Analysis (EDA) Report

**Project Title:** Website Traffic and User Behaviour Analysis  
**Tools Used:** Python, Pandas (`3.1.2`), NumPy (`2.4.6`), Matplotlib (`3.11.2`), Seaborn (`0.13.2`)  
**Script:** `src/phase4_analysis.py`  
**Results JSON:** `reports/phase4_eda_results.json`  
**Notebook:** `notebooks/phase4_exploratory_analysis.ipynb`  
**Charts Directory:** `dashboard/eda_charts/`

---

## 1. Input Verification & Analytical Separation

Before running EDA, `verify_inputs()` confirmed that all cleaned datasets in `data/Processed/` exist, match their expected Phase 2 schemas, and match Phase 2 row counts (`0` processing errors):

| Track | Input File(s) | Verified Rows | Verified Columns | Matches Phase 2? |
|---|---|---:|---:|---|
| **Track A** | `website_wata_cleaned.csv` | `2,000` | `11` | Yes (`2,000`) |
| **Track B** | `2019-Oct_cleaned.csv` | `3,889,128` | `14` | Yes (`3,889,128`) |
| **Track B** | `2019-Nov_cleaned.csv` | `4,389,144` | `14` | Yes (`4,389,144`) |
| **Track B** | `2019-Dec_cleaned.csv` | `3,349,426` | `14` | Yes (`3,349,426`) |
| **Track B** | `2020-Jan_cleaned.csv` | `4,039,652` | `14` | Yes (`4,039,652`) |
| **Track B** | `2020-Feb_cleaned.csv` | `3,916,392` | `14` | Yes (`3,916,392`) |
| **Track B Total** | **5 Monthly Cleaned CSVs** | **`19,583,742`** | **`14`** | **Yes (`19,583,742`)** |

> [!NOTE]
> Track A and Track B have **no common key** and were analyzed completely separately. All raw (`data/Raw/`) and cleaned (`data/Processed/`) CSV files remain untouched. Track B was processed using **250,000-row Pandas chunks** paired with **disk-backed SQLite (`user_agg` and `session_agg`)** for exact user-level and valid-session aggregation without keeping multi-million-row lookup dictionaries in RAM.

---

## 2. Track A Findings — Website Traffic Analysis (`website_wata_cleaned.csv`)

### 2.1 Shape, Data Types & Descriptive Statistics
- **Shape:** `2,000` rows × `11` columns (`0` missing values).
- **Data Types:** `page_views`, `previous_visits`, and the 3 flag columns (`int64`); `session_duration`, `bounce_rate`, `time_on_page`, `conversion_rate` (`float64`); `traffic_source`, `visitor_type` (`str`).

| Metric | Mean | Std Dev | Min | Median (50%) | Max |
|---|---:|---:|---:|---:|---:|
| `page_views` | 4.9505 | 2.1839 | 0.0000 | 5.0000 | 14.0000 |
| `session_duration` | 3.0220 | 3.1045 | 0.0036 | 1.9940 | 20.2905 |
| `bounce_rate` | 0.2848 | 0.1598 | 0.0079 | 0.2664 | 0.8449 |
| `time_on_page` | 4.0274 | 2.8874 | 0.0685 | 3.3153 | 24.7962 |
| `previous_visits` | 1.9785 | 1.4329 | 0.0000 | 2.0000 | 9.0000 |
| `conversion_rate` | 0.9821 | 0.0657 | 0.3437 | 1.0000 | 1.0000 |

- **Correlation Insight:** Pairwise linear correlations among `page_views`, `session_duration`, `bounce_rate`, `time_on_page`, and `previous_visits` are all near zero (`-0.0287` to `+0.0393`), meaning those engagement metrics vary largely independently of each other. Meanwhile, `conversion_rate` shows mild positive correlations with `time_on_page` (`+0.2297`), `session_duration` (`+0.1778`), `page_views` (`+0.1266`), and `previous_visits` (`+0.1095`), and a slight negative correlation with `bounce_rate` (`-0.0491`).

### 2.2 Traffic Source Performance (`track_a_traffic_source_metrics.png`)

| Traffic Source | Visits | Share (%) | Avg Page Views | Avg Session Duration | Avg Bounce Rate | Avg Time on Page | Avg Conversion Rate | % CR = 1.0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Organic` | 786 | 39.30% | 5.03 | 3.1042 | 0.2818 | 3.9780 | 0.9823 | 88.55% |
| `Paid` | 428 | 21.40% | 4.94 | 2.9428 | 0.2960 | 4.0869 | 0.9790 | 86.21% |
| `Referral` | 301 | 15.05% | 4.98 | 3.1255 | 0.2663 | 3.9845 | 0.9877 | 91.36% |
| `Social` | 269 | 13.45% | 4.70 | 3.0573 | 0.2963 | 4.1883 | 0.9827 | 89.96% |
| `Direct` | 216 | 10.80% | 4.96 | 2.6921 | 0.2846 | 3.9490 | 0.9787 | 88.43% |

- **Takeaway:** `Organic` brings the largest share of traffic (`39.30%`), followed by `Paid` (`21.40%`). `Referral` visits have the lowest average bounce rate (`0.2663`), longest average session duration (`3.1255`), and highest average conversion rate (`0.9877`). `Direct` has the shortest average session duration (`2.6921`).

### 2.3 New vs. Returning Visitors (`track_a_visitor_type_comparison.png`)
- **Returning Visitors (`previous_visits >= 1`):** `1,718` visits (`85.90%`), average `page_views = 4.95`, `session_duration = 3.0004`, `bounce_rate = 0.2849`, `conversion_rate = 0.9844` (`89.99%` with `conversion_rate = 1.0`).
- **New Visitors (`previous_visits = 0`):** `282` visits (`14.10%`), average `page_views = 4.98`, `session_duration = 3.1542`, `bounce_rate = 0.2837`, `conversion_rate = 0.9675` (`80.50%` with `conversion_rate = 1.0`).
- **Takeaway:** Returning visitors represent the vast majority (`85.90%`) and have a higher proportion of records with `conversion_rate = 1.0` (`89.99%` vs. `80.50%`), even though New visitors have slightly higher average `session_duration`.

### 2.4 Investigation of `conversion_rate = 1.0` vs. `!= 1.0` & Flags (`track_a_distributions_and_conversion.png`, `track_a_correlation_and_flags.png`)

| Conversion Group | Records | Share (%) | Avg Page Views | Avg Session Duration | Avg Time on Page | Avg Bounce Rate | Avg Previous Visits | Min–Max CR |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `Conversion Rate = 1.0` | 1,773 | 88.65% | 5.06 | 3.2590 | 4.3013 | 0.2809 | 2.06 | 1.0000 – 1.0000 |
| `Conversion Rate != 1.0` | 227 | 11.35% | 4.06 | 1.1711 | 1.8884 | 0.3152 | 1.38 | 0.3437 – 0.9998 |

- **Why is `1.0` so frequent?** Records with `conversion_rate = 1.0` have ~`2.8×` longer average `session_duration` (`3.26` vs. `1.17`), ~`2.3×` longer average `time_on_page` (`4.30` vs. `1.89`), and more `page_views` (`5.06` vs. `4.06`) than `!= 1.0` records. While a value of `1.0` alone does not prove artificial capping, conversion rate clearly concentrates at `1.0` once engagement metrics pass low levels.
- **Data-Quality & Review Flags:**
  - `is_conversion_rate_one = 1`: `1,773` records (`88.65%`).
  - `is_time_inconsistent = 1` *(review flag only, pending unit/definition verification)*: `1,295` records (`64.75%`).
  - `is_zero_page_views = 1`: `14` records (`0.70%`).

---

## 3. Track B Findings — E-Commerce Clickstream Analysis (`2019-Oct` to `2020-Feb`)

### 3.1 Event Distribution & Distinguishing Events vs. Users vs. Sessions (`track_b_event_distribution_and_monthly.png`)
Across all five months, **`19,583,742` cleaned events** were recorded (`0` CSV nulls):
- `view`: `9,656,790` (`49.31%`)
- `cart`: `5,652,991` (`28.87%`)
- `remove_from_cart`: `2,987,859` (`15.26%`)
- `purchase`: `1,286,102` (`6.57%`)

**Crucial Distinction — Events vs. Unique Users vs. Valid Sessions:**
- **Total Events:** `19,583,742`
- **Unique Users (`user_id`):** `1,639,358` (`11.95` events/user, `2.77` valid sessions/user). Of these, **`110,518` users (`6.74%`)** completed at least one purchase.
- **Unique Valid Sessions (`user_session`, excluding `4,085` `'unknown_session'` events):** `4,535,941` sessions (`4,280,701` included a view, `985,780` included a cart addition, and **`155,617` included a purchase**).
- **Event Ratios vs. True Session Conversion (`track_b_funnel_and_session_conversion.png`):**
  - Aggregate event ratios are `cart / view = 58.54%`, `purchase / cart = 22.75%`, and `purchase / view = 13.32%`.
  - **True session-level purchase conversion rate** is **`3.43%`** (`155,617 / 4,535,941` valid sessions). Event ratios appear much higher than session conversion because buying sessions average `~8.26` purchased items per buying session (`1,286,102` purchase events across `155,617` purchasing sessions).

### 3.2 Monthly & Daily Trends (`track_b_daily_trends.png`)

| Month | Total Events | Unique Users | Valid Sessions | Views | Carts | Removals | Purchases | Valid Purchase Revenue ($) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `2019-10` | 3,889,128 | 399,664 | 873,960 | 1,862,050 | 1,204,218 | 577,579 | 245,281 | 1,210,921.55 |
| `2019-11` | 4,389,144 | 368,232 | 942,022 | 2,075,993 | 1,289,632 | 701,250 | 322,269 | 1,530,831.06 |
| `2019-12` | 3,349,426 | 370,154 | 839,812 | 1,728,221 | 911,641 | 496,498 | 213,066 | 1,077,689.23 |
| `2020-01` | 4,039,652 | 410,073 | 965,351 | 2,037,501 | 1,128,662 | 609,884 | 263,605 | 1,321,825.06 |
| `2020-02` | 3,916,392 | 391,055 | 931,668 | 1,953,025 | 1,118,838 | 602,648 | 241,881 | 1,207,000.80 |

- **Monthly & Daily Spikes:** `2019-11` had the highest event volume (`4,389,144`), purchases (`322,269`), and valid revenue (`$1,530,831.06`), driven heavily by a sharp single-day spike on **`2019-11-22`** (`255,966` total events and `22,779` purchases). `2019-12` was the lowest-volume month (`3,349,426` events), followed by a rebound in `2020-01` (`410,073` unique users — the highest monthly user count).

### 3.3 Peak Shopping Hours (UTC) & Weekdays (`track_b_hourly_and_weekday.png`)
- **Hourly Pattern (UTC):** Activity is lowest overnight between `00:00` and `03:00 UTC` (minimum at `01:00 UTC`: `173,152` events), rises steadily from `06:00` to `12:00 UTC` (`1,181,331` events), dips slightly mid-afternoon, and reaches its **overall peak at `19:00 UTC`** (`1,287,480` events, `76,486` purchases).
- **Weekday Pattern:** **Thursday** is the busiest day (`2,972,446` events, `206,019` purchases), followed closely by Wednesday (`2,939,345`) and Tuesday (`2,884,042`). Traffic and purchases are noticeably lower on **Saturday** (`2,510,940` events, `155,649` purchases) and **Sunday** (`2,620,821` events, `164,442` purchases).

### 3.4 Popular Products, Brands & Categories (`track_b_top_brands_and_products.png`)
- **Top Product by Purchases:** `product_id = 5809910` (`93,511` views, `27,761` carts, `7,549` purchases, `$39,202.47` valid purchase revenue).
- **Brand Coverage (`'unknown'` vs. Named):**
  - `'unknown'` brand accounts for `8,265,149` events (`42.20%` of all events), `549,432` purchases, and `$2,563,155.51` in valid purchase revenue (`40.38%` of `$6,348,267.70` total valid purchase revenue).
  - Top 5 named brands by valid purchase revenue: `runail` (`$343,306.15`, `111,350` purchases), `grattol` (`$266,295.94`), `irisk` (`$223,771.21`), `uno` (`$190,719.46`), and `strong` (`$151,941.80`).
- **Category Coverage:** Because `category_code = 'unknown'` on `19,240,810` rows (`98.25%`), `category_id` gives full coverage (top `category_id = 1487580005092295511` with `$418,307.97` valid revenue). Among the `1.75%` populated `category_code` rows, `appliances.environment.vacuum` (`145,812` events, `$138,623.97`) and `stationery.cartrige` (`56,776` events, `6,270` purchases) lead.

### 3.5 Missing Values & Negative Prices Investigation
- **Original CSV `NULL`s vs. `'unknown'` Labels vs. Phase 2 Replacements:**
  - Actual `NULL`/`NaN` cells in the cleaned CSVs = **`0`**.
  - Existing `'unknown'` / `'unknown_session'` labels in the cleaned CSVs: `category_code` (`19,240,810`, `98.25%`), `brand` (`8,265,149`, `42.20%`), and `user_session` (`4,085`, `0.02%`).
  - Comparison against Phase 2 `data_cleaning_report.md` shows these match the exact counts of original missing values replaced in Phase 2 (`0` pre-existing `'unknown'` labels before Phase 2).
- **Price Flags (`valid`, `zero`, `negative`):**
  - `valid` (`price > 0`): `19,497,292` events (`1,285,982` purchases totaling `$6,348,267.70`).
  - `zero` (`price = 0`): `86,326` events (`1` purchase, `30,489` views, `37,358` carts, `18,478` removals).
  - `negative` (`price < 0`, **values requiring investigation**): `124` events total (`119` on `purchase` totaling `-$3,674.64`, `2` on `view` totaling `-$103.18`, `3` on `remove_from_cart` totaling `-$95.24`; minimum `-79.37`). Monthly negative-price purchase counts range from `16` (`2019-11`) to `34` (`2020-01`).

---

## 4. Key Limitations

1. **Track A (`website_wata_cleaned.csv`) Limitations:**
   - Contains `2,000` rows with no timestamps or user/session IDs, and `88.65%` of `conversion_rate` values equal `1.0` (only `227` rows have variation below `1.0`).
   - `64.75%` of rows have `time_on_page > session_duration` (`is_time_inconsistent = 1`), kept as a review flag because original measurement units/definitions are unverified.
2. **Track B (E-Commerce CSVs) Limitations:**
   - `category_code` is missing (`'unknown'`) in `98.25%` of rows and `brand` in `42.20%`, limiting text-based category/brand completeness.
   - No `quantity` column exists in raw logs; Phase 2 exact deduplication prevents double-counting telemetry bursts but may collapse identical multi-unit actions logged in the same second.
   - All timestamps are UTC (`event_hour` peak at `19:00 UTC` reflects the store's local timezone offset, which is not provided in the dataset).
   - `124` negative-price rows exist (`119` on `purchase`) and require domain verification before deciding whether to net them against gross revenue.

---

## 5. Generated Phase 4 Outputs

- **Analysis Script:** `src/phase4_analysis.py`
- **Results JSON:** `reports/phase4_eda_results.json`
- **Executed Notebook:** `notebooks/phase4_exploratory_analysis.ipynb`
- **EDA Report:** `reports/phase4_eda_report.md`
- **Charts (`dashboard/eda_charts/`):**
  - `track_a_traffic_source_metrics.png`
  - `track_a_visitor_type_comparison.png`
  - `track_a_distributions_and_conversion.png`
  - `track_a_correlation_and_flags.png`
  - `track_b_event_distribution_and_monthly.png`
  - `track_b_daily_trends.png`
  - `track_b_hourly_and_weekday.png`
  - `track_b_top_brands_and_products.png`
  - `track_b_funnel_and_session_conversion.png`

---

*Phase 4 complete. Results verified in `reports/phase4_eda_results.json`.*
