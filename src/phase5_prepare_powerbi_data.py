"""
Phase 5 Power BI Data Preparation Pipeline.

Reads ONLY Phase 2 cleaned datasets from data/Processed/ (read-only) and
Phase 4 verified results from reports/phase4_eda_results.json, and generates
compact, star-schema Power BI-ready CSV files inside dashboard/powerbi_data/.

Track A (website_wata) and Track B (e-commerce) are kept strictly separate.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "Processed"
PBI_DIR = BASE_DIR / "dashboard" / "powerbi_data"
PHASE4_JSON = BASE_DIR / "reports" / "phase4_eda_results.json"

TRACK_A_FILE = "website_wata_cleaned.csv"
TRACK_B_FILES = [
    "2019-Oct_cleaned.csv",
    "2019-Nov_cleaned.csv",
    "2019-Dec_cleaned.csv",
    "2020-Jan_cleaned.csv",
    "2020-Feb_cleaned.csv",
]
CHUNK_SIZE = 250_000

WEEKDAY_NUM = {
    "Monday": 1,
    "Tuesday": 2,
    "Wednesday": 3,
    "Thursday": 4,
    "Friday": 5,
    "Saturday": 6,
    "Sunday": 7,
}

PRICE_BAND_ORDER = {
    "Missing Price": 0,
    "< 0 (Negative - Investigate)": 1,
    "0.00 (Zero)": 2,
    "0.01 - 5.00": 3,
    "5.01 - 15.00": 4,
    "15.01 - 50.00": 5,
    "> 50.00": 6,
}

# Verified expected schemas for every generated Power BI CSV
EXPECTED_PBI_SCHEMAS = {
    "pbi_website_traffic.csv": [
        "record_id",
        "page_views",
        "session_duration",
        "bounce_rate",
        "traffic_source",
        "time_on_page",
        "previous_visits",
        "conversion_rate",
        "visitor_type",
        "is_conversion_rate_one",
        "is_zero_page_views",
        "is_time_inconsistent",
        "conversion_rate_group",
        "zero_page_views_flag",
        "time_review_flag_status",
        "duration_bucket",
    ],
    "pbi_dim_calendar_month.csv": [
        "event_month",
        "month_label",
        "month_sort_order",
        "year",
        "quarter",
    ],
    "pbi_ecom_daily_events.csv": [
        "event_date",
        "event_month",
        "day_of_week",
        "weekday_num",
        "event_type",
        "price_flag",
        "event_count",
        "price_sum",
    ],
    "pbi_ecom_hourly_patterns.csv": [
        "event_month",
        "event_hour",
        "day_of_week",
        "weekday_num",
        "event_type",
        "event_count",
    ],
    "pbi_ecom_price_distribution.csv": [
        "event_month",
        "event_type",
        "price_flag",
        "price_band",
        "band_sort_order",
        "event_count",
        "price_sum",
    ],
    "pbi_ecom_brands.csv": [
        "event_month",
        "brand",
        "brand_status",
        "total_events",
        "view_events",
        "cart_events",
        "remove_events",
        "purchase_events",
        "valid_purchase_revenue",
    ],
    "pbi_ecom_categories.csv": [
        "event_month",
        "category_id",
        "category_code",
        "category_status",
        "total_events",
        "view_events",
        "cart_events",
        "remove_events",
        "purchase_events",
        "valid_purchase_revenue",
    ],
    "pbi_ecom_category_codes.csv": [
        "event_month",
        "category_code",
        "category_code_status",
        "total_events",
        "view_events",
        "purchase_events",
        "valid_purchase_revenue",
    ],
    "pbi_ecom_top_products.csv": [
        "event_month",
        "product_id",
        "brand",
        "category_id",
        "category_code",
        "metadata_conflict_flag",
        "metadata_conflict_details",
        "is_top_25_viewed",
        "is_top_25_purchased",
        "total_events",
        "view_events",
        "cart_events",
        "remove_events",
        "purchase_events",
        "valid_purchase_revenue",
    ],
    "pbi_ecom_user_session_overall.csv": [
        "scope",
        "total_events",
        "total_unique_users",
        "buying_users",
        "buying_user_pct",
        "total_valid_sessions",
        "sessions_with_view",
        "sessions_with_cart",
        "sessions_with_purchase",
        "session_conversion_rate_pct",
        "avg_events_per_user",
        "avg_valid_sessions_per_user",
        "unknown_session_events",
    ],
    "pbi_ecom_user_session_monthly.csv": [
        "event_month",
        "total_events",
        "unique_users",
        "unique_valid_sessions",
        "view",
        "cart",
        "remove_from_cart",
        "purchase",
        "cart_to_view_event_ratio_pct",
        "purchase_to_cart_event_ratio_pct",
        "purchase_to_view_event_ratio_pct",
        "valid_purchase_items",
        "valid_purchase_revenue",
        "negative_purchase_rows",
        "negative_purchase_sum",
    ],
}


def prepare_track_a() -> dict:
    """Prepare Power BI table for Dashboard A from website_wata_cleaned.csv."""
    df = pd.read_csv(PROCESSED_DIR / TRACK_A_FILE)
    null_counts = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}
    unknown_counts = {
        col: int((df[col].astype(str).str.lower() == "unknown").sum())
        for col in ["traffic_source", "visitor_type"]
    }

    out_df = df.copy()
    out_df.insert(0, "record_id", np.arange(1, len(out_df) + 1))

    out_df["conversion_rate_group"] = np.where(
        out_df["is_conversion_rate_one"] == 1,
        "Conversion Rate = 1.0",
        "Conversion Rate != 1.0",
    )
    out_df["zero_page_views_flag"] = np.where(
        out_df["is_zero_page_views"] == 1,
        "Page Views = 0",
        "Page Views > 0",
    )
    out_df["time_review_flag_status"] = np.where(
        out_df["is_time_inconsistent"] == 1,
        "Needs Unit/Definition Review",
        "Time Consistent",
    )

    # Phase 1 verified range is 0.0036 to 20.2905 without verified unit metadata.
    # Use unit-neutral numeric ranges and handle negative, >25, and missing values explicitly.
    sd = out_df["session_duration"].to_numpy()
    out_df["duration_bucket"] = np.select(
        [
            np.isnan(sd),
            sd < 0,
            sd <= 1.0,
            sd <= 3.0,
            sd <= 6.0,
            sd <= 25.0,
        ],
        [
            "Missing",
            "< 0 (Invalid/Review)",
            "0.00 - 1.00",
            "1.01 - 3.00",
            "3.01 - 6.00",
            "6.01 - 25.00",
        ],
        default="> 25.00 (Out of Expected Range)",
    )

    out_path = PBI_DIR / "pbi_website_traffic.csv"
    out_df.to_csv(out_path, index=False)
    return {
        "file": str(out_path),
        "rows": len(out_df),
        "columns": list(out_df.columns),
        "actual_nulls_in_input": null_counts,
        "existing_unknown_in_input": unknown_counts,
        "session_duration_min": round(float(df["session_duration"].min()), 4),
        "session_duration_max": round(float(df["session_duration"].max()), 4),
    }


def prepare_month_dim() -> dict:
    """Create Track B Month dimension table for clean Star Schema slicing."""
    dim_rows = [
        {"event_month": "2019-10", "month_label": "Oct 2019", "month_sort_order": 1, "year": 2019, "quarter": "Q4 2019"},
        {"event_month": "2019-11", "month_label": "Nov 2019", "month_sort_order": 2, "year": 2019, "quarter": "Q4 2019"},
        {"event_month": "2019-12", "month_label": "Dec 2019", "month_sort_order": 3, "year": 2019, "quarter": "Q4 2019"},
        {"event_month": "2020-01", "month_label": "Jan 2020", "month_sort_order": 4, "year": 2020, "quarter": "Q1 2020"},
        {"event_month": "2020-02", "month_label": "Feb 2020", "month_sort_order": 5, "year": 2020, "quarter": "Q1 2020"},
    ]
    df = pd.DataFrame(dim_rows)
    out_path = PBI_DIR / "pbi_dim_calendar_month.csv"
    df.to_csv(out_path, index=False)
    return {"file": str(out_path), "rows": len(df), "columns": list(df.columns)}


def prepare_user_session_tables(phase4: dict) -> list[dict]:
    """Export exact Phase 4 SQLite user/session summaries for Power BI."""
    tb = phase4["track_b"]
    usm = tb["user_and_session_metrics"]

    overall_df = pd.DataFrame(
        [
            {
                "scope": "All 5 Months (Exact Deduplicated)",
                "total_events": tb["total_events"],
                "total_unique_users": usm["total_unique_users"],
                "buying_users": usm["buying_users"],
                "buying_user_pct": usm["buying_user_pct"],
                "total_valid_sessions": usm["total_valid_sessions"],
                "sessions_with_view": usm["sessions_with_view"],
                "sessions_with_cart": usm["sessions_with_cart"],
                "sessions_with_purchase": usm["sessions_with_purchase"],
                "session_conversion_rate_pct": usm["session_conversion_rate_pct"],
                "avg_events_per_user": usm["avg_events_per_user"],
                "avg_valid_sessions_per_user": usm["avg_valid_sessions_per_user"],
                "unknown_session_events": tb["missing_and_unknown_breakdown"][
                    "values_labelled_unknown_in_cleaned_csv"
                ]["user_session_unknown"],
            }
        ]
    )
    overall_path = PBI_DIR / "pbi_ecom_user_session_overall.csv"
    overall_df.to_csv(overall_path, index=False)

    monthly_df = pd.DataFrame(tb["monthly_summary"])
    monthly_path = PBI_DIR / "pbi_ecom_user_session_monthly.csv"
    monthly_df.to_csv(monthly_path, index=False)

    return [
        {"file": str(overall_path), "rows": len(overall_df), "columns": list(overall_df.columns)},
        {"file": str(monthly_path), "rows": len(monthly_df), "columns": list(monthly_df.columns)},
    ]


def prepare_track_b_aggregations(phase4: dict) -> tuple[list[dict], dict]:
    """Build aggregated Track B CSV tables using chunked Pandas processing."""
    usecols = [
        "event_date",
        "event_month",
        "event_hour",
        "day_of_week",
        "event_type",
        "product_id",
        "category_id",
        "category_code",
        "brand",
        "price",
        "price_flag",
    ]
    dtypes = {
        "event_date": "string",
        "event_month": "string",
        "event_hour": "int8",
        "day_of_week": "string",
        "event_type": "string",
        "product_id": "int64",
        "category_id": "string",
        "category_code": "string",
        "brand": "string",
        "price": "float64",
        "price_flag": "string",
    }

    # Separate tracking of original NULLs vs pre-existing 'unknown' labels in cleaned CSVs
    actual_nulls_in_cleaned = Counter()
    existing_unknown_labels = Counter()

    daily_agg = defaultdict(lambda: [0, 0.0])  # event_count (independent of price), price_sum
    hourly_agg = Counter()
    price_band_agg = defaultdict(lambda: [0, 0.0])  # event_count, price_sum

    brand_monthly = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    brand_overall_events = Counter()

    cat_monthly = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    cat_overall_events = Counter()
    cat_sample_code = {}

    cat_code_monthly = defaultdict(lambda: [0, 0, 0, 0.0])

    prod_monthly = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    prod_views_total = Counter()
    prod_purchases_total = Counter()

    # Track ALL distinct (brand, category_id, category_code) values per product_id to detect conflicts
    prod_brands_seen = defaultdict(Counter)
    prod_cats_seen = defaultdict(Counter)
    prod_cc_seen = defaultdict(Counter)

    for fname in TRACK_B_FILES:
        fpath = PROCESSED_DIR / fname
        for chunk in pd.read_csv(
            fpath, chunksize=CHUNK_SIZE, usecols=usecols, dtype=dtypes, keep_default_na=True
        ):
            # 1) Measure actual NULL values BEFORE filling so NULLs and 'unknown' are never merged
            for col, n_cnt in chunk.isna().sum().items():
                if n_cnt > 0:
                    actual_nulls_in_cleaned[col] += int(n_cnt)

            existing_unknown_labels["brand_unknown"] += int(
                (chunk["brand"].dropna() == "unknown").sum()
            )
            existing_unknown_labels["category_code_unknown"] += int(
                (chunk["category_code"].dropna() == "unknown").sum()
            )
            existing_unknown_labels["category_id_unknown"] += int(
                (chunk["category_id"].dropna() == "unknown").sum()
            )

            # Use distinct sentinel labels for any NULLs so they stay separate from 'unknown'
            chunk["brand"] = chunk["brand"].fillna("missing_null")
            chunk["category_code"] = chunk["category_code"].fillna("missing_null")
            chunk["category_id"] = chunk["category_id"].fillna("missing_null")
            chunk["price_flag"] = chunk["price_flag"].fillna("missing")

            chunk["is_view"] = (chunk["event_type"] == "view").astype("int8")
            chunk["is_cart"] = (chunk["event_type"] == "cart").astype("int8")
            chunk["is_remove"] = (chunk["event_type"] == "remove_from_cart").astype("int8")
            chunk["is_purchase"] = (chunk["event_type"] == "purchase").astype("int8")
            chunk["price_clean_for_sum"] = chunk["price"].fillna(0.0)
            chunk["valid_rev"] = np.where(
                (chunk["event_type"] == "purchase")
                & (chunk["price_flag"] == "valid")
                & (~chunk["price"].isna()),
                chunk["price_clean_for_sum"],
                0.0,
            )
            chunk["one"] = np.int8(1)

            # 2) Daily x event_type x price_flag (count actual rows via 'one', NOT price.count)
            d_grp = chunk.groupby(
                ["event_date", "event_month", "day_of_week", "event_type", "price_flag"],
                dropna=False,
            ).agg(
                event_count=("one", "sum"),
                price_sum=("price_clean_for_sum", "sum"),
            )
            for key, r in d_grp.iterrows():
                st = daily_agg[key]
                st[0] += int(r["event_count"])
                st[1] += float(r["price_sum"])

            # 3) Hourly x weekday x month x event_type
            h_grp = chunk.groupby(
                ["event_month", "event_hour", "day_of_week", "event_type"], dropna=False
            )["one"].sum()
            for key, cnt in h_grp.items():
                hourly_agg[key] += int(cnt)

            # 4) Price bands: explicitly handle NaN (Missing Price) before numeric comparisons
            p_vals = chunk["price"].to_numpy()
            bands = np.select(
                [
                    np.isnan(p_vals),
                    p_vals < 0,
                    p_vals == 0,
                    p_vals <= 5.0,
                    p_vals <= 15.0,
                    p_vals <= 50.0,
                ],
                [
                    "Missing Price",
                    "< 0 (Negative - Investigate)",
                    "0.00 (Zero)",
                    "0.01 - 5.00",
                    "5.01 - 15.00",
                    "15.01 - 50.00",
                ],
                default="> 50.00",
            )
            chunk["price_band"] = bands
            pb_grp = chunk.groupby(
                ["event_month", "event_type", "price_flag", "price_band"], dropna=False
            ).agg(
                event_count=("one", "sum"),
                price_sum=("price_clean_for_sum", "sum"),
            )
            for key, r in pb_grp.iterrows():
                st = price_band_agg[key]
                st[0] += int(r["event_count"])
                st[1] += float(r["price_sum"])

            # 5) Brand monthly
            b_grp = chunk.groupby(["event_month", "brand"], dropna=False)[
                ["one", "is_view", "is_cart", "is_remove", "is_purchase", "valid_rev"]
            ].sum()
            for (m, br), r in b_grp.iterrows():
                st = brand_monthly[(str(m), str(br))]
                st[0] += int(r["one"])
                st[1] += int(r["is_view"])
                st[2] += int(r["is_cart"])
                st[3] += int(r["is_remove"])
                st[4] += int(r["is_purchase"])
                st[5] += float(r["valid_rev"])
                brand_overall_events[str(br)] += int(r["one"])

            # 6) Category ID monthly (dropna=False + explicit 'missing_null' handling)
            c_grp = chunk.groupby(["event_month", "category_id"], dropna=False)[
                ["one", "is_view", "is_cart", "is_remove", "is_purchase", "valid_rev"]
            ].sum()
            for (m, cid), r in c_grp.iterrows():
                st = cat_monthly[(str(m), str(cid))]
                st[0] += int(r["one"])
                st[1] += int(r["is_view"])
                st[2] += int(r["is_cart"])
                st[3] += int(r["is_remove"])
                st[4] += int(r["is_purchase"])
                st[5] += float(r["valid_rev"])
                cat_overall_events[str(cid)] += int(r["one"])

            known_cc_rows = chunk[~chunk["category_code"].isin(["unknown", "missing_null"])]
            if not known_cc_rows.empty:
                for cid, cc in (
                    known_cc_rows[["category_id", "category_code"]]
                    .drop_duplicates("category_id")
                    .itertuples(index=False)
                ):
                    cat_sample_code.setdefault(str(cid), str(cc))

            # 7) Category code monthly
            cc_grp = chunk.groupby(["event_month", "category_code"], dropna=False)[
                ["one", "is_view", "is_purchase", "valid_rev"]
            ].sum()
            for (m, cc), r in cc_grp.iterrows():
                st = cat_code_monthly[(str(m), str(cc))]
                st[0] += int(r["one"])
                st[1] += int(r["is_view"])
                st[2] += int(r["is_purchase"])
                st[3] += float(r["valid_rev"])

            # 8) Product monthly + metadata consistency tracking across all occurrences
            pr_grp = chunk.groupby(["event_month", "product_id"], dropna=False)[
                ["one", "is_view", "is_cart", "is_remove", "is_purchase", "valid_rev"]
            ].sum()
            for (m, pid), r in pr_grp.iterrows():
                pid_int = int(pid)
                st = prod_monthly[(str(m), pid_int)]
                st[0] += int(r["one"])
                st[1] += int(r["is_view"])
                st[2] += int(r["is_cart"])
                st[3] += int(r["is_remove"])
                st[4] += int(r["is_purchase"])
                st[5] += float(r["valid_rev"])
                prod_views_total[pid_int] += int(r["is_view"])
                prod_purchases_total[pid_int] += int(r["is_purchase"])

            for (pid, br, cid, cc), cnt in (
                chunk.groupby(["product_id", "brand", "category_id", "category_code"], dropna=False)
                .size()
                .items()
            ):
                pid_int = int(pid)
                prod_brands_seen[pid_int][str(br)] += int(cnt)
                prod_cats_seen[pid_int][str(cid)] += int(cnt)
                prod_cc_seen[pid_int][str(cc)] += int(cnt)

        print(f"  Aggregated {fname} for Power BI", flush=True)

    outputs = []

    # Export 1: pbi_ecom_daily_events.csv
    daily_rows = [
        {
            "event_date": d,
            "event_month": m,
            "day_of_week": dow,
            "weekday_num": WEEKDAY_NUM[str(dow)],
            "event_type": et,
            "price_flag": pf,
            "event_count": st[0],
            "price_sum": round(st[1], 2),
        }
        for (d, m, dow, et, pf), st in sorted(daily_agg.items())
    ]
    df_daily = pd.DataFrame(daily_rows)
    p_daily = PBI_DIR / "pbi_ecom_daily_events.csv"
    df_daily.to_csv(p_daily, index=False)
    outputs.append({"file": str(p_daily), "rows": len(df_daily), "columns": list(df_daily.columns)})

    # Export 2: pbi_ecom_hourly_patterns.csv
    hourly_rows = [
        {
            "event_month": m,
            "event_hour": int(h),
            "day_of_week": dow,
            "weekday_num": WEEKDAY_NUM[str(dow)],
            "event_type": et,
            "event_count": cnt,
        }
        for (m, h, dow, et), cnt in sorted(hourly_agg.items())
    ]
    df_hourly = pd.DataFrame(hourly_rows)
    p_hourly = PBI_DIR / "pbi_ecom_hourly_patterns.csv"
    df_hourly.to_csv(p_hourly, index=False)
    outputs.append({"file": str(p_hourly), "rows": len(df_hourly), "columns": list(df_hourly.columns)})

    # Export 3: pbi_ecom_price_distribution.csv
    pb_rows = [
        {
            "event_month": m,
            "event_type": et,
            "price_flag": pf,
            "price_band": pb,
            "band_sort_order": PRICE_BAND_ORDER[pb],
            "event_count": st[0],
            "price_sum": round(st[1], 2),
        }
        for (m, et, pf, pb), st in sorted(price_band_agg.items())
    ]
    df_pb = pd.DataFrame(pb_rows)
    p_pb = PBI_DIR / "pbi_ecom_price_distribution.csv"
    df_pb.to_csv(p_pb, index=False)
    outputs.append({"file": str(p_pb), "rows": len(df_pb), "columns": list(df_pb.columns)})

    # Export 4: pbi_ecom_brands.csv (preserve 'missing_null' separately from 'unknown')
    top_25_named_brands = set(
        [br for br, _ in brand_overall_events.most_common() if br not in {"unknown", "missing_null"}][:25]
    )
    brand_bucket_monthly = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    for (m, br), st in brand_monthly.items():
        if br == "missing_null":
            bucket = "missing_null"
            status = "Missing (NULL)"
        elif br == "unknown":
            bucket = "unknown"
            status = "Unknown Brand"
        elif br in top_25_named_brands:
            bucket = br
            status = "Named Brand (Top 25)"
        else:
            bucket = "Other Named Brands"
            status = "Named Brand (Other)"
        dst = brand_bucket_monthly[(m, bucket, status)]
        for idx in range(5):
            dst[idx] += st[idx]
        dst[5] += st[5]

    brand_rows = [
        {
            "event_month": m,
            "brand": br,
            "brand_status": status,
            "total_events": st[0],
            "view_events": st[1],
            "cart_events": st[2],
            "remove_events": st[3],
            "purchase_events": st[4],
            "valid_purchase_revenue": round(st[5], 2),
        }
        for (m, br, status), st in sorted(brand_bucket_monthly.items())
    ]
    df_brands = pd.DataFrame(brand_rows)
    p_brands = PBI_DIR / "pbi_ecom_brands.csv"
    df_brands.to_csv(p_brands, index=False)
    outputs.append({"file": str(p_brands), "rows": len(df_brands), "columns": list(df_brands.columns)})

    # Export 5: pbi_ecom_categories.csv (explicit NULL/unknown category_id handling)
    top_25_cats = set(
        [cid for cid, _ in cat_overall_events.most_common() if cid not in {"unknown", "missing_null"}][:25]
    )
    cat_bucket_monthly = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    for (m, cid), st in cat_monthly.items():
        if cid == "missing_null":
            bucket = "missing_null"
            cc = "missing_null"
            c_status = "Missing (NULL)"
        elif cid == "unknown":
            bucket = "unknown"
            cc = "unknown"
            c_status = "Unknown Category ID"
        elif cid in top_25_cats:
            bucket = cid
            cc = cat_sample_code.get(cid, "unknown")
            c_status = "Named Category ID (Top 25)"
        else:
            bucket = "Other Categories"
            cc = "mixed"
            c_status = "Named Category ID (Other)"
        dst = cat_bucket_monthly[(m, bucket, cc, c_status)]
        for idx in range(5):
            dst[idx] += st[idx]
        dst[5] += st[5]

    cat_rows = [
        {
            "event_month": m,
            "category_id": cid,
            "category_code": cc,
            "category_status": c_status,
            "total_events": st[0],
            "view_events": st[1],
            "cart_events": st[2],
            "remove_events": st[3],
            "purchase_events": st[4],
            "valid_purchase_revenue": round(st[5], 2),
        }
        for (m, cid, cc, c_status), st in sorted(cat_bucket_monthly.items())
    ]
    df_cats = pd.DataFrame(cat_rows)
    p_cats = PBI_DIR / "pbi_ecom_categories.csv"
    df_cats.to_csv(p_cats, index=False)
    outputs.append({"file": str(p_cats), "rows": len(df_cats), "columns": list(df_cats.columns)})

    # Export 6: pbi_ecom_category_codes.csv
    cc_rows = []
    for (m, cc), st in sorted(cat_code_monthly.items()):
        if cc == "missing_null":
            cc_status = "Missing (NULL)"
        elif cc == "unknown":
            cc_status = "Unknown"
        else:
            cc_status = "Populated"
        cc_rows.append(
            {
                "event_month": m,
                "category_code": cc,
                "category_code_status": cc_status,
                "total_events": st[0],
                "view_events": st[1],
                "purchase_events": st[2],
                "valid_purchase_revenue": round(st[3], 2),
            }
        )
    df_cc = pd.DataFrame(cc_rows)
    p_cc = PBI_DIR / "pbi_ecom_category_codes.csv"
    df_cc.to_csv(p_cc, index=False)
    outputs.append({"file": str(p_cc), "rows": len(df_cc), "columns": list(df_cc.columns)})

    # Export 7: pbi_ecom_top_products.csv + full metadata conflict audit
    all_pids = set(prod_brands_seen.keys())
    conflict_products_global = 0
    for pid in all_pids:
        if (
            len(prod_brands_seen[pid]) > 1
            or len(prod_cats_seen[pid]) > 1
            or len(prod_cc_seen[pid]) > 1
        ):
            conflict_products_global += 1

    top_viewed_pids = set([pid for pid, _ in prod_views_total.most_common(25)])
    top_purchased_pids = set([pid for pid, _ in prod_purchases_total.most_common(25)])
    selected_pids = top_viewed_pids | top_purchased_pids

    selected_meta = {}
    selected_conflict_details = []
    for pid in sorted(selected_pids):
        b_counts = prod_brands_seen[pid]
        c_counts = prod_cats_seen[pid]
        cc_counts = prod_cc_seen[pid]

        primary_brand = b_counts.most_common(1)[0][0]
        primary_cat = c_counts.most_common(1)[0][0]
        primary_cc = cc_counts.most_common(1)[0][0]

        conflicts = []
        if len(b_counts) > 1:
            conflicts.append(f"brands={dict(b_counts)}")
        if len(c_counts) > 1:
            conflicts.append(f"category_ids={dict(c_counts)}")
        if len(cc_counts) > 1:
            conflicts.append(f"category_codes={dict(cc_counts)}")

        conflict_flag = 1 if conflicts else 0
        conflict_text = "; ".join(conflicts) if conflicts else "Consistent"
        selected_meta[pid] = (primary_brand, primary_cat, primary_cc, conflict_flag, conflict_text)
        if conflict_flag:
            selected_conflict_details.append({"product_id": str(pid), "conflicts": conflict_text})

    prod_rows = []
    for (m, pid), st in sorted(prod_monthly.items()):
        if pid in selected_pids:
            br, cid, cc, c_flag, c_txt = selected_meta[pid]
            prod_rows.append(
                {
                    "event_month": m,
                    "product_id": str(pid),
                    "brand": br,
                    "category_id": cid,
                    "category_code": cc,
                    "metadata_conflict_flag": c_flag,
                    "metadata_conflict_details": c_txt,
                    "is_top_25_viewed": 1 if pid in top_viewed_pids else 0,
                    "is_top_25_purchased": 1 if pid in top_purchased_pids else 0,
                    "total_events": st[0],
                    "view_events": st[1],
                    "cart_events": st[2],
                    "remove_events": st[3],
                    "purchase_events": st[4],
                    "valid_purchase_revenue": round(st[5], 2),
                }
            )
    df_prods = pd.DataFrame(prod_rows)
    p_prods = PBI_DIR / "pbi_ecom_top_products.csv"
    df_prods.to_csv(p_prods, index=False)
    outputs.append({"file": str(p_prods), "rows": len(df_prods), "columns": list(df_prods.columns)})

    audit_meta = {
        "actual_nulls_in_cleaned_csvs": dict(actual_nulls_in_cleaned),
        "existing_unknown_labels_in_cleaned_csvs": dict(existing_unknown_labels),
        "phase2_original_missing_replaced": phase4["track_b"]["missing_and_unknown_breakdown"][
            "phase2_missing_values_replaced_with_unknown"
        ],
        "product_metadata_audit": {
            "total_unique_products": len(all_pids),
            "products_with_metadata_conflicts_global": conflict_products_global,
            "selected_top_products_count": len(selected_pids),
            "selected_top_products_with_conflicts": len(selected_conflict_details),
            "selected_conflict_samples": selected_conflict_details[:15],
        },
    }
    return outputs, audit_meta


def validate_powerbi_exports(phase4: dict) -> dict:
    """Validate schemas, row counts, nulls, event totals, and revenues for every Power BI CSV."""
    tb = phase4["track_b"]
    expected_events = int(tb["total_events"])
    expected_valid_rev = round(
        float(tb["price_flag_summary"]["valid"]["sum_by_event_type"]["purchase"]), 2
    )
    expected_neg_rev = round(
        float(tb["price_flag_summary"]["negative"]["sum_by_event_type"]["purchase"]), 2
    )

    loaded = {}
    for fname, expected_cols in EXPECTED_PBI_SCHEMAS.items():
        fpath = PBI_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing expected Power BI CSV: {fpath}")
        df = pd.read_csv(fpath)
        actual_cols = list(df.columns)
        if actual_cols != expected_cols:
            raise ValueError(
                f"Schema mismatch in {fname}: expected {expected_cols}, got {actual_cols}"
            )
        if len(df) == 0:
            raise ValueError(f"Generated Power BI CSV {fname} is empty (0 rows).")
        null_cnt = int(df.isna().sum().sum())
        if null_cnt != 0:
            raise ValueError(f"Generated Power BI CSV {fname} contains {null_cnt} unexpected NULLs.")
        loaded[fname] = df

    df_wata = loaded["pbi_website_traffic.csv"]
    df_daily = loaded["pbi_ecom_daily_events.csv"]
    df_hourly = loaded["pbi_ecom_hourly_patterns.csv"]
    df_pb = loaded["pbi_ecom_price_distribution.csv"]
    df_brands = loaded["pbi_ecom_brands.csv"]
    df_cats = loaded["pbi_ecom_categories.csv"]
    df_cc = loaded["pbi_ecom_category_codes.csv"]
    df_monthly = loaded["pbi_ecom_user_session_monthly.csv"]
    df_overall = loaded["pbi_ecom_user_session_overall.csv"]

    daily_events = int(df_daily["event_count"].sum())
    hourly_events = int(df_hourly["event_count"].sum())
    pb_events = int(df_pb["event_count"].sum())
    brand_events = int(df_brands["total_events"].sum())
    cat_events = int(df_cats["total_events"].sum())
    cc_events = int(df_cc["total_events"].sum())
    monthly_events = int(df_monthly["total_events"].sum())
    overall_events = int(df_overall["total_events"].iloc[0])

    daily_valid_rev = round(
        float(
            df_daily[(df_daily["event_type"] == "purchase") & (df_daily["price_flag"] == "valid")][
                "price_sum"
            ].sum()
        ),
        2,
    )
    daily_neg_rev = round(
        float(
            df_daily[(df_daily["event_type"] == "purchase") & (df_daily["price_flag"] == "negative")][
                "price_sum"
            ].sum()
        ),
        2,
    )
    pb_valid_rev = round(
        float(
            df_pb[(df_pb["event_type"] == "purchase") & (df_pb["price_flag"] == "valid")][
                "price_sum"
            ].sum()
        ),
        2,
    )
    brand_valid_rev = round(float(df_brands["valid_purchase_revenue"].sum()), 2)
    cat_valid_rev = round(float(df_cats["valid_purchase_revenue"].sum()), 2)
    cc_valid_rev = round(float(df_cc["valid_purchase_revenue"].sum()), 2)
    monthly_valid_rev = round(float(df_monthly["valid_purchase_revenue"].sum()), 2)

    checks = {
        "all_11_schemas_and_nonempty_zero_nulls": True,
        "track_a_rows_match": bool(len(df_wata) == int(phase4["track_a"]["row_count"])),
        "daily_events_match": bool(daily_events == expected_events),
        "hourly_events_match": bool(hourly_events == expected_events),
        "price_band_events_match": bool(pb_events == expected_events),
        "brand_events_match": bool(brand_events == expected_events),
        "category_id_events_match": bool(cat_events == expected_events),
        "category_code_events_match": bool(cc_events == expected_events),
        "monthly_summary_events_match": bool(monthly_events == expected_events),
        "overall_summary_events_match": bool(overall_events == expected_events),
        "daily_valid_revenue_match": bool(daily_valid_rev == expected_valid_rev),
        "price_band_valid_revenue_match": bool(pb_valid_rev == expected_valid_rev),
        "brand_valid_revenue_match": bool(brand_valid_rev == expected_valid_rev),
        "category_id_valid_revenue_match": bool(cat_valid_rev == expected_valid_rev),
        "category_code_valid_revenue_match": bool(cc_valid_rev == expected_valid_rev),
        "monthly_valid_revenue_match": bool(monthly_valid_rev == expected_valid_rev),
        "daily_negative_purchase_sum_match": bool(daily_neg_rev == expected_neg_rev),
    }

    failed = [k for k, v in checks.items() if not v]
    if failed:
        raise AssertionError(
            f"Power BI export validation failed on {failed}. Details: "
            f"events={{daily:{daily_events}, hourly:{hourly_events}, pb:{pb_events}, "
            f"brand:{brand_events}, cat:{cat_events}, cc:{cc_events}, expected:{expected_events}}}, "
            f"valid_rev={{daily:{daily_valid_rev}, pb:{pb_valid_rev}, brand:{brand_valid_rev}, "
            f"cat:{cat_valid_rev}, cc:{cc_valid_rev}, expected:{expected_valid_rev}}}, "
            f"neg_rev={{daily:{daily_neg_rev}, expected:{expected_neg_rev}}}"
        )
    return checks


def main():
    PBI_DIR.mkdir(parents=True, exist_ok=True)
    phase4 = json.loads(PHASE4_JSON.read_text(encoding="utf-8"))

    print("Preparing Track A Power BI table...")
    ta_meta = prepare_track_a()

    print("Preparing Track B Month dimension & SQLite user/session summaries...")
    dim_meta = prepare_month_dim()
    us_meta = prepare_user_session_tables(phase4)

    print("Aggregating Track B monthly/daily/hourly/brand/category/product/price tables...")
    tb_meta, audit_meta = prepare_track_b_aggregations(phase4)

    print("Validating all Power BI CSV exports against Phase 4 JSON...")
    checks = validate_powerbi_exports(phase4)

    manifest = {
        "track_a": ta_meta,
        "track_b_dim": dim_meta,
        "track_b_user_session": us_meta,
        "track_b_aggregations": tb_meta,
        "audit_summary": audit_meta,
        "validation_checks": checks,
    }
    manifest_path = BASE_DIR / "reports" / "powerbi_data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Power BI data preparation & validation passed:", checks)


if __name__ == "__main__":
    main()
