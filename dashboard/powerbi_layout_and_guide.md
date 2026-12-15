# Power BI Dashboard Layout Plan & Desktop Construction Guide

**Project:** Website Traffic and User Behaviour Analysis (Phase 5)  
**Source Data Folder:** `dashboard/powerbi_data/`  
**DAX Reference:** `dashboard/dax_measures.dax`  
**Model Reference:** `dashboard/data_model.md`

> [!IMPORTANT]
> Because Power BI Desktop `.pbix` files are proprietary binary packages authored inside the Windows Power BI Desktop application, **no `.pbix` file was fabricated or claimed to exist**. Follow the step-by-step instructions below to assemble and save `dashboard/website_behaviour_analysis.pbix` in Power BI Desktop using the pre-validated datasets in `dashboard/powerbi_data/`.

---

## 1. Visual Design System & Colour Palette

- **Page Canvas Size:** `16:9` (`1280 × 720` px) with light neutral background (`#F8F9FA`) and white cards (`#FFFFFF`, subtle `1px` border `#E2E8F0`, corner radius `6px`).
- **Typography:** `Segoe UI` (Page Title `18pt Bold`, Section/Card Title `11pt Semibold`, KPI Value `22pt Bold`, Axis/Labels `9pt Regular`).
- **Consistent Academic Palette:**
  - **Primary Navy:** `#1B365D` (Headers, primary bars, total events)
  - **Accent Steel Blue:** `#2B7BBA` (Views, traffic channels, secondary trends)
  - **Positive Teal:** `#1B9E77` (Purchases, valid revenue, returning visitors)
  - **Highlight Amber:** `#D95F02` (Warnings, review flags, negative-price audit, removals)
  - **Neutral Slate:** `#6C757D` (`'unknown'` / `'Other'` buckets)

---

## 2. Dashboard Layout Plan & Visual Field Mappings

### Page 1 — Website Traffic Analysis (`pbi_website_traffic`)
*(Tracks `website_wata_cleaned.csv`, `2,000` rows — completely independent of Track B)*

#### Top Slicer Bar
- **Slicer 1:** `pbi_website_traffic[traffic_source]` (Dropdown / Tile)
- **Slicer 2:** `pbi_website_traffic[visitor_type]` (Tile: `New` / `Returning`)
- **Slicer 3:** `pbi_website_traffic[conversion_rate_group]` (Dropdown: `Conversion Rate = 1.0` / `Conversion Rate != 1.0`)
- **Slicer 4:** `pbi_website_traffic[time_review_flag_status]` (Dropdown — allows toggling review-flagged rows)

#### Top Row: 5 KPI Cards
1. **Total Page Views:** `[Total Page Views]` (`9,901`)
2. **Avg Session Duration:** `[Avg Session Duration]` (`3.02`)
3. **Avg Bounce Rate:** `[Avg Bounce Rate]` (`0.2848` / `28.48%`)
4. **Avg Time on Page:** `[Avg Time on Page]` (`4.03`)
5. **Avg Conversion Rate:** `[Avg Conversion Rate]` (`0.9821` / `98.21%`)

#### Middle & Bottom Rows: 6 Visuals (3 × 2 Clean Grid)

