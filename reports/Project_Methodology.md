# Project Methodology

**Project:** Website Traffic and User Behaviour Analysis  

---

## 1. End-to-End 6-Phase Workflow

1. **Phase 1 — Data Discovery (`reports/dataset_analysis.md`):**
   - Verified all 6 raw CSVs in `data/Raw/`.
   - Inspected `website_wata.csv` completely (`2,000` rows) and streamed `2019-Oct.csv` (`4,102,283` rows) line-by-line to avoid memory exhaustion.
   - Established that Track A and Track B have no common key and must remain separate.

2. **Phase 2 — Data Cleaning & Validation (`src/clean_*.py`, `src/validate_cleaned.py`):**
   - **Track A:** Preserved all `2,000` records and original measurements; standardized column names; added `visitor_type`, `is_conversion_rate_one`, `is_zero_page_views`, and `is_time_inconsistent` (review flag only); saved summary to `reports/website_wata_cleaning_summary.json`.
   - **Track B:** Streamed all 5 monthly CSVs in `100,000`-row chunks (`210` chunks); investigated duplicates before removing `1,109,098` exact full-row duplicates via 128-bit `blake2b` digests; preserved negative prices (`price_flag = 'negative'`); imputed `'unknown'`/`'unknown_session'` for missing text attributes; derived `event_date`, `event_month`, `event_hour`, and `day_of_week`.
   - Validated `0` remaining missing cells and `0` type errors across all cleaned outputs.

3. **Phase 3 — Oracle SQL Modeling (`sql/01`–`04*.sql`):**
   - Created Oracle 11g–23c compatible DDL for `WEBSITE_TRAFFIC_METRICS` and `ECOMMERCE_EVENTS`.
   - Documented GUI Import and `SQL*Loader` (conventional path `OPTIONS (ERRORS=100)` compatible with `CHECK` constraints, plus optional `DIRECT=TRUE` note, separate `skip=1` runs per monthly CSV, duplicate-load warnings).
   - Wrote `9` Track A queries and `16` Track B queries distinguishing event funnel ratios from true session conversion, handling `NULL`s in `brand`/`category_code`/`user_session`, and isolating negative prices as values requiring investigation.
   - Statically validated syntax and schema alignment (ad-hoc static check + in-memory parser dry-run).

4. **Phase 4 — Python EDA (`src/phase4_analysis.py`, `notebooks/phase4_exploratory_analysis.ipynb`):**
   - Tested Track A and a 1-chunk Track B smoke test before full execution.
   - Processed `19,583,742` Track B rows in `250,000`-row Pandas chunks backed by SQLite (`user_agg`, `session_agg`) for exact user and session conversion metrics.
   - Separated original `NULL` counts from `'unknown'` labels and generated `9` dynamic charts in `dashboard/eda_charts/` plus `reports/phase4_eda_results.json`.

5. **Phase 5 — Power BI Preparation (`src/phase5_prepare_powerbi_data.py`, `dashboard/`):**
   - Exported `11` Star Schema CSVs (`7,085` rows) using independent row counting (`one`), explicit `NaN` price bands (`Missing Price`), explicit `NULL` `category_id` handling, unit-neutral `duration_bucket`s, and product metadata conflict flags (`metadata_conflict_flag`).
   - Created `40` DAX measures (`dashboard/dax_measures.dax`), `dashboard/data_model.md`, and `dashboard/powerbi_layout_and_guide.md`.
   - Passed `17/17` automated reconciliation checks and `94/94` DAX/visual field reference checks (`48` DAX + `46` visual).

6. **Phase 6 — Final Reporting & Audit (`reports/Final_Project_Report.md`, `reports/Final_Project_Audit.md`):**
   - Compiled academic report, technical docs, presentation outline, 25 viva Q&As, and an honest audit of completed vs. environment-pending items.
