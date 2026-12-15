# Final Project Audit Report

**Project:** Website Traffic and User Behaviour Analysis  
**Audit Date:** December 12, 2026  
**Workspace Root:** `E:\Website-Behaviour-Analysi`

---

## 1. Completed Deliverables (Verified on Disk)

All core project files, `9` EDA chart PNGs, and `11` Power BI CSV files were verified present (see `reports/FINAL_AUDIT_REPORT.md` for the full itemized audit):

| Phase | Deliverable(s) | Verification Status |
|---|---|---|
| **Phase 1** | `reports/dataset_analysis.md` | Verified present; inspected `website_wata.csv` (`2,000` rows) & `2019-Oct.csv` (`4,102,283` rows). |
| **Phase 2** | `src/clean_website_wata.py`, `src/clean_ecommerce.py`, `src/validate_cleaned.py`, `data/Processed/*_cleaned.csv` (`6` files), `reports/data_cleaning_report.md`, `reports/website_wata_cleaning_summary.json` | Verified present; `2,000` Track A rows and `19,583,742` Track B rows (`0` remaining missing cells, `0` type errors). |
| **Phase 3** | `sql/01_create_tables.sql`, `sql/02_load_instructions.sql`, `sql/03_website_traffic_analysis.sql`, `sql/04_ecommerce_analysis.sql`, `reports/sql_analysis_report.md` | Verified present; static syntax, comment balance, and column alignment checked (`100%` match). |
| **Phase 4** | `src/phase4_analysis.py`, `notebooks/phase4_exploratory_analysis.ipynb`, `reports/phase4_eda_results.json`, `reports/phase4_eda_report.md`, `dashboard/eda_charts/*.png` (`9` charts) | Verified present; `src/phase4_analysis.py` executed cleanly with disk-backed SQLite (`341.33s`) and reconciled `100%` with Phase 2 counts. |
| **Phase 5** | `src/phase5_prepare_powerbi_data.py`, `dashboard/powerbi_data/*.csv` (`11` CSVs, `7,085` rows), `dashboard/dax_measures.dax` (`40` measures), `dashboard/data_model.md`, `dashboard/powerbi_layout_and_guide.md`, `reports/powerbi_data_manifest.json`, `reports/powerbi_dashboard_report.md` | Verified present; `17/17` export validation checks and `94/94` DAX/layout `Table[Column]` references passed. |
| **Phase 6** | `README.md`, `reports/Final_Project_Report.md`, `reports/System_Architecture.md`, `reports/Data_Dictionary.md`, `reports/Project_Methodology.md`, `reports/Project_Presentation_Outline.md`, `reports/Viva_Questions_and_Answers.md`, `reports/Final_Project_Audit.md` | Verified present; consistent across all reports and tracks. |

All six original CSV files in `data/Raw/` and all six cleaned CSV files in `data/Processed/` remain completely unmodified.

---

## 2. Missing Deliverables (Environment-Dependent)

1. **Live Oracle Database Tables & Executed Query Outputs:**
   - **Status:** Not present / not executed.
   - **Reason:** No Oracle Database instance, `sqlplus`, or `sqlldr` client is installed or configured in this environment, and guessed credentials were never used.
2. **Binary Power BI Workbook (`dashboard/website_behaviour_analysis.pbix`):**
   - **Status:** Not present.
   - **Reason:** `.pbix` files are proprietary binary archives authored in the Windows Power BI Desktop GUI; creating a fake `.pbix` was explicitly avoided.

---

## 3. Files That Could Not Be Verified End-to-End

1. **`sql/01_create_tables.sql`, `sql/02_load_instructions.sql`, `sql/03_website_traffic_analysis.sql`, `sql/04_ecommerce_analysis.sql`:**
   - Could not be executed against a live Oracle server. Verified statically for balanced quotes/parentheses/comments, exact column-name alignment with `data/Processed/` CSV headers, and parsed in an in-memory SQL dry-run (`9` queries in `03_` and `16` queries in `04_`).
