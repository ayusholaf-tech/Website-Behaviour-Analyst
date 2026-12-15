# Website Traffic and User Behaviour Analysis

A B.Tech data analytics project built with **Python**, **Oracle SQL**, and **Power BI** to analyze website traffic engagement and multi-month e-commerce clickstream behaviour using two strictly separate analytical tracks.

---

## Project Folder Structure

```text
Website-Behaviour-Analysi/
├── data/
│   ├── Raw/                         # Immutable raw CSVs (website_wata.csv + 2019-Oct..2020-Feb.csv)
│   └── Processed/                   # Phase 2 cleaned CSVs (*_cleaned.csv)
├── notebooks/
│   └── phase4_exploratory_analysis.ipynb  # Live-executed Python EDA notebook
├── src/
│   ├── clean_website_wata.py        # Phase 2 Track A cleaning script
│   ├── clean_ecommerce.py           # Phase 2 Track B chunked cleaning script
│   ├── validate_cleaned.py          # Phase 2 schema/null/type validator
│   ├── phase4_analysis.py           # Phase 4 Pandas + disk-backed SQLite EDA pipeline
│   ├── phase5_prepare_powerbi_data.py     # Phase 5 Power BI Star Schema CSV exporter & validator
│   └── dashboard_server.py          # Local interactive web dashboard server (http://127.0.0.1:8050/)
├── sql/
│   ├── 01_create_tables.sql         # Oracle DDL (WEBSITE_TRAFFIC_METRICS & ECOMMERCE_EVENTS)
│   ├── 02_load_instructions.sql     # SQL Developer & SQL*Loader bulk load instructions
│   ├── 03_website_traffic_analysis.sql    # 9 Track A Oracle SQL queries
│   └── 04_ecommerce_analysis.sql    # 16 Track B Oracle SQL queries
├── dashboard/
│   ├── eda_charts/                  # 9 Phase 4 Matplotlib/Seaborn PNG charts
│   ├── powerbi_data/                # 11 validated Star Schema CSVs (7,085 rows total)
│   ├── data_model.md                # Power BI table & relationship documentation
│   ├── dax_measures.dax             # 40 DAX measures for Track A & Track B
│   └── powerbi_layout_and_guide.md  # 3-page layout plan (Website Traffic, E-commerce, User/Session) & build guide
├── reports/
│   ├── dataset_analysis.md          # Phase 1 initial inspection report
│   ├── data_cleaning_report.md      # Phase 2 cleaning & validation report
│   ├── website_wata_cleaning_summary.json # Track A cleaning summary JSON
│   ├── validation_results.json      # Phase 2 cleaned dataset validation JSON
│   ├── sql_analysis_report.md       # Phase 3 Oracle SQL documentation
│   ├── phase4_eda_report.md         # Phase 4 EDA report
│   ├── phase4_eda_results.json      # Phase 4 verified metrics JSON
│   ├── powerbi_dashboard_report.md  # Phase 5 dashboard & validation report
│   ├── powerbi_data_manifest.json   # Phase 5 export manifest & audit JSON
│   ├── Final_Project_Report.md      # Phase 6 complete academic report
│   ├── System_Architecture.md       # End-to-end architecture documentation
│   ├── Data_Dictionary.md           # Column-level data dictionary for all tracks
│   ├── Project_Methodology.md       # Detailed 6-phase workflow & design choices
│   ├── Project_Presentation_Outline.md # Slide-by-slide presentation guide
│   ├── Viva_Questions_and_Answers.md   # 25 B.Tech viva Q&As
│   ├── Final_Project_Audit.md       # Phase 6 summary audit
│   ├── FINAL_AUDIT_REPORT.md        # Final Master Project Audit (PASS/FAIL/NOT TESTED/NOT AVAILABLE)
│   ├── SUBMISSION_CHECKLIST.md      # Pre-submission & manual execution checklist
│   └── KNOWN_ISSUES.md              # Environment gaps, analytical limitations & caveats
├── Final_Submission/                # Clean college submission package (without large raw/processed CSVs)
└── Final_Submission.zip             # Compressed archive of Final_Submission/
```

---

## Analytical Tracks (Kept Strictly Separate)

- **Track A — Website Traffic Analysis (`website_wata.csv`, `2,000` rows):** Channel share (`Organic`, `Paid`, `Referral`, `Social`, `Direct`), New vs. Returning visitors, bounce rate, session duration, `conversion_rate = 1.0` vs. `!= 1.0`, and data-quality/review flags.
- **Track B — E-Commerce Clickstream Analysis (`2019-Oct.csv` to `2020-Feb.csv`, `20.69M` raw → `19.58M` cleaned events):** Event funnel (`view`, `cart`, `remove_from_cart`, `purchase`), monthly/daily/hourly/weekday trends, exact unique users (`1,639,358`) and valid sessions (`4,535,941`), true session conversion (`3.43%`), product/brand/category demand, and negative-price audit.

---

## How to Reproduce the Project

1. **Install Python dependencies:** `pip install pandas numpy matplotlib seaborn nbformat nbconvert ipykernel`
2. **Run Phase 2 Cleaning & Validation:**
   ```powershell
   python src/clean_website_wata.py
   python src/clean_ecommerce.py
   python src/validate_cleaned.py
   ```
3. **Run Phase 3 Oracle SQL (requires an active Oracle instance):**
   - Execute `sql/01_create_tables.sql`, load cleaned CSVs per `sql/02_load_instructions.sql`, then run `sql/03_website_traffic_analysis.sql` and `sql/04_ecommerce_analysis.sql`.
4. **Run Phase 4 Python EDA:**
   ```powershell
   python src/phase4_analysis.py --test-track-a
   python src/phase4_analysis.py --test-track-b-chunk
   python src/phase4_analysis.py
   ```
5. **Run Phase 5 Power BI Data Preparation:**
   ```powershell
   python src/phase5_prepare_powerbi_data.py
   ```
   Then follow `dashboard/powerbi_layout_and_guide.md` in Windows Power BI Desktop to build and save the `.pbix` report.
6. **Launch the Local Interactive Web Dashboard:**
   ```powershell
   python src/dashboard_server.py --port 8050
   ```
   Open `http://127.0.0.1:8050/` in your browser to explore all 3 dashboard pages and the 9 EDA charts.

> **Note on Large Datasets in Git:** The 5 raw and 5 cleaned monthly e-commerce CSV files (`2019-Oct` through `2020-Feb`, `415 MB`–`702 MB` each) exceed GitHub's `100 MB` per-file limit and are excluded via `.gitignore`. `website_wata.csv`, `website_wata_cleaned.csv`, all `11` aggregated Power BI CSVs (`dashboard/powerbi_data/`), all `9` EDA charts (`dashboard/eda_charts/`), and all verified reports (`reports/`) are included in the repository.
