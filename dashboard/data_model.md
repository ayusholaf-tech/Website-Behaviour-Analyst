# Power BI Data Model Documentation

**Project:** Website Traffic and User Behaviour Analysis (Phase 5)  
**Data Folder:** `dashboard/powerbi_data/`  
**Generator Script:** `src/phase5_prepare_powerbi_data.py`  
**Validation Manifest:** `reports/powerbi_data_manifest.json`

---

## 1. Why Aggregated Tables Are Used Instead of 19.58M Raw Rows

Importing all five cleaned e-commerce CSVs (`19,583,742` rows, ~3.1 GB) directly into Power BI Desktop creates slow refreshes, large `.pbix` memory footprints, and slow DAX visuals. Instead, `src/phase5_prepare_powerbi_data.py` pre-aggregates Track B into compact Star Schema CSV tables (**`5,085` Track B rows** + **`2,000` Track A rows** = **`7,085` rows total**, `~560 KB`) while reconciling 100% with Phase 4 verified totals (`19,583,742` events, `$6,348,267.70` valid purchase revenue).

> [!IMPORTANT]
> **Strict Track Separation:** Track A (`pbi_website_traffic`) and Track B (`pbi_dim_calendar_month` + `pbi_ecom_*`) have **no common key** and **zero relationships** between them in Power BI Model View.

---

## 2. Model Relationship Diagram

```text
TRACK A (Standalone Table — No Relationships)
+---------------------------+
|   pbi_website_traffic     |  (2,000 rows)
+---------------------------+


TRACK B (Star Schema — Connected on event_month)
                   +--------------------------+
                   |  pbi_dim_calendar_month  |  (5 rows, PK: event_month)
                   +------------+-------------+
                                |  1 : * (Single-direction filter)
      +-------------+-----------+-----------+-------------+-------------+
      |             |                       |             |             |
      v             v                       v             v             v
pbi_ecom_      pbi_ecom_               pbi_ecom_     pbi_ecom_     pbi_ecom_
daily_events   hourly_patterns         brands        categories    top_products
(1,084 rows)   (3,360 rows)            (135 rows)    (130 rows)    (202 rows)
                                            |             |
                                            v             v
                                       pbi_ecom_     pbi_ecom_
                                       price_dist    category_codes
                                       (104 rows)    (59 rows)

                                       +-----------------------------+
                                       | pbi_ecom_user_session_      | (5 rows, 1:* single-dir or 1:1 with Month)
                                       | monthly                     |
                                       +-----------------------------+

Standalone KPI Reference Table (1 row, no relationships):
+------------------------------------+
| pbi_ecom_user_session_overall      |  (1 row — exact 5-month SQLite totals)
+------------------------------------+
```

---

## 3. Table-by-Table Documentation & Data Types

### Track A Table

#### 1. `pbi_website_traffic.csv` (`2,000` rows, `0` nulls)
- **Purpose:** Powers all visuals and slicers on Dashboard A (Website Traffic Analysis).
- **Columns & Power BI Data Types:**
  - `record_id` (`Whole Number`) — Unique row index `1..2000` for scatter-plot granularity
  - `page_views` (`Whole Number`)
  - `session_duration` (`Decimal Number`)
  - `bounce_rate` (`Decimal Number`, format as Percentage `0.00%` or Decimal `0.0000`)
  - `traffic_source` (`Text`)
  - `time_on_page` (`Decimal Number`)
  - `previous_visits` (`Whole Number`)
  - `conversion_rate` (`Decimal Number`, format as `0.00%` or `0.0000`)
  - `visitor_type` (`Text`: `New` / `Returning`)
  - `is_conversion_rate_one` (`Whole Number`: `0`/`1`)
  - `is_zero_page_views` (`Whole Number`: `0`/`1`)
  - `is_time_inconsistent` (`Whole Number`: `0`/`1` — review flag only)
  - `conversion_rate_group` (`Text`: `Conversion Rate = 1.0` / `Conversion Rate != 1.0`)
  - `zero_page_views_flag` (`Text`: `Page Views = 0` / `Page Views > 0`)
  - `time_review_flag_status` (`Text`: `Needs Unit/Definition Review` / `Time Consistent`)
  - `duration_bucket` (`Text`: unit-neutral numeric ranges `< 0 (Invalid/Review)`, `0.00 - 1.00`, `1.01 - 3.00`, `3.01 - 6.00`, `6.01 - 25.00`, `> 25.00 (Out of Expected Range)`, `Missing` — units not assumed without verified metadata)

---

### Track B Dimension & Summary Tables

#### 2. `pbi_dim_calendar_month.csv` (`5` rows, `0` nulls)
- **Purpose:** Central Month dimension for slicing all Track B visuals simultaneously.
- **Columns:** `event_month` (`Text`, PK), `month_label` (`Text` — sort by `month_sort_order`), `month_sort_order` (`Whole Number` `1..5`), `year` (`Whole Number`), `quarter` (`Text`).

#### 3. `pbi_ecom_daily_events.csv` (`1,084` rows, `0` nulls)
- **Purpose:** Powers Total Events, Event Type Distribution, Monthly & Daily Trends, Weekday Patterns, Event-Based Funnel Ratios, and Valid vs. Negative Price Revenue.
- **Columns:** `event_date` (`Date`), `event_month` (`Text`, FK), `day_of_week` (`Text` — sort by `weekday_num`), `weekday_num` (`Whole Number` `1..7`), `event_type` (`Text`), `price_flag` (`Text`), `event_count` (`Whole Number`), `price_sum` (`Fixed Decimal / Currency`).

