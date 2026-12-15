# System Architecture Documentation

**Project:** Website Traffic and User Behaviour Analysis  

---

## 1. High-Level Pipeline Architecture

The system follows a **dual-track, layered analytics architecture** designed to process both small tabular traffic metrics (`149 KB`) and multi-gigabyte e-commerce event logs (`2.43 GB`) safely on a standard workstation without merging unrelated data.

```text
[LAYER 1: IMMUTABLE RAW STORAGE] (data/Raw/)
  ├── website_wata.csv (2,000 rows)                [Track A]
  └── 2019-Oct..2020-Feb.csv (20,692,840 rows)     [Track B]
          |                                                |
          v (Read-Only Streaming)                          v (100k-Row Chunked Streaming + 128-bit Deduplication)
[LAYER 2: PYTHON CLEANING & VALIDATION] (src/)
  ├── clean_website_wata.py                        ├── clean_ecommerce.py
  └── validate_cleaned.py                          └── validate_cleaned.py
          |                                                |
          v                                                v
[LAYER 3: CLEANED STORAGE] (data/Processed/)
  ├── website_wata_cleaned.csv (2,000 rows)        └── *_cleaned.csv (19,583,742 rows)
          |                                                |
    +-----+--------------------+                     +-----+--------------------+
    |                          |                     |                          |
    v                          v                     v                          v
[LAYER 4A: ORACLE SQL]    [LAYER 4B: PYTHON EDA]  [LAYER 4A: ORACLE SQL]   [LAYER 4B: PYTHON EDA]
sql/01..03*.sql           src/phase4_analysis.py  sql/01,02,04*.sql        src/phase4_analysis.py
(DDL, SQL Developer,      (Pandas + Seaborn)      (DDL, SQL*Loader,        (250k Chunks + Disk-Backed
 9 Analytical Queries)                             16 Analytical Queries)   SQLite user_agg & session_agg)
    |                          |                     |                          |
    |                          v                     |                          v
    |               dashboard/eda_charts/ (4 PNGs)   |               dashboard/eda_charts/ (5 PNGs)
    |                          |                     |               reports/phase4_eda_results.json
    +--------------------------+                     +--------------------------+
                               |                                                |
                               v                                                v
                    [LAYER 5: POWER BI PREPARATION] (src/phase5_prepare_powerbi_data.py)
                      ├── Track A: pbi_website_traffic.csv (2,000 rows, standalone)
                      └── Track B: Star Schema (pbi_dim_calendar_month + 9 pbi_ecom_* CSVs, 5,085 rows)
                               |                                                |
                               v                                                v
                    [LAYER 6: POWER BI DESKTOP MANUAL ASSEMBLY] (dashboard/)
                      ├── Page 1: Website Traffic Analysis
                      ├── Page 2: E-commerce Analysis
                      └── Page 3: User and Session Behaviour
```

---

## 2. Key Architectural Decisions

1. **Strict Two-Track Isolation:** No foreign keys or joins exist between Track A (`website_wata`) and Track B (`ecommerce_events`) in CSVs, Oracle DDL, Python EDA, or Power BI Model View.
2. **Bounded-Memory Streaming (`100k` / `250k` Chunks):** Cleaning (`src/clean_ecommerce.py`), EDA (`src/phase4_analysis.py`), and Power BI aggregation (`src/phase5_prepare_powerbi_data.py`) never load all 5 monthly CSVs into RAM simultaneously.
3. **Exact Disk-Backed SQLite Aggregation:** Phase 4 uses a temporary WAL-mode SQLite database (`user_agg` and `session_agg` with bitmasks `event_mask` and `month_mask`) to compute exact deduplicated counts (`1,639,358` unique users and `4,535,941` valid sessions) without hash collisions or excessive RAM.
4. **Pre-Aggregated Star Schema for Power BI:** Instead of loading `19.58M` rows into Power BI Desktop, `11` compact CSVs (`7,085` rows total) provide instant slicing by Month, Event Type, Brand, Category, and Price Band while reconciling 100% with Phase 4 totals.
5. **Oracle 11g–23c Compatibility:** All Oracle SQL scripts avoid 12c-only syntax (`FETCH FIRST`, `IDENTITY`), using `ROWNUM` inline views and `SQL*Loader` `skip=1` per monthly file.