| # | Visual Title | Chart Type | Exact Field Bindings |
|---|---|---|---|
| A1 | **Traffic Source Distribution & Share** | Clustered Bar Chart | **Y-axis:** `pbi_website_traffic[traffic_source]` · **X-axis:** `[Total Visits (Track A)]` · **Tooltips:** `[Traffic Share %]`, `[Avg Bounce Rate]`, `[Avg Conversion Rate]` |
| A2 | **New vs. Returning Visitors** | Donut Chart + Table/Cards | **Legend:** `pbi_website_traffic[visitor_type]` · **Values:** `[Total Visits (Track A)]` · **Tooltips:** `[Avg Session Duration]`, `[Avg Conversion Rate]`, `[Pct CR Equals 1.0]` |
| A3 | **Previous Visits vs. Avg Conversion Rate** | Line and Clustered Column Chart | **X-axis:** `pbi_website_traffic[previous_visits]` · **Column Y-axis:** `[Total Visits (Track A)]` · **Line Y-axis:** `[Avg Conversion Rate]` |
| A4 | **Page Views vs. Conversion Rate** | Scatter Chart (or Line & Column by `page_views`) | **Values (Detail):** `pbi_website_traffic[record_id]` · **X-axis:** `pbi_website_traffic[page_views]` (Don't Summarize) · **Y-axis:** `pbi_website_traffic[conversion_rate]` (Don't Summarize) · **Legend:** `pbi_website_traffic[conversion_rate_group]` |
| A5 | **Session Duration vs. Conversion Rate** | Scatter Chart | **Values (Detail):** `pbi_website_traffic[record_id]` · **X-axis:** `pbi_website_traffic[session_duration]` · **Y-axis:** `pbi_website_traffic[conversion_rate]` · **Legend:** `pbi_website_traffic[conversion_rate_group]` |
| A6 | **Data Quality & Review Indicators** | Horizontal Bar Chart / Multi-Row Card | **Metrics:** `[Pct CR Equals 1.0]` (`88.65%` / `1,773`), `[Pct Time Review Flag]` (`64.75%` / `1,295` — review flag only), `[Pct Zero Page Views]` (`0.70%` / `14`) |

---

### Page 2 — E-commerce Analysis (`pbi_dim_calendar_month` + Track B Product/Brand/Category/Price Tables)
*(Covers Event Distribution, Monthly Trends, Product Analysis, Brand & Category Analysis, and Price Distribution)*

#### Top Slicer Bar
- **Slicer 1:** `pbi_dim_calendar_month[month_label]` (Tile Slicer — sorted by `month_sort_order`; filters all visuals on Page 2)
- **Slicer 2:** `pbi_ecom_brands[brand_status]` (`Named Brand (Top 25)` / `Named Brand (Other)` / `Unknown Brand` — filters Visual B5 only, as `pbi_ecom_brands` connects only to `pbi_dim_calendar_month`)
- **Slicer 3:** `pbi_ecom_price_distribution[price_flag]` (`valid` / `zero` / `negative` — filters Visual B7 only, as `pbi_ecom_price_distribution` connects only to `pbi_dim_calendar_month`)

#### Top Row: 5 KPI Cards
1. **Total Events:** `[Total Events]` (`19.58M`)
2. **Purchase Events:** `[Purchase Events]` (`1.29M`)
3. **Valid Purchase Revenue:** `[Valid Purchase Revenue]` (`$6.35M`, `price_flag = 'valid'`)
4. **Event Ratio Purchase to View %:** `[Event Ratio Purchase to View %]` (`13.32%`)
5. **Negative-Price Purchases (Investigate):** `[Negative Price Purchase Rows]` (`119` rows, `[Negative Price Purchase Sum]` = `-$3,674.64`)

#### Visuals Grid: 7 Visuals (Event Distribution, Monthly Trends, Products, Brands, Categories & Price)

