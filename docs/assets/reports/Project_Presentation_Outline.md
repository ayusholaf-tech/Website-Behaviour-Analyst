# Project Presentation Outline (B.Tech Viva / Seminar)

**Project Title:** Website Traffic and User Behaviour Analysis  
**Recommended Duration:** 10–12 Minutes (12 Slides)

---

## Slide 1: Title Slide
- **Title:** Website Traffic and User Behaviour Analysis
- **Technologies:** Python (Pandas, NumPy, Matplotlib, Seaborn, SQLite), Oracle SQL, Power BI
- **Track Structure:** Track A (Website Traffic) & Track B (E-Commerce Clickstream)

## Slide 2: Introduction & Motivation
- Importance of measuring both acquisition-channel engagement and in-store shopping funnels.
- Real-world challenge: handling multi-gigabyte event logs (`~2.43 GB`) alongside smaller marketing channel tables without exceeding laptop memory.

## Slide 3: Problem Statement
- Raw logs contain duplicate telemetry bursts, missing catalog attributes (`98.25%` missing `category_code` across 5 months, `42.20%` missing `brand`), negative prices, and unverified duration units.
- Unrelated datasets cannot be merged without a valid key; event ratios must not be confused with true session conversion rates.

## Slide 4: Project Objectives
- Inspect and clean all raw datasets safely (zero modification to raw CSVs).
- Design Oracle SQL schemas, bulk-load scripts (`SQL*Loader`), and analytical queries.
- Perform memory-safe Python EDA with visualizations.
- Build a compact, validated Power BI Star Schema and DAX layer.

## Slide 5: Tools & Technologies
- **Python 3.11:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `sqlite3`, `nbconvert`.
- **Oracle SQL:** DDL (`TIMESTAMP`, `VARCHAR2`, `NUMBER`), `SQL*Loader`, `ROWNUM` Top-N queries.
- **Microsoft Power BI:** 11 Star Schema CSVs (`7,085` rows), `40` DAX measures, 3-page layout.

## Slide 6: Dataset Overview (Two Separate Tracks)
- **Track A (`website_wata.csv`):** `2,000` rows × `7` raw (`11` cleaned) columns; traffic sources (`Organic`, `Paid`, `Referral`, `Social`, `Direct`), bounce rate, duration, conversion rate.
- **Track B (`2019-Oct.csv` – `2020-Feb.csv`):** `20,692,840` raw rows → `19,583,742` cleaned rows × `14` columns (`view`, `cart`, `remove_from_cart`, `purchase`).
- **Why Separate?** No common ID (`user_id`/`user_session`) or shared timestamp column.

## Slide 7: System Architecture & Methodology
- Show the 6-layer pipeline: Raw CSVs → Chunked Python Cleaning (`100k` chunks, 128-bit `blake2b` deduplication) → Processed CSVs → Oracle SQL + Python EDA (`250k` chunks + disk-backed SQLite) → Power BI Star Schema CSVs (`7,085` rows).

## Slide 8: Data Cleaning & Quality Findings
- **Track A:** `0` duplicates removed, `2,000` rows preserved; flagged `88.65%` `conversion_rate = 1.0`, `64.75%` `time_on_page > session_duration` (review flag only), and `0.70%` `page_views = 0`.
- **Track B:** Removed `1,109,098` exact duplicates (`86.57%` `remove_from_cart`, `13.21%` `cart` same-second bursts in Oct); imputed `'unknown'` / `'unknown_session'` for missing text; preserved `124` negative-price rows (`119` on `purchase`) with `price_flag = 'negative'`.

## Slide 9: Key Findings — Track A (Website Traffic)
- Show `track_a_traffic_source_metrics.png` and `track_a_distributions_and_conversion.png`.
- `Organic` drives `39.30%` of visits; `Referral` has the lowest bounce rate (`0.2663`) and highest average conversion (`0.9877`).
- Returning visitors (`85.90%`) vs. New (`14.10%`); `CR = 1.0` group has ~`2.8×` higher average session duration (`3.26` vs. `1.17`).

## Slide 10: Key Findings — Track B (E-Commerce Behaviour)
- Show `track_b_event_distribution_and_monthly.png`, `track_b_hourly_and_weekday.png`, and `track_b_funnel_and_session_conversion.png`.
- `19.58M` events across `1,639,358` unique users and `4,535,941` valid sessions → **`3.43%` true session conversion rate** (distinct from `13.32%` `purchase/view` event ratio).
- Peak month: `2019-11` (`4.39M` events, `$1.53M` valid revenue); Peak day: `2019-11-22`; Peak hour: `19:00 UTC`; Peak weekday: `Thursday`.
- Top brand: `runail` (`$343.3K`); `'unknown'` brand = `42.20%` of events; `category_code` `'unknown'` = `98.25%`.

## Slide 11: Power BI Dashboard Design
- 3-page layout: Page 1 (Website Traffic Analysis), Page 2 (E-commerce Analysis: Event Distribution, Monthly Trends, Products, Brands, Categories & Price), Page 3 (User and Session Behaviour: Unique Users, Valid Sessions, Session Conversion, User Activity, Hourly & Weekday Patterns).
- Highlight how `7,085` pre-aggregated rows replace `19.58M` raw rows while reconciling `100%`, and how `HASONEVALUE` DAX prevents double-counting monthly unique users.

## Slide 12: Limitations, Conclusion & Future Scope
- Limitations: unverified Track A duration units, `98.25%` missing `category_code`, no `quantity` column, uninvestigated `124` negative-price rows, Oracle SQL & `.pbix` pending live execution/Desktop assembly.
- Future scope: live Oracle run, Power BI Service publishing, catalog backfill, and market-basket analysis.
