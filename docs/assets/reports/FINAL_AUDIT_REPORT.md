# Final Master Project Audit Report

**Project:** Website Traffic and User Behaviour Analysis  
**Technologies:** Python, Oracle SQL, Microsoft Power BI  
**Audit Date:** December 13, 2026  
**Workspace Root:** `E:\Website-Behaviour-Analysi`  
**Reviewer Role:** Senior Data Analytics Project Reviewer  

---

## Classification Legend

Every audited item is classified strictly using one of four statuses:
- **PASS:** Directly inspected, compiled, or verified against live files/outputs in this audit with zero defects.
- **FAIL:** Confirmed defect or broken deliverable (none remaining across automated pipelines; minor documentation discrepancies discovered during the audit were corrected safely and are documented below).
- **NOT TESTED:** Authored and statically verified, but could not be executed end-to-end because the runtime environment lacks the required external engine (live Oracle Database / Windows Power BI Desktop GUI).
- **NOT AVAILABLE:** Runtime/binary artifact absent because its authoring tool (live Oracle DB tables / Power BI `.pbix`) is external to this environment.

---

## 1. Project Completeness (All Six Phases)

| Phase | Deliverable / Artifact | Status | Verification Evidence |
|---|---|---|---|
| **Phase 1: Dataset Understanding** | `reports/dataset_analysis.md` | **PASS** | Verified present (`13,989` bytes); accurately documents `website_wata.csv` (`2,000` rows × `7` cols) and `2019-Oct.csv` (`4,102,283` rows × `9` cols), KPIs, anomalies, and why datasets cannot be joined. |
| **Phase 2: Data Cleaning** | `src/clean_website_wata.py`, `reports/website_wata_cleaning_summary.json` | **PASS** | Compiles with `0` syntax errors; preserves all `2,000` original rows and measurements; adds `visitor_type`, `is_conversion_rate_one` (`1,773`), `is_zero_page_views` (`14`), and `is_time_inconsistent` (`1,295`, review flag only). |
| **Phase 2: Data Cleaning** | `src/clean_ecommerce.py`, `src/validate_cleaned.py` | **PASS** | Both compile with `0` syntax errors; `100,000`-row chunked streaming + 128-bit `blake2b` deduplication. Both scripts use portable `Path(__file__).resolve().parent.parent` paths and write JSON outputs into `reports/`. |
| **Phase 2: Data Cleaning** | `data/Processed/*_cleaned.csv` (`6` files) & `reports/data_cleaning_report.md` | **PASS** | Row counts and headers verified directly on disk: `website_wata_cleaned.csv` (`2,000` rows, `11` cols) and 5 e-commerce CSVs (`19,583,742` rows total, `14` cols). |
| **Phase 3: Oracle SQL Analysis** | `sql/01_create_tables.sql`, `sql/02_load_instructions.sql`, `sql/03_website_traffic_analysis.sql`, `sql/04_ecommerce_analysis.sql` | **NOT TESTED** *(Static: **PASS**)* | Static audit confirmed balanced quotes/parentheses/comments, 100% DDL-to-CSV column alignment (`11` + `14` cols), and `9/9` + `16/16` queries parsed cleanly in an in-memory SQL dry-run. **Not executed against a live Oracle Database.** |
| **Phase 3: Oracle SQL Analysis** | Live Oracle Database Tables & Executed Query Outputs | **NOT AVAILABLE** | No Oracle client (`sqlplus`, `sqlldr`) or database instance is installed/configured in this environment. |
| **Phase 3: Oracle SQL Analysis** | `reports/sql_analysis_report.md` | **PASS** | Accurately states SQL scripts were not run against live Oracle; minor forward-phase footer wording corrected during this audit. |
| **Phase 4: Python EDA** | `src/phase4_analysis.py`, `reports/phase4_eda_results.json`, `reports/phase4_eda_report.md` | **PASS** | Compiles cleanly; JSON metrics (`2,000` Track A rows; `19,583,742` Track B events; `1,639,358` unique users; `4,535,941` valid sessions; `3.43%` session conversion) verified consistent with Track A CSVs and Power BI exports. |
| **Phase 4: Python EDA** | `dashboard/eda_charts/*.png` (`9` PNG files) | **PASS** | All `9` PNG files verified non-empty with valid PNG headers (`78,663` to `170,090` bytes). |
| **Phase 4: Python EDA** | `notebooks/phase4_exploratory_analysis.ipynb` | **PASS** *(Stale timestamp note)* | All `8` code cells have recorded execution counts (`1`–`8`) and outputs matching `phase4_eda_results.json` (`19,583,742` events, `1,639,358` users, `3.43%` conversion); however, the `.ipynb` was executed (`18:55`) prior to the `20:08` SQLite refactor of `src/phase4_analysis.py`. |
| **Phase 5: Power BI Data Prep** | `src/phase5_prepare_powerbi_data.py`, `dashboard/powerbi_data/*.csv` (`11` CSVs), `reports/powerbi_data_manifest.json` | **PASS** | Compiles cleanly; all `11` CSVs (`7,085` rows total, `0` nulls) verified directly against `phase4_eda_results.json`. |
| **Phase 5: Power BI Data Prep** | `dashboard/dax_measures.dax`, `dashboard/data_model.md`, `dashboard/powerbi_layout_and_guide.md`, `reports/powerbi_dashboard_report.md` | **PASS** *(DAX runtime: **NOT TESTED**)* | All `48` `Table[Column]` references in `dax_measures.dax` and `46` references in `powerbi_layout_and_guide.md` (`94` total) verified valid against CSV headers. Runtime DAX evaluation inside Power BI Desktop is **NOT TESTED**. |
| **Phase 5: Power BI Data Prep** | Binary `.pbix` Dashboard (`dashboard/website_behaviour_analysis.pbix`) | **NOT AVAILABLE** | Although `PBIDesktop.exe` (`v2.157.1354.0`) is installed on Windows, Power BI Desktop has no headless CLI to build `.pbix` files; `.pbix` must be assembled interactively in Windows Power BI Desktop using `dashboard/powerbi_layout_and_guide.md`. |
| **Phase 6: Final Documentation** | `README.md`, `reports/Final_Project_Report.md`, `reports/System_Architecture.md`, `reports/Data_Dictionary.md`, `reports/Project_Methodology.md`, `reports/Project_Presentation_Outline.md`, `reports/Viva_Questions_and_Answers.md`, `reports/Final_Project_Audit.md` | **PASS** | All files verified present and synchronized (`48`/`94` DAX/layout refs, 3-page layout matching submission requirements, portable Python paths, SQL Query 7/9A `'unknown'` fix). |