| # | Visual Title | Chart Type | Exact Field Bindings |
|---|---|---|---|
| B1 | **Event Distribution** | Clustered Bar Chart | **Y-axis:** `pbi_ecom_daily_events[event_type]` · **X-axis:** `[Total Events]` |
| B2 | **Monthly Event & Revenue Trends** | Line and Clustered Column Chart | **X-axis:** `pbi_dim_calendar_month[month_label]` (sorted by `month_sort_order`) · **Column Y-axis:** `[Total Events]` · **Legend:** `pbi_ecom_daily_events[event_type]` · **Tooltips:** `[Valid Purchase Revenue]` |
| B3 | **Most Viewed Products (Top 10)** | Clustered Bar Chart | **Y-axis:** `pbi_ecom_top_products[product_id]` · **X-axis:** `[Product View Events]` · **Filter:** `is_top_25_viewed = 1`, Top N (`10`) by `[Product View Events]` |
| B4 | **Most Purchased Products (Top 10)** | Clustered Bar Chart | **Y-axis:** `pbi_ecom_top_products[product_id]` · **X-axis:** `[Product Purchase Events]` · **Tooltips:** `[Product Valid Revenue]`, `pbi_ecom_top_products[metadata_conflict_flag]` · **Filter:** `is_top_25_purchased = 1`, Top N (`10`) by `[Product Purchase Events]` |
| B5 | **Popular Brands by Valid Revenue (Top 10 Named + Unknown Note)** | Clustered Bar Chart + Donut | **Y-axis:** `pbi_ecom_brands[brand]` · **X-axis:** `[Brand Purchase Revenue (Valid)]` · **Tooltips:** `[Brand Total Events]` · **Visual Filter:** Exclude `'Other Named Brands'` when showing Top 10 named brands, plus companion Donut on `brand_status` showing `'Unknown Brand'` (`42.20%` of events) |
| B6 | **Popular Categories (`category_id` Top 10)** | Clustered Bar Chart | **Y-axis:** `pbi_ecom_categories[category_id]` · **X-axis:** `[Category Purchase Revenue (Valid)]` · **Tooltips:** `pbi_ecom_categories[category_code]`, `[Category Total Events]` · **Visual Filter:** Exclude `'Other Categories'`, Top N (`10`), plus note on `pbi_ecom_category_codes` (`98.25%` `'unknown'`) |
| B7 | **Price Distribution (Valid, Zero & Negative)** | Clustered Column Chart | **X-axis:** `pbi_ecom_price_distribution[price_band]` (sorted by `band_sort_order`) · **Y-axis:** `SUM(pbi_ecom_price_distribution[event_count])` · **Legend:** `pbi_ecom_price_distribution[price_flag]` |

---

### Page 3 — User and Session Behaviour (`pbi_dim_calendar_month` + User, Session & Temporal Tables)
*(Covers Unique Users, Valid Sessions, Session Conversion Rate, User Activity, and Hourly & Weekday Patterns)*

#### Top Slicer Bar
- **Slicer 1:** `pbi_dim_calendar_month[month_label]` (Tile Slicer — sorted by `month_sort_order`)
- **Slicer 2:** `pbi_ecom_daily_events[event_type]` (Dropdown)
- **Slicer 3:** `pbi_ecom_daily_events[day_of_week]` (Dropdown — sorted by `weekday_num`)

#### Top Row: 5 KPI Cards
1. **Unique Users (Exact):** `[Unique Users (Exact)]` (`1.64M` overall; shows exact monthly count when 1 month is selected)
2. **Unique Valid Sessions (Exact):** `[Unique Valid Sessions (Exact)]` (`4.54M` overall; excludes `4,085` `'unknown_session'` events)
3. **True Session Conversion Rate % (5-Mo):** `[True Session Conversion Rate % (5-Month Overall)]` (`3.43%`)
4. **Buying Users (5-Month):** `MAX(pbi_ecom_user_session_overall[buying_users])` (`110,518` / `[Buying User Share % (5-Month Overall)]` = `6.74%`)
5. **Avg Events & Sessions / User:** `[Avg Events per User (5-Month Overall)]` (`11.95`) · `[Avg Sessions per User (5-Month Overall)]` (`2.77`)

#### Visuals Grid: 5 Visuals (User/Session Activity, Funnel Separation & Hourly/Weekday Patterns)

| # | Visual Title | Chart Type | Exact Field Bindings |
|---|---|---|---|
| B8 | **Hourly Activity Patterns (UTC)** | Area / Line Chart | **X-axis:** `pbi_ecom_hourly_patterns[event_hour]` (Continuous `0..23`) · **Y-axis:** `SUM(pbi_ecom_hourly_patterns[event_count])` · **Legend:** `pbi_ecom_hourly_patterns[event_type]` |
| B9 | **Weekday Activity Patterns** | Clustered Column Chart | **X-axis:** `pbi_ecom_daily_events[day_of_week]` (sorted by `weekday_num`) · **Y-axis:** `[Total Events]` · **Legend:** `pbi_ecom_daily_events[event_type]` |
| B10 | **Daily User Activity & Purchase Trend** | Line Chart | **X-axis:** `pbi_ecom_daily_events[event_date]` · **Y-axis:** `[Total Events]`, `[Purchase Events]` (secondary axis or small multiples) |
| B11 | **Event-Based Funnel Ratios vs. Session Conversion** | Clustered Bar / Funnel Card | **Values:** `[View Events]` (`9.66M`), `[Cart Events]` (`5.65M`), `[Remove From Cart Events]` (`2.99M`), `[Purchase Events]` (`1.29M`) + Side Card showing `[Event Ratio Cart to View %]` (`58.54%`), `[Event Ratio Purchase to Cart %]` (`22.75%`), `[Event Ratio Purchase to View %]` (`13.32%`), explicitly labelled **"Event-Count Ratios (not session conversion)"** alongside **Session Conversion (`3.43%`)** |
| B12 | **Monthly User & Session Activity Summary** | Table Visual | From `pbi_ecom_user_session_monthly`: `event_month`, `total_events`, `unique_users`, `unique_valid_sessions`, `view`, `cart`, `remove_from_cart`, `purchase`, `cart_to_view_event_ratio_pct`, `purchase_to_view_event_ratio_pct`, `valid_purchase_revenue` |

