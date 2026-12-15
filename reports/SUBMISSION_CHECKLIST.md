# B.Tech Project Submission Checklist

**Project:** Website Traffic and User Behaviour Analysis  
**Last Audited:** December 13, 2026  

---

## Part A: Verified & Submission-Ready (`PASS`)

- [x] **Raw Datasets Unmodified (`data/Raw/`):** All `6` original CSV files intact (`website_wata.csv` `2,000` rows + `2019-Oct.csv`..`2020-Feb.csv` `20,692,840` rows).
- [x] **Processed Datasets Validated (`data/Processed/`):** `website_wata_cleaned.csv` (`2,000` rows, `11` cols) and `5` e-commerce CSVs (`19,583,742` rows, `14` cols; `0` missing cells, `0` type errors).
- [x] **Python Scripts Compiled & Verified (`src/`):** All `5` scripts (`clean_website_wata.py`, `clean_ecommerce.py`, `validate_cleaned.py`, `phase4_analysis.py`, `phase5_prepare_powerbi_data.py`) pass `py_compile` with `0` syntax errors.
- [x] **Phase 4 EDA Outputs (`reports/phase4_eda_results.json`, `dashboard/eda_charts/`):** `9` dynamic PNG charts and exact SQLite user/session metrics (`1,639,358` unique users, `4,535,941` valid sessions, `3.43%` session conversion rate) verified.
- [x] **Power BI Star Schema CSVs (`dashboard/powerbi_data/`):** All `11` CSV files (`7,085` rows total, `0` nulls) reconcile 100% with Phase 4 totals (`19,583,742` events, `$6,348,267.70` valid purchase revenue, `-$3,674.64` negative purchase sum).
- [x] **DAX & Dashboard Blueprints (`dashboard/`):** `dax_measures.dax` (`40` measures, `48` `Table[Column]` refs verified), `data_model.md`, and `powerbi_layout_and_guide.md` (`46` `Table[Column]` refs verified) — `94/94` references valid.
- [x] **Oracle SQL Scripts (`sql/`):** All `4` SQL scripts statically verified (`14` DDL statements, `9` load/index/check statements, `9` Track A queries, `16` Track B queries; 100% column match).
- [x] **Academic & Audit Documentation (`README.md`, `reports/`):** `Final_Project_Report.md`, `System_Architecture.md`, `Data_Dictionary.md`, `Project_Methodology.md`, `Project_Presentation_Outline.md`, `Viva_Questions_and_Answers.md`, `Final_Project_Audit.md`, `FINAL_AUDIT_REPORT.md`, `SUBMISSION_CHECKLIST.md`, `KNOWN_ISSUES.md`.

---

## Part B: Manual Actions Needed If Required by Evaluator (`NOT TESTED` / `NOT AVAILABLE`)

- [ ] **1. Run Oracle SQL Scripts in Live Oracle Database (`NOT TESTED`):**
  1. Connect to your local/college Oracle Database (`11g`–`23c`) via **Oracle SQL Developer** or **SQL\*Plus**.
  2. Execute `sql/01_create_tables.sql` to create `WEBSITE_TRAFFIC_METRICS` and `ECOMMERCE_EVENTS`.
  3. Load `data/Processed/website_wata_cleaned.csv` (`2,000` rows) and each of the `5` monthly `*_cleaned.csv` files **separately with `skip=1`** per `sql/02_load_instructions.sql`.
  4. Create the post-load indexes and verify `SELECT COUNT(*)` (`2,000` and `19,583,742`).
  5. Run `sql/03_website_traffic_analysis.sql` and `sql/04_ecommerce_analysis.sql` and save screenshots/spool logs for your submission appendix.
- [ ] **2. Assemble Power BI `.pbix` Workbook in Power BI Desktop (`NOT AVAILABLE`):**
  1. Open **Microsoft Power BI Desktop (Windows)** and import all `11` CSVs from `dashboard/powerbi_data/`.
  2. Set `category_id` and `product_id` to **Text**, `event_date` to **Date**, and currency/revenue columns to **Fixed Decimal**.
  3. Set the `4` **Sort by Column** rules (`month_label` → `month_sort_order`, `day_of_week` → `weekday_num`, `price_band` → `band_sort_order`).
  4. Connect `pbi_dim_calendar_month[event_month]` (`1:*`, single direction) to the Track B tables while leaving `pbi_website_traffic` and `pbi_ecom_user_session_overall` **unconnected**.
  5. Paste measures from `dashboard/dax_measures.dax`, format ratio/percentage measures as **Percentage (`0.00%`)**, build the `3` report pages per `dashboard/powerbi_layout_and_guide.md`, and save as `dashboard/website_behaviour_analysis.pbix` (plus export PDF/screenshots for your slides).
- [ ] **3. Optional Cleanup & Refresh Before Final Archiving:**
  - *(Optional)* Re-run `notebooks/phase4_exploratory_analysis.ipynb` (`Run All`) so cell timestamps post-date the `20:08` SQLite refactor of `src/phase4_analysis.py`.
  - *(Optional)* Remove `src/__pycache__/` before creating a submission `.zip` file.