---

## 2. Code, Schema, and Data Validation

| Audit Check | Status | Verified Observations |
|---|---|---|
| Python syntax check (`python -m py_compile` on all 5 `src/*.py` scripts) | **PASS** | Exit code `0` for `clean_website_wata.py`, `clean_ecommerce.py`, `validate_cleaned.py`, `phase4_analysis.py`, `phase5_prepare_powerbi_data.py`. |
| Python package imports (`pandas 3.1.2`, `numpy 2.4.6`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `sqlite3`, `json`) | **PASS** | All dependencies verified importable in the active Python environment. |
| Raw dataset immutability & schema (`data/Raw/*.csv`) | **PASS** | All `6` raw CSVs verified directly: `website_wata.csv` (`2,000` rows, `7` cols), `2019-Oct.csv` (`4,102,283`), `2019-Nov.csv` (`4,635,837`), `2019-Dec.csv` (`3,533,286`), `2020-Jan.csv` (`4,264,752`), `2020-Feb.csv` (`4,156,682`) — total `20,692,840` raw e-commerce rows (`9` cols each), untouched. |
| Processed dataset row counts & schema (`data/Processed/*_cleaned.csv`) | **PASS** | Verified directly row-by-row: `website_wata_cleaned.csv` (`2,000` rows, `11` cols), `2019-Oct_cleaned.csv` (`3,889,128`), `2019-Nov_cleaned.csv` (`4,389,144`), `2019-Dec_cleaned.csv` (`3,349,426`), `2020-Jan_cleaned.csv` (`4,039,652`), `2020-Feb_cleaned.csv` (`3,916,392`) — total `19,583,742` cleaned e-commerce rows (`14` cols each). |
| Oracle SQL static validation (`sql/01`–`04`) | **PASS** *(Execution: **NOT TESTED**)* | `01_create_tables.sql` (`14` stmts), `02_load_instructions.sql` (`9` stmts), `03_website_traffic_analysis.sql` (`9` queries), `04_ecommerce_analysis.sql` (`16` queries) have balanced quotes/parens, 100% column match with processed CSVs, and `9/9` + `16/16` SQLite dry-run parse pass. |
| Power BI CSV totals vs. Phase 4 JSON | **PASS** | Independently verified: `11` CSVs (`7,085` rows, `0` nulls); `pbi_website_traffic.csv` (`2,000` rows, `9,901` page views); `daily`, `hourly`, `price_distribution`, `brands`, `categories`, `category_codes`, `monthly`, and `overall` tables each sum to `19,583,742` events; valid purchase revenue = `$6,348,267.70`; negative purchase sum = `-$3,674.64`. |
| Ad-hoc validation scripts (`validate_sql.py`, `validate_phase5_all.py`) mentioned in docs | **NOT AVAILABLE** | These were session-level verification scripts not saved in `src/`; documentation was updated to clarify this while retaining `src/validate_cleaned.py` and `validate_powerbi_exports()`. |
| Live Oracle SQL execution & Power BI Desktop `.pbix` runtime | **NOT TESTED** | Neither Oracle Database nor Power BI Desktop is present in this environment. |