#### 4. `pbi_ecom_hourly_patterns.csv` (`3,360` rows, `0` nulls)
- **Purpose:** Powers Hourly Activity (`0..23 UTC`) and Hour × Weekday patterns.
- **Columns:** `event_month` (`Text`, FK), `event_hour` (`Whole Number`), `day_of_week` (`Text` — sort by `weekday_num`), `weekday_num` (`Whole Number`), `event_type` (`Text`), `event_count` (`Whole Number`).

#### 5. `pbi_ecom_brands.csv` (`135` rows, `0` nulls)
- **Purpose:** Powers Popular Brands analysis while explicitly keeping `'unknown'` brand (`42.20%` of events) visible via `brand_status`. Sums to exact `19,583,742` events.
- **Columns:** `event_month` (`Text`, FK), `brand` (`Text`), `brand_status` (`Text`: `Unknown Brand` / `Named Brand (Top 25)` / `Named Brand (Other)` / `Missing (NULL)` fallback), `total_events` (`Whole Number`), `view_events` (`Whole Number`), `cart_events` (`Whole Number`), `remove_events` (`Whole Number`), `purchase_events` (`Whole Number`), `valid_purchase_revenue` (`Fixed Decimal / Currency`).

#### 6. `pbi_ecom_categories.csv` (`130` rows, `0` nulls)
- **Purpose:** Powers Popular Categories by `category_id` (since `category_code` is `'unknown'` for `98.25%` of events), handling NULL/`unknown` IDs explicitly via `category_status`. Sums to exact `19,583,742` events.
- **Columns:** `event_month` (`Text`, FK), `category_id` (`Text` — keep as Text to prevent 19-digit precision loss!), `category_code` (`Text`), `category_status` (`Text`: `Named Category ID (Top 25)` / `Named Category ID (Other)` / `Unknown Category ID` / `Missing (NULL)`), `total_events`, `view_events`, `cart_events`, `remove_events`, `purchase_events` (`Whole Number`), `valid_purchase_revenue` (`Currency`).

#### 7. `pbi_ecom_category_codes.csv` (`59` rows, `0` nulls)
- **Purpose:** Shows populated `category_code` categories alongside `'unknown'` share (`category_code_status`). Sums to exact `19,583,742` events.
- **Columns:** `event_month` (`Text`, FK), `category_code` (`Text`), `category_code_status` (`Text`: `Populated` / `Unknown` / `Missing (NULL)` fallback), `total_events`, `view_events`, `purchase_events` (`Whole Number`), `valid_purchase_revenue` (`Currency`).

#### 8. `pbi_ecom_top_products.csv` (`202` rows, `0` nulls)
- **Purpose:** Powers Most Viewed Products (`is_top_25_viewed = 1`) and Most Purchased Products (`is_top_25_purchased = 1`), and surfaces product metadata conflicts rather than silently picking the first row.
- **Columns:** `event_month` (`Text`, FK), `product_id` (`Text`), `brand` (`Text`), `category_id` (`Text`), `category_code` (`Text`), `metadata_conflict_flag` (`Whole Number`: `0`/`1`), `metadata_conflict_details` (`Text`), `is_top_25_viewed` (`Whole Number`), `is_top_25_purchased` (`Whole Number`), `total_events`, `view_events`, `cart_events`, `remove_events`, `purchase_events` (`Whole Number`), `valid_purchase_revenue` (`Currency`).

#### 9. `pbi_ecom_price_distribution.csv` (`104` rows, `0` nulls)
- **Purpose:** Powers Price Distribution across 6 ordered price bands (`band_sort_order` `1..6`) and separates negative-price rows (`< 0 (Negative - Investigate)`) from zero (`0.00`) and positive prices. Sums to exact `19,583,742` events.
- **Columns:** `event_month` (`Text`, FK), `event_type` (`Text`), `price_flag` (`Text`), `price_band` (`Text` — sort by `band_sort_order`, including `Missing Price` at `0`), `band_sort_order` (`Whole Number`), `event_count` (`Whole Number`), `price_sum` (`Currency`).

#### 10. `pbi_ecom_user_session_monthly.csv` (`5` rows, `0` nulls)
- **Purpose:** Exact monthly SQLite unique users and valid sessions (`1:1` with `pbi_dim_calendar_month`).
- **Columns:** `event_month` (`Text`, FK), `total_events`, `unique_users`, `unique_valid_sessions`, `view`, `cart`, `remove_from_cart`, `purchase` (`Whole Number`), `cart_to_view_event_ratio_pct`, `purchase_to_cart_event_ratio_pct`, `purchase_to_view_event_ratio_pct` (`Decimal`), `valid_purchase_items` (`Whole Number`), `valid_purchase_revenue` (`Currency`), `negative_purchase_rows` (`Whole Number`), `negative_purchase_sum` (`Currency`).

#### 11. `pbi_ecom_user_session_overall.csv` (`1` row, `0` nulls)
- **Purpose:** Exact 5-month deduplicated user and valid session metrics from Phase 4 disk-backed SQLite (`1,639,358` unique users, `4,535,941` valid sessions, `3.43%` true session conversion rate), preventing additive errors across months.
- **Columns:** `scope` (`Text`), `total_events`, `total_unique_users`, `buying_users` (`Whole Number`), `buying_user_pct` (`Decimal`), `total_valid_sessions`, `sessions_with_view`, `sessions_with_cart`, `sessions_with_purchase` (`Whole Number`), `session_conversion_rate_pct`, `avg_events_per_user`, `avg_valid_sessions_per_user` (`Decimal`), `unknown_session_events` (`Whole Number`).
