# Known Issues, Limitations & Open Items

**Project:** Website Traffic and User Behaviour Analysis  
**Last Audited:** December 13, 2026  

---

## 1. Environment & Execution Gaps (`NOT TESTED` / `NOT AVAILABLE`)

1. **Oracle SQL Scripts Not Executed on a Live Oracle Server (`NOT TESTED`):**
   - `sql/01_create_tables.sql` through `sql/04_ecommerce_analysis.sql` passed static validation and an in-memory SQL dry-run, but no Oracle client (`sqlplus`, `sqlldr`) or database instance exists in this environment.
   - *SQL\*Loader Note:* `load_ecom.ctl` in `sql/02_load_instructions.sql` defaults to conventional path `OPTIONS (ERRORS=100)` so it runs cleanly with active `CHECK` constraints (`chk_ecom_event_hour`, `chk_ecom_event_type`, `chk_ecom_price_flag`). Optionally enable `DIRECT=TRUE` only if those constraints are disabled during load and re-enabled afterward.
2. **Binary `.pbix` File Not Created (`NOT AVAILABLE`):**
   - `dashboard/website_behaviour_analysis.pbix` does not exist because `.pbix` files must be built and saved interactively inside the Windows Power BI Desktop GUI (although `PBIDesktop.exe` `v2.157.1354.0` is installed, Power BI Desktop provides no headless/CLI automation to build a `.pbix` from CSVs and DAX). DAX evaluation and visual rendering inside Power BI Desktop remain **NOT TESTED**.
3. **Ad-Hoc Validation Scripts Referenced in Earlier Reports (`NOT AVAILABLE`):**
   - Earlier Phase 3/5/6 docs mentioned session validation helpers (`validate_sql.py`, `validate_phase5_all.py`) that were run ad-hoc and not saved inside `src/`. All persistent validation logic resides in `src/validate_cleaned.py` and `validate_powerbi_exports()` in `src/phase5_prepare_powerbi_data.py`, and all checks were independently re-verified during this final audit.

---

## 2. Code Portability & Currency Caveats

4. **Resolved — Portable Relative Paths in `src/*.py`:**
   - All `5` scripts in `src/` were updated to resolve `BASE_DIR = Path(__file__).resolve().parent.parent`, and `clean_ecommerce.py` / `validate_cleaned.py` now save their JSON summaries inside `reports/` (`reports/ecommerce_cleaning_summary.json` and `reports/validation_results.json`) rather than an external scratch directory.
   - Note: `sql/02_load_instructions.sql` still shows `E:\Website-Behaviour-Analysi\data\Processed\...` as an example Windows path; update that path if loading into Oracle from a different folder.
5. **Notebook Execution Timestamp Precedes `src/phase4_analysis.py` Refactor:**
   - `notebooks/phase4_exploratory_analysis.ipynb` ran cleanly at `18:55` (cell outputs match `19,583,742` events, `1,639,358` unique users, `4,535,941` valid sessions, and `3.43%` session conversion), prior to the `20:08` refactor of `src/phase4_analysis.py` for disk-backed SQLite and `phase4_eda_results.json`.

---

## 3. SQL & Power BI Analytical Caveats

6. **Resolved — Oracle Query 7 & 9A `'unknown'` Sorting Fix:**
   - Updated `sql/04_ecommerce_analysis.sql` (Query 7 and Query 9A) to use `COALESCE(MAX(CASE WHEN ... IS NOT NULL AND ... <> 'unknown' THEN ... END), 'unknown')` so named brands (`'grattol'`, `'runail'`, etc.) and populated `category_code` values are preferred over `'unknown'` when products have mixed metadata.
7. **Power BI Page 2 Slicer Isolation:**
   - On Page 2 (`E-commerce Analysis`) of `dashboard/powerbi_layout_and_guide.md`, `pbi_ecom_brands[brand_status]` filters only Visual B5 (`pbi_ecom_brands`) and `pbi_ecom_price_distribution[price_flag]` filters only Visual B7 (`pbi_ecom_price_distribution`), because Track B fact tables connect through `pbi_dim_calendar_month[event_month]` rather than a shared product/brand bridge.
8. **Power BI Percentage Formatting & Multi-Month Slicer Behaviour:**
   - Ratio measures using `DIVIDE(..., 0)` return decimals (`0.0343`) and must be formatted as **Percentage (`0.00%`)** in Power BI Desktop.
   - `Unique Users (Exact)` and `Unique Valid Sessions (Exact)` in `dashboard/dax_measures.dax` intentionally return `BLANK()` when `2`–`4` months are selected in `pbi_dim_calendar_month` (verified via `ISFILTERED(pbi_dim_calendar_month)`) to prevent non-additive double-counting.

---

## 4. Dataset & Analytical Limitations

9. **No Common Key Between Track A and Track B:** `website_wata.csv` and the 5-month e-commerce logs share no IDs or timestamps and cannot be joined.
10. **Track A Unverified Units & High `1.0` Concentration:** `1,295/2,000` rows (`64.75%`) have `time_on_page > session_duration` (`is_time_inconsistent` review flag only); `1,773/2,000` (`88.65%`) have `conversion_rate = 1.0` (`is_conversion_rate_one`); `14` rows (`0.70%`) have `page_views = 0`.
11. **Track B High Missingness (`'unknown'`):** `category_code` is `'unknown'` on `98.25%` (`19,240,810`) of cleaned rows and `brand` on `42.20%` (`8,265,149`) of cleaned rows; `4,085` rows have `user_session = 'unknown_session'`.
12. **Product Metadata Conflicts:** `13,552` of `54,571` products globally (`23` of `41` top products) appear with mixed `'unknown'` and named brand labels across events.
13. **Negative Prices Require Business Investigation:** `124` cleaned rows (`119` on `purchase` totaling `-$3,674.64`, min `-79.37`) have negative prices (`price_flag = 'negative'`).
14. **No `quantity` Column & UTC-Only Timestamps:** Same-second exact deduplication (`1,109,098` rows removed) prevents telemetry bursts from inflating counts, with the trade-off that same-second multi-unit actions collapse to one row. All timestamps are UTC without store-local timezone metadata.
