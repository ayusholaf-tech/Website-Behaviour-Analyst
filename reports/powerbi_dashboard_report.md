# Phase 5: Power BI Dashboard & Data Model Report

**Project Title:** Website Traffic and User Behaviour Analysis  
**Tools:** Python (`src/phase5_prepare_powerbi_data.py`), Power BI Desktop (DAX & Star Schema)  
**Deliverables Folder:** `dashboard/`  
**Power BI Data Folder:** `dashboard/powerbi_data/` (`11` CSV files, `7,085` total rows, `0` nulls)

> [!IMPORTANT]
> **Power BI `.pbix` Status:** A binary `.pbix` workbook must be assembled inside the Windows Power BI Desktop GUI and cannot be executed or tested natively from Python CLI. Accordingly, no `.pbix` file is claimed to exist; instead, all Power BI-ready datasets, validated DAX measures (`dashboard/dax_measures.dax`), data model specs (`dashboard/data_model.md`), and step-by-step build instructions (`dashboard/powerbi_layout_and_guide.md`) have been created and reconciled 100% against Phase 4 results.

---

## 1. Phase 1–4 Pre-Check Verification

Before creating any Phase 5 files, all upstream deliverables were verified:
- `reports/phase4_eda_results.json`: `is_partial_test = false`, `row_count_matches_phase2 = true` (`2,000` Track A rows), `total_matches_phase2 = true` (`19,583,742` Track B events across all 5 monthly cleaned CSVs).
- `dashboard/eda_charts/`: All `9` Phase 4 visualization PNGs present.
- `data/Raw/` and `data/Processed/`: All original raw and Phase 2 cleaned CSVs verified completely unchanged.

---

## 2. Dashboard Architecture & Track Separation

| Dashboard Section | Power BI Page(s) | Source Table(s) | Relationship Scope |
|---|---|---|---|
| **Dashboard A: Website Traffic Analysis** | Page 1: `Website Traffic Analysis` | `pbi_website_traffic.csv` (`2,000` rows) | Standalone (no links to Track B) |
| **Dashboard B: E-Commerce & User Behaviour** | Page 2: `E-commerce Analysis`<br>Page 3: `User and Session Behaviour` | `pbi_dim_calendar_month.csv` + `9` `pbi_ecom_*.csv` tables (`5,085` rows total) | Star Schema linked via `event_month` (`pbi_ecom_user_session_overall` kept standalone for 5-month exact totals) |

---

## 3. Summary of Generated Power BI Deliverables

