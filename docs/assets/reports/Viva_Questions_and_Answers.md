# B.Tech Project Viva Questions and Answers

**Project:** Website Traffic and User Behaviour Analysis  
**Total Questions:** 25 (covering Python, Pandas, SQLite, Oracle SQL, Data Cleaning, EDA, Power BI, and Project Decisions)

---

### Section A: Project Design & Data Decisions

**1. Why did you keep `website_wata.csv` and the e-commerce dataset separate instead of merging them?**  
They have no common key (`website_wata.csv` has no `user_id`, `user_session`, `product_id`, or `event_time`, and the e-commerce logs have no `Traffic Source` or `Bounce Rate`). Merging unrelated datasets without a valid key creates meaningless synthetic matches.

**2. Why did you preserve all 2,000 rows in `website_wata.csv` instead of removing rows where `time_on_page > session_duration`?**  
`1,295` out of `2,000` rows (`64.75%`) have `time_on_page > session_duration`, and the source metadata does not verify whether both columns use the same units or definitions. Deleting `64.75%` of the dataset without confirming an error would destroy valid data, so we added `is_time_inconsistent` as a **review flag only**.

**3. Why did you rename `is_conversion_capped` to `is_conversion_rate_one`?**  
Seeing `88.65%` of `conversion_rate` values equal to `1.0` shows a concentration at `1.0`, but it does not prove the data was artificially capped. Naming it `is_conversion_rate_one` states the exact observed fact without assuming the cause.

**4. Why did you remove exact duplicates in the e-commerce dataset only after investigating them?**  
In `2019-Oct.csv`, `213,155` extra duplicate rows were overwhelmingly `remove_from_cart` (`86.57%`) and `cart` (`13.21%`) events logged in the exact same second—indicating rapid click/telemetry bursts. Investigating first confirmed removing exact full-row duplicates prevents double-counting clicks, while noting the trade-off that same-second multi-unit actions without a `quantity` column collapse into one row.

**5. Why did you NOT replace negative prices with zero?**  
Replacing negative prices with zero alters historical amounts and hides anomalies. Instead, we preserved original `price` values, added `price_flag` (`valid`, `zero`, `negative`), and reported the `124` negative-price rows (`119` on `purchase`, sum `-$3,674.64`) separately as values requiring investigation.

---

### Section B: Python, Pandas & Memory Management

**6. How did you process 20.69 million e-commerce rows (~2.43 GB) without running out of RAM?**  
We used chunked streaming: `src/clean_ecommerce.py` read `100,000`-row chunks with Python's `csv` module, and `src/phase4_analysis.py` / `src/phase5_prepare_powerbi_data.py` used `pd.read_csv(..., chunksize=250_000)` with explicit `usecols` and compact `dtype`s (`int8`, `float64`, `string`).

**7. Why did you switch user and session tracking from Python dictionaries to disk-backed SQLite in Phase 4?**  
Tracking `1.64M` unique users and `4.54M` unique UUID sessions in Python dictionaries consumes hundreds of megabytes of RAM. A temporary WAL-mode SQLite database (`user_agg` and `session_agg`) stores exact keys on disk, supports `ON CONFLICT DO UPDATE` bitmasks, and computes exact deduplicated counts with minimal RAM.

**8. How does your bitmask logic in SQLite track multiple event types per user/session?**  
Each event type is assigned a power-of-2 bit (`view=1`, `cart=2`, `remove_from_cart=4`, `purchase=8`). Within each chunk, deduplicated `(user_id, et_bit)` pairs are summed and merged in SQLite using bitwise OR (`event_mask | excluded.event_mask`). Checking `(event_mask & 8) > 0` tells us whether a user or session had at least one purchase.

**9. How did you prevent `NaN` prices from being misclassified into `> 50.00` during price banding?**  
In `np.select`, `np.isnan(p_vals)` is placed as the **first** condition mapping to `"Missing Price"` (`band_sort_order = 0`). Otherwise, `np.nan < 0` and `np.nan <= 50.0` both evaluate to `False`, which would push `NaN` into the `default="> 50.00"` bucket.

**10. Why did you count events using an explicit column (`one = 1`) instead of `price.count()`?**  
In Pandas, `.count()` on a column skips `NaN` values, so `price.count()` would undercount events if any price were missing. Summing an integer `1` column (`event_count=("one", "sum")`) with `dropna=False` counts every row independently of missing prices.

**11. What did your product metadata consistency audit find?**  
Checking all `54,571` unique `product_id`s across 5 months showed `13,552` products (and `23` of the `41` top products) appeared with conflicting metadata—mostly a named brand on most events and `'unknown'` on a few events (e.g., `product_id = 5809910` had `138,761` `'grattol'` rows and `51` `'unknown'` rows). We added `metadata_conflict_flag` and `metadata_conflict_details` to surface this clearly.

---

### Section C: Oracle SQL

**12. Why did you store `category_id`, `product_id`, `user_id`, and `user_session` as `VARCHAR2` in Oracle instead of `NUMBER`?**  
Identifiers are never summed or averaged, `user_session` is a 36-character UUID string, and `category_id` has 19 digits (e.g., `1487580005134238553`), which risks integer precision issues in some tools. `VARCHAR2` preserves every digit and UUID safely.