---

## 3. Step-by-Step Instructions for Power BI Desktop

1. **Open Power BI Desktop** (Windows) → click **Blank Report**.
2. **Import All 11 CSV Files:**
   - Click **Home → Get Data → Text/CSV**.
   - Load all 11 CSV files from `<project-root>\dashboard\powerbi_data\` (for example, `E:\Website-Behaviour-Analysi\dashboard\powerbi_data\`).
   - Click **Transform Data** to verify data types in Power Query Editor:
     - Ensure `product_id`, `category_id`, `user_session`, `event_month`, `brand`, `category_code` are **Text** (especially 19-digit `category_id`!).
     - Ensure `event_date` in `pbi_ecom_daily_events` is **Date**.
     - Ensure `price_sum` and `valid_purchase_revenue` are **Fixed Decimal Number** (`$`).
     - Ensure **Use First Row as Headers** is applied on all 11 tables, then click **Close & Apply**.
3. **Configure Sort-by-Column Rules (Data View):**
   - `pbi_dim_calendar_month[month_label]` → Sort by column `month_sort_order`
   - `pbi_ecom_daily_events[day_of_week]` → Sort by column `weekday_num`
   - `pbi_ecom_hourly_patterns[day_of_week]` → Sort by column `weekday_num`
   - `pbi_ecom_price_distribution[price_band]` → Sort by column `band_sort_order`
4. **Build Relationships (Model View):**
   - Connect `pbi_dim_calendar_month[event_month]` (`1`) → `(*)` `event_month` on each of the 7 Track B tables (`pbi_ecom_daily_events`, `pbi_ecom_hourly_patterns`, `pbi_ecom_brands`, `pbi_ecom_categories`, `pbi_ecom_category_codes`, `pbi_ecom_top_products`, `pbi_ecom_price_distribution`), plus `1:1` (or `1:*` single direction) to `pbi_ecom_user_session_monthly[event_month]`.
   - Leave `pbi_website_traffic` and `pbi_ecom_user_session_overall` **unconnected** (no relationships).
5. **Add DAX Measures:**
   - Create two clean display folders/tables or add measures from `dashboard/dax_measures.dax` onto `pbi_website_traffic` (Track A) and `pbi_ecom_daily_events` (Track B).
   - Format ratio and percentage measures as **Percentage (`0.00%`)** because `DIVIDE(..., 0)` returns decimals (e.g., `0.0343` → `3.43%`).
6. **Build the 3 Report Pages:**
   - Rename Page 1 to `Website Traffic Analysis`, Page 2 to `E-commerce Analysis`, and Page 3 to `User and Session Behaviour`.
   - Place slicers, KPI cards, and visuals using the exact field bindings in Section 2 above.
7. **Verify & Save:**
   - Check that Page 1 KPI cards match `9,901` page views, `3.02` duration, `0.2848` bounce rate, `4.03` time on page, `0.9821` conversion rate.
   - Check that Page 2 & 3 cards match `19,583,742` total events, `1,639,358` unique users, `4,535,941` valid sessions, `3.43%` session conversion, `$6,348,267.70` valid purchase revenue, and `119` negative-price purchase rows (`-$3,674.64`).
   - Save as `dashboard/website_behaviour_analysis.pbix`.