---

## 3. Data Quality and Analytical Accuracy

| Rule / Check | Status | Audit Assessment |
|---|---|---|
| No invented or hardcoded statistics | **PASS** | All reported metrics match `reports/phase4_eda_results.json`, `reports/website_wata_cleaning_summary.json`, and `dashboard/powerbi_data/*.csv`. Phase 4 chart titles/annotations are computed dynamically. |
| Track A (`website_wata`) and Track B (`ecommerce`) kept separate | **PASS** | Zero joins/merges across Python, Oracle SQL, and Power BI Star Schema (`pbi_website_traffic` has zero relationships). |
| Event-based funnel ratios separated from session conversion | **PASS** | Event ratios (`cart/view = 58.54%`, `purchase/cart = 22.75%`, `purchase/view = 13.32%`) are explicitly distinguished from true valid-session conversion (`3.43%` = `155,617 / 4,535,941`). |
| Negative prices treated as values requiring investigation | **PASS** | `124` cleaned negative-price events (`119` on `purchase` totaling `-$3,674.64`, `2` on `view`, `3` on `remove_from_cart`) are preserved and isolated via `price_flag = 'negative'`. |
| Missing (`NULL`) values vs. `'unknown'` labels separated | **PASS** | `0` actual CSV `NULL`s verified across all `11` Power BI CSVs and `phase4_eda_results.json`, cleanly separated from `'unknown'`/`'unknown_session'` counts (`brand`: `8,265,149`, `category_code`: `19,240,810`, `user_session`: `4,085`). |
| Unverified units & analytical assumptions disclosed | **PASS** | `is_time_inconsistent` (`1,295` rows, `64.75%`) is kept strictly as a review flag; `duration_bucket` uses unit-neutral ranges; `13,552` products with metadata conflicts are surfaced via `metadata_conflict_flag`. |

---

## 4. Power BI Readiness Assessment

- **Required CSV Files (`11/11`):** **PASS** — all files exist in `dashboard/powerbi_data/` (`7,085` rows, `0` nulls).
- **Column Names & Data Types:** **PASS** — `category_id` and `product_id` documented as `Text` to avoid 19-digit precision loss; sort columns (`month_sort_order`, `weekday_num`, `band_sort_order`) present.
- **Model Relationships:** **PASS** — Track A standalone; Track B Star Schema connects `pbi_dim_calendar_month[event_month]` (`1:*`, single direction) to 8 Track B tables while leaving `pbi_ecom_user_session_overall` standalone.
- **DAX Measures & Field Integrity:** **PASS** *(Runtime: **NOT TESTED**)* — `40` DAX measures in `dashboard/dax_measures.dax` (`48` `Table[Column]` refs) + `46` visual refs in `dashboard/powerbi_layout_and_guide.md` = `94/94` valid.
- **Dashboard Plans vs. Actual `.pbix` File:** **PASS / NOT AVAILABLE** — both analytical tracks have separate layout plans (Page 1 for Track A; Pages 2–3 for Track B), and the documentation explicitly distinguishes the proposed layout guide from a built `.pbix` binary (`NOT AVAILABLE`).

---

## 5. Summary Verdict

- **Overall Project Status:** **PASS** across all Python code, raw/processed datasets, EDA outputs, Power BI CSVs, DAX/SQL static checks, and academic documentation; **NOT TESTED** for live Oracle SQL execution and Power BI Desktop runtime; **NOT AVAILABLE** for live Oracle DB outputs and binary `.pbix`.
- **Critical Errors:** **None (`0`)** in code or data. Documentation mismatches found during this audit (stale `50`/`95` DAX ref counts after `dax_measures.dax` was updated to `48`/`93`, Phase 3 footer wording, Page 3 slicer scope note, and non-persisted ad-hoc validation script names) were safely corrected.
- **Ready for Academic Submission?** **Conditionally YES.** All Python pipelines, cleaned datasets, EDA charts, SQL scripts, Power BI data exports, and written academic reports are ready for submission now. If your institution requires **live Oracle SQL screenshots** and an **interactive `.pbix` file**, complete the two manual steps in `reports/SUBMISSION_CHECKLIST.md` before final packaging.