**13. Which Oracle data types did you use for `event_time` and `event_date`?**  
`TIMESTAMP(0)` for `event_time` (matching `YYYY-MM-DD HH24:MI:SS` UTC strings) and `DATE` for `event_date` (matching `YYYY-MM-DD`).

**14. Why do `sql/02_load_instructions.sql` commands run `sqlldr` separately for each of the 5 monthly CSVs?**  
In `SQL*Loader`, `SKIP=1` skips the header row of only the **first** `INFILE` when multiple files are listed together. Running `sqlldr` five separate times with `data=<monthly_file>.csv skip=1` skips the header row of every CSV cleanly, and our instructions warn users never to run the same file twice with `APPEND`.

**15. Why did you use `ROWNUM <= 10` inside subqueries instead of `FETCH FIRST 10 ROWS ONLY`?**  
`FETCH FIRST` requires Oracle 12c or newer, whereas wrapping an `ORDER BY` inline view with `WHERE ROWNUM <= 10` works across Oracle 11g, 12c, 19c, 21c, and 23c.

**16. How do your SQL queries handle `NULL` values in `brand` and `category_code`?**  
Even though Phase 2 imputed `'unknown'` in the CSVs, the Oracle table allows `NULL`s. Therefore, Query 8 uses `CASE WHEN brand IS NULL OR brand = 'unknown'` and `WHERE brand IS NOT NULL AND brand <> 'unknown'` so `NULL`s are never misclassified as `'Named Brand'`.

---

### Section D: EDA & Metrics

**17. What is the difference between event-based funnel ratios and session-level conversion rates in Track B?**  
Event-based funnel ratios divide total event counts (`purchase / view = 13.32%`, `purchase / cart = 22.75%`), which can be inflated when buying sessions purchase multiple items. True session-level conversion groups by unique valid `user_session` first (`155,617` buying sessions / `4,535,941` valid sessions = **`3.43%`**).

**18. How did you separate original `NULL` values from `'unknown'` labels in Phase 4 and Phase 5?**  
In Python, we counted `.isna()` before any `.fillna()` call (`0` actual `NULL`s in the cleaned CSVs), counted `'unknown'`/`'unknown_session'` separately, and reconciled them against Phase 2's replaced missing counts (`category_code: 19,240,810`, `brand: 8,265,149`, `user_session: 4,085`), proving `0` pre-existing `'unknown'` values existed before Phase 2.

**19. What are the main temporal findings in Track B?**  
`2019-11` was the busiest month (`4,389,144` events, `$1,530,831.06` valid revenue), peaking on `2019-11-22` (`255,966` events, `22,779` purchases). Traffic peaks at `19:00 UTC` (`1,287,480` events) and on `Thursday` (`2,972,446` events), and drops on weekends (`Saturday` lowest).

**20. In Track A, why does a positive correlation (`+0.23`) between `time_on_page` and `conversion_rate` not prove causation?**  
Correlation only measures linear co-movement in the dataset. It cannot prove that increasing time on page causes higher conversion—especially because `88.65%` of rows equal `1.0` and unmeasured factors or synthetic data generation rules may drive both variables.

---

### Section E: Power BI & Data Modeling

**21. Why did you export 11 aggregated CSVs (`7,085` rows) instead of loading all 19.58M rows into Power BI?**  
Loading `19.58M` rows (~3.1 GB) into Power BI Desktop causes slow imports and heavy memory usage. Pre-aggregating into a Star Schema (`7,085` rows, ~560 KB) keeps Power BI fast while reconciling 100% to `19,583,742` events and `$6,348,267.70` valid revenue.

**22. How does your Star Schema work in Track B?**  
`pbi_dim_calendar_month.csv` (`5` rows) sits at the center as the `1`-side dimension linked on `event_month` (`1:*`, single direction) to the monthly/daily/hourly/brand/category/product/price tables, allowing one Month slicer to filter all Track B visuals simultaneously.

**23. Why do your DAX measures use `HASONEVALUE(pbi_dim_calendar_month[event_month])` for `Unique Users (Exact)`?**  
Because the same user can visit in multiple months, summing monthly `unique_users` (`399k + 368k + ...`) would overcount the true 5-month unique total (`1,639,358`). Using `HASONEVALUE` returns the exact monthly count when 1 month is selected, the exact SQLite 5-month deduplicated total when unfiltered, and `BLANK()` if multiple-but-not-all months are selected.

**24. Why did you use `DIVIDE(numerator, denominator, 0)` in DAX instead of `/`?**  
`DIVIDE(..., 0)` safely handles zero denominators (for example, when a slicer filters to a segment with `0` views or `0` carts) by returning `0` instead of `Infinity` or `NaN` errors on KPI cards.

**25. Were the Oracle SQL scripts executed on a live Oracle server or a `.pbix` file created directly?**  
No. No Oracle database server was configured in this environment, so the SQL scripts were validated statically (`validate_sql.py` + in-memory parser dry-run). Similarly, `.pbix` files must be saved inside Windows Power BI Desktop, so Phase 5 delivered validated CSVs, DAX measures, data model docs, and step-by-step Desktop build instructions without claiming a `.pbix` binary exists.