2. **`dashboard/dax_measures.dax` and `dashboard/powerbi_layout_and_guide.md`:**
   - Visual rendering and DAX evaluation inside Power BI Desktop could not be executed from CLI. All `48` DAX `Table[Column]` references and `46` visual field references (`94` total) were verified programmatically against the `11` generated Power BI CSV headers.
3. **`notebooks/phase4_exploratory_analysis.ipynb`:**
   - Executed end-to-end cleanly in Phase 4 (`1,471,967` bytes, `18:55`). Later (`20:08`), `src/phase4_analysis.py` was refactored to use disk-backed SQLite and save JSON to `reports/phase4_eda_results.json`. The notebook's embedded numbers still match `100%`, though the `.ipynb` file itself was not re-executed after the `20:08` refactor.

---

## 4. Summary of Validation Results

- **Phase 2 Validation (`src/validate_cleaned.py`):**
  - `website_wata_cleaned.csv`: `2,000` rows, `0` missing, `0` type errors; row-by-row check confirmed all `2,000` original measurements match `data/Raw/website_wata.csv`.
  - Track B (`5` monthly CSVs): `19,583,742` rows total, `0` missing, `0` type errors (`1,109,098` exact duplicate rows removed from `20,692,840` raw rows).
- **Phase 3 Static SQL Validation (`validate_sql.py` + `sqlite3` dry-run):**
  - `01_create_tables.sql` (`14` statements), `02_load_instructions.sql` (`9` statements), `03_website_traffic_analysis.sql` (`9` queries), `04_ecommerce_analysis.sql` (`16` queries) — `0` syntax or schema mismatches.
- **Phase 4 Tests & Full Run (`src/phase4_analysis.py`):**
  - `--test-track-a`: Passed (`2,000` rows).
  - `--test-track-b-chunk`: Passed (`250,000` rows, `39,324` users, `56,734` valid sessions).
  - Full run: Passed in `341.33s` (`total_matches_phase2: true`, exact SQLite counts: `1,639,358` users, `4,535,941` valid sessions, `3.43%` session conversion rate).
- **Phase 5 Validation (`src/phase5_prepare_powerbi_data.py` + ad-hoc Phase 5 check):**
  - `17/17` validation checks passed (`0` nulls across all 11 CSVs; `19,583,742` events, `$6,348,267.70` valid purchase revenue, and `-$3,674.64` negative purchase sum reconciled across tables).
  - `94/94` `Table[Column]` references (`48` DAX + `46` layout) verified across `dax_measures.dax` and `powerbi_layout_and_guide.md`.

---

## 5. Known Limitations

- Track A and Track B cannot be joined (no common key or timestamp).
- Track A has `88.65%` `conversion_rate = 1.0`, `64.75%` `time_on_page > session_duration` (unverified units/definitions, flagged via `is_time_inconsistent`), and `14` rows with `page_views = 0`.
- Track B has `98.25%` `'unknown'` `category_code`, `42.20%` `'unknown'` `brand`, `13,552` products with mixed `'unknown'` vs. named brand entries, no `quantity` column, UTC-only timestamps, and `124` negative-price rows (`119` purchases) whose cause is unverified.

---

## 6. Recommended Final Corrections / Next Steps Before Submission

1. **Re-execute `notebooks/phase4_exploratory_analysis.ipynb`** (optional, ~6 minutes) if you want the saved `.ipynb` cell output timestamps to reflect the refactored SQLite version of `src/phase4_analysis.py`.
2. **Run Oracle SQL Scripts (`sql/01`–`04`)** on your local/college Oracle Database (`11g`/`19c`/`21c`) using `sql/02_load_instructions.sql` and capture screenshots of query outputs for your viva appendix.
3. **Assemble `dashboard/website_behaviour_analysis.pbix`** in Power BI Desktop following `dashboard/powerbi_layout_and_guide.md`, and export dashboard screenshots into your final submission slides/appendix.
4. **Remove `__pycache__/`** inside `src/` before zipping the repository for final submission, if desired.