1. **Data Preparation Script:** `src/phase5_prepare_powerbi_data.py`
2. **Power BI-Ready CSVs (`dashboard/powerbi_data/`):**
   - `pbi_website_traffic.csv` (`2,000` rows × `16` cols)
   - `pbi_dim_calendar_month.csv` (`5` rows × `5` cols)
   - `pbi_ecom_daily_events.csv` (`1,084` rows × `8` cols)
   - `pbi_ecom_hourly_patterns.csv` (`3,360` rows × `6` cols)
   - `pbi_ecom_brands.csv` (`135` rows × `9` cols)
   - [pbi_ecom_categories.csv](file:///e:/Website-Behaviour-Analysi/dashboard/powerbi_data/pbi_ecom_categories.csv) (`130` rows × `10` cols)
   - `pbi_ecom_category_codes.csv` (`59` rows × `7` cols)
   - `pbi_ecom_top_products.csv` (`202` rows × `15` cols — includes `metadata_conflict_flag` and `metadata_conflict_details`)
   - `pbi_ecom_price_distribution.csv` (`104` rows × `7` cols)
   - `pbi_ecom_user_session_monthly.csv` (`5` rows × `15` cols)
   - `pbi_ecom_user_session_overall.csv` (`1` row × `13` cols)
3. **DAX Measures File:** `dashboard/dax_measures.dax` (`40` measures across Track A and Track B, using `DIVIDE(..., 0)` and `HASONEVALUE` for exact deduplicated user/session counts).
4. **Data Model Documentation:** `dashboard/data_model.md`
5. **Layout Plan, Visual Field Map & Desktop Guide:** `dashboard/powerbi_layout_and_guide.md`
6. **Manifest & Validation Log:** `reports/powerbi_data_manifest.json`

---

## 4. Expected Dashboard KPIs & Key Findings (Verified Against Phase 4)

### 4.1 Dashboard A — Website Traffic Analysis (`2,000` visits)
- **KPI Cards:** Total Page Views = **`9,901`** | Avg Session Duration = **`3.0220`** | Avg Bounce Rate = **`0.2848`** (`28.48%`) | Avg Time on Page = **`4.0274`** | Avg Conversion Rate = **`0.9821`** (`98.21%`).
- **Traffic Sources:** `Organic` (`786` / `39.30%`), `Paid` (`428` / `21.40%`), `Referral` (`301` / `15.05%`), `Social` (`269` / `13.45%`), `Direct` (`216` / `10.80%`).
- **New vs. Returning Visitors:** Returning (`1,718` / `85.90%`, avg CR `0.9844`) vs. New (`282` / `14.10%`, avg CR `0.9675`).
- **Data Quality Indicators:** `is_conversion_rate_one` (`1,773` / `88.65%`), `is_time_inconsistent` review flag (`1,295` / `64.75%` — kept as review flag only pending unit/definition verification), and `is_zero_page_views` (`14` / `0.70%`).

### 4.2 Dashboard B — E-Commerce User Behaviour (`19,583,742` events)
- **KPI Cards:** Total Events = **`19,583,742`** | Exact Unique Users = **`1,639,358`** (`110,518` buying users = `6.74%`) | Exact Valid Sessions = **`4,535,941`** (excluding `4,085` `'unknown_session'` events) | True Session Conversion Rate = **`3.43%`** | Valid Purchase Revenue = **`$6,348,267.70`**.
- **Event Distribution & Funnel Separation:** `view` (`9,656,790`), `cart` (`5,652,991`), `remove_from_cart` (`2,987,859`), `purchase` (`1,286,102`). Event-count ratios (`cart/view = 58.54%`, `purchase/cart = 22.75%`, `purchase/view = 13.32%`) are explicitly labelled as **event ratios**, separate from the **3.43% session-level conversion rate**.
- **Temporal Peaks:** Peak month **`2019-11`** (`4,389,144` events, `$1,530,831.06` valid revenue), peak day **`2019-11-22`** (`255,966` events, `22,779` purchases), peak hour **`19:00 UTC`** (`1,287,480` events), peak weekday **`Thursday`** (`2,972,446` events).
- **Products, Brands, Categories & Metadata Audit:** Top product by purchases is `5809910` (`7,549` purchases, `$39,202.47`); top named brand by valid revenue is `runail` (`$343,306.15`). Missing vs. `'unknown'` values are separated (`0` actual `NULL`s in the cleaned CSVs vs. `8,265,149` `'unknown'` brand rows and `19,240,810` `'unknown'` `category_code` rows from Phase 2). Product metadata audit found `13,552` of `54,571` products globally (and `23` of `41` top products) have mixed `'unknown'` vs. named brand records across events, surfaced explicitly via `metadata_conflict_flag`.
- **Price & Negative-Price Transparency:** All `19,583,742` events are categorized across 6 ordered price bands (`valid`, `zero`, `negative`). The `119` negative-price `purchase` rows (`-$3,674.64` sum) are isolated as values requiring investigation rather than silently removed or zeroed.

---

## 5. Step 6 Validation Results

Automated validation (`validate_powerbi_exports()` in `src/phase5_prepare_powerbi_data.py` plus ad-hoc Phase 5 verification checks) confirmed:
- **Zero Nulls:** `0` missing/null cells across all 11 Power BI CSV files.
- **100% Event & Revenue Reconciliation:** Daily, hourly, price-band, brand, `category_id`, and `category_code` tables each sum to **`19,583,742`** events; `pbi_ecom_daily_events` reconciles to **`$6,348,267.70`** valid purchase revenue and **`-$3,674.64`** negative purchase sum.
- **DAX & Visual Field Integrity:** `48` `Table[Column]` references in `dashboard/dax_measures.dax` and `46` `Table[Column]` references in `dashboard/powerbi_layout_and_guide.md` (`94` total) verified against actual CSV headers (`100%` valid).
- **Track Separation:** `pbi_website_traffic` has zero keys or links to any `pbi_ecom_*` table.

---

*Phase 5 complete.*
