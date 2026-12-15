"""
Phase 4 Exploratory Data Analysis (EDA) Pipeline.

Reads ONLY the Phase 2 cleaned datasets from data/Processed/ (read-only),
keeps Track A (website_wata_cleaned.csv) and Track B (5 monthly e-commerce
cleaned CSVs) completely separate, uses disk-backed SQLite for exact
user-level and session-level aggregation without excessive RAM usage,
generates charts with dynamic labels in dashboard/eda_charts/, and saves
verified results to reports/phase4_eda_results.json.
"""

import argparse
import json
import os
import sqlite3
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "Processed"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = BASE_DIR / "dashboard" / "eda_charts"
OUTPUT_JSON = REPORTS_DIR / "phase4_eda_results.json"

TRACK_A_FILE = "website_wata_cleaned.csv"
TRACK_A_EXPECTED_COLS = [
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
]
TRACK_A_EXPECTED_ROWS = 2000

TRACK_B_FILES = [
    "2019-Oct_cleaned.csv",
    "2019-Nov_cleaned.csv",
    "2019-Dec_cleaned.csv",
    "2020-Jan_cleaned.csv",
    "2020-Feb_cleaned.csv",
]
TRACK_B_MONTH_MAP = {
    "2019-Oct_cleaned.csv": "2019-10",
    "2019-Nov_cleaned.csv": "2019-11",
    "2019-Dec_cleaned.csv": "2019-12",
    "2020-Jan_cleaned.csv": "2020-01",
    "2020-Feb_cleaned.csv": "2020-02",
}
TRACK_B_EXPECTED_COLS = [
    "event_time",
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
    "user_id",
    "user_session",
]
TRACK_B_EXPECTED_ROWS = {
    "2019-Oct_cleaned.csv": 3_889_128,
    "2019-Nov_cleaned.csv": 4_389_144,
    "2019-Dec_cleaned.csv": 3_349_426,
    "2020-Jan_cleaned.csv": 4_039_652,
    "2020-Feb_cleaned.csv": 3_916_392,
}
EXPECTED_EVENT_TYPES = {"view", "cart", "remove_from_cart", "purchase"}
EXPECTED_PRICE_FLAGS = {"valid", "zero", "negative"}

# Exact counts of missing cells replaced with 'unknown' / 'unknown_session' in Phase 2
# (from reports/data_cleaning_report.md)
PHASE2_MISSING_REPLACED = {
    "2019-Oct_cleaned.csv": {"category_code": 3_823_749, "brand": 1_571_314, "user_session": 574},
    "2019-Nov_cleaned.csv": {"category_code": 4_315_582, "brand": 1_879_959, "user_session": 755},
    "2019-Dec_cleaned.csv": {"category_code": 3_292_700, "brand": 1_428_211, "user_session": 714},
    "2020-Jan_cleaned.csv": {"category_code": 3_967_172, "brand": 1_678_594, "user_session": 1_136},
    "2020-Feb_cleaned.csv": {"category_code": 3_841_607, "brand": 1_707_071, "user_session": 906},
}

CHUNK_SIZE = 250_000

sns.set_theme(style="whitegrid", context="notebook")


def safe_pct(numerator: float, denominator: float) -> float:
    """Safely compute percentage without raising ZeroDivisionError."""
    if not denominator:
        return 0.0
    return round((numerator / denominator) * 100.0, 2)


def safe_div(numerator: float, denominator: float, digits: int = 2) -> float:
    """Safely divide two numbers, returning 0.0 when denominator is zero."""
    if not denominator:
        return 0.0
    return round(numerator / denominator, digits)


def verify_inputs(track_b_files: list[str] | None = None) -> dict:
    """Verify input files, expected columns, and expected event types before processing."""
    files_to_check = track_b_files or TRACK_B_FILES
    report = {
        "track_a": {},
        "track_b": {},
        "expected_event_types": sorted(EXPECTED_EVENT_TYPES),
    }

    wata_path = PROCESSED_DIR / TRACK_A_FILE
    if not wata_path.exists():
        raise FileNotFoundError(f"Missing Track A file: {wata_path}")
    wata_cols = list(pd.read_csv(wata_path, nrows=0).columns)
    if wata_cols != TRACK_A_EXPECTED_COLS:
        raise ValueError(
            f"Track A column mismatch in {TRACK_A_FILE}: expected {TRACK_A_EXPECTED_COLS}, got {wata_cols}"
        )
    report["track_a"] = {
        "file": str(wata_path),
        "columns_verified": True,
        "columns": wata_cols,
    }

    for fname in files_to_check:
        fpath = PROCESSED_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing Track B file: {fpath}")
        cols = list(pd.read_csv(fpath, nrows=0).columns)
        if cols != TRACK_B_EXPECTED_COLS:
            raise ValueError(
                f"Track B column mismatch in {fname}: expected {TRACK_B_EXPECTED_COLS}, got {cols}"
            )
        sample_df = pd.read_csv(fpath, nrows=1000, usecols=["event_type", "price_flag"])
        sample_et = set(sample_df["event_type"].dropna().unique())
        unexpected_et = sample_et - EXPECTED_EVENT_TYPES
        if unexpected_et:
            raise ValueError(f"Unexpected event_type values in {fname} sample: {unexpected_et}")
        report["track_b"][fname] = {
            "file": str(fpath),
            "columns_verified": True,
            "sample_event_types_verified": sorted(sample_et),
        }

    return report


def run_track_a_eda(save_charts: bool = True) -> dict:
    """Perform complete Pandas EDA and visualization for website_wata_cleaned.csv."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fpath = PROCESSED_DIR / TRACK_A_FILE
    try:
        df = pd.read_csv(fpath)
    except Exception as exc:
        raise RuntimeError(f"Failed reading Track A dataset {fpath}: {exc}") from exc

    row_count, col_count = df.shape
    if row_count == 0:
        raise ValueError("Track A dataset is empty (0 rows).")
    if list(df.columns) != TRACK_A_EXPECTED_COLS:
        raise ValueError(f"Track A column mismatch: {list(df.columns)}")

    dtypes_map = {col: str(dt) for col, dt in df.dtypes.items()}
    missing_counts = {col: int(cnt) for col, cnt in df.isna().sum().items()}
    unknown_str_counts = {
        col: int((df[col].astype(str).str.lower() == "unknown").sum())
        for col in ["traffic_source", "visitor_type"]
    }

    num_cols = [
        "page_views",
        "session_duration",
        "bounce_rate",
        "time_on_page",
        "previous_visits",
        "conversion_rate",
    ]
    desc = df[num_cols].describe().round(4).to_dict()
    corr_matrix = df[num_cols].corr().round(4).to_dict()

    ts_grp = (
        df.groupby("traffic_source", as_index=False)
        .agg(
            visits=("traffic_source", "count"),
            avg_page_views=("page_views", "mean"),
            avg_session_duration=("session_duration", "mean"),
            avg_bounce_rate=("bounce_rate", "mean"),
            avg_time_on_page=("time_on_page", "mean"),
            avg_conversion_rate=("conversion_rate", "mean"),
            pct_cr_one=("is_conversion_rate_one", "mean"),
        )
        .sort_values("visits", ascending=False)
    )
    ts_grp["traffic_share_pct"] = (ts_grp["visits"] / row_count * 100.0).round(2)
    ts_grp["pct_cr_one"] = (ts_grp["pct_cr_one"] * 100.0).round(2)

    vt_grp = (
        df.groupby("visitor_type", as_index=False)
        .agg(
            visits=("visitor_type", "count"),
            avg_page_views=("page_views", "mean"),
            avg_session_duration=("session_duration", "mean"),
            avg_bounce_rate=("bounce_rate", "mean"),
            avg_time_on_page=("time_on_page", "mean"),
            avg_conversion_rate=("conversion_rate", "mean"),
            pct_cr_one=("is_conversion_rate_one", "mean"),
        )
        .sort_values("visits", ascending=False)
    )
    vt_grp["visitor_share_pct"] = (vt_grp["visits"] / row_count * 100.0).round(2)
    vt_grp["pct_cr_one"] = (vt_grp["pct_cr_one"] * 100.0).round(2)

    df["conversion_group"] = np.where(
        df["is_conversion_rate_one"] == 1,
        "Conversion Rate = 1.0",
        "Conversion Rate != 1.0",
    )
    cr_grp = df.groupby("conversion_group", as_index=False).agg(
        record_count=("conversion_rate", "count"),
        avg_page_views=("page_views", "mean"),
        avg_session_duration=("session_duration", "mean"),
        avg_time_on_page=("time_on_page", "mean"),
        avg_bounce_rate=("bounce_rate", "mean"),
        avg_previous_visits=("previous_visits", "mean"),
        min_conversion_rate=("conversion_rate", "min"),
        avg_conversion_rate=("conversion_rate", "mean"),
        max_conversion_rate=("conversion_rate", "max"),
    )
    cr_grp["record_pct"] = (cr_grp["record_count"] / row_count * 100.0).round(2)

    flags_summary = {
        "is_conversion_rate_one": int(df["is_conversion_rate_one"].sum()),
        "is_zero_page_views": int(df["is_zero_page_views"].sum()),
        "is_time_inconsistent": int(df["is_time_inconsistent"].sum()),
    }
    cr_one_pct = safe_pct(flags_summary["is_conversion_rate_one"], row_count)
    cr_not_one_pct = round(100.0 - cr_one_pct, 2)
    zero_pv_count = flags_summary["is_zero_page_views"]

    pv_counts = df["page_views"].value_counts().sort_index().to_dict()
    prev_visits_counts = df["previous_visits"].value_counts().sort_index().to_dict()

    if save_charts:
        # Chart 1: Traffic Source Share, Bounce Rate, and Session Duration
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))
        sns.barplot(
            data=ts_grp,
            x="traffic_source",
            y="visits",
            hue="traffic_source",
            palette="viridis",
            legend=False,
            ax=axes[0],
        )
        axes[0].set_title("Visits by Traffic Source")
        axes[0].set_xlabel("Traffic Source")
        axes[0].set_ylabel("Number of Visits")
        for p in axes[0].patches:
            axes[0].annotate(
                f"{int(p.get_height()):,}",
                (p.get_x() + p.get_width() / 2.0, p.get_height()),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        sns.barplot(
            data=ts_grp,
            x="traffic_source",
            y="avg_bounce_rate",
            hue="traffic_source",
            palette="mako",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Average Bounce Rate by Source")
        axes[1].set_xlabel("Traffic Source")
        axes[1].set_ylabel("Avg Bounce Rate")

        sns.barplot(
            data=ts_grp,
            x="traffic_source",
            y="avg_session_duration",
            hue="traffic_source",
            palette="rocket",
            legend=False,
            ax=axes[2],
        )
        axes[2].set_title("Avg Session Duration by Source")
        axes[2].set_xlabel("Traffic Source")
        axes[2].set_ylabel("Avg Session Duration")

        fig.suptitle(
            f"Track A: Traffic Source Performance ({TRACK_A_FILE}, n={row_count:,})",
            fontsize=13,
            fontweight="bold",
        )
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_a_traffic_source_metrics.png", dpi=150)
        plt.close(fig)

        # Chart 2: New vs Returning Visitors & Previous Visits
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        vt_melt = vt_grp.melt(
            id_vars=["visitor_type"],
            value_vars=["avg_page_views", "avg_session_duration", "avg_conversion_rate"],
            var_name="metric",
            value_name="value",
        )
        sns.barplot(data=vt_melt, x="metric", y="value", hue="visitor_type", ax=axes[0])
        axes[0].set_title("New vs. Returning Visitors: Key Averages")
        axes[0].set_xlabel("Metric")
        axes[0].set_ylabel("Average Value")
        axes[0].tick_params(axis="x", rotation=15)

        prev_df = (
            df.groupby("previous_visits", as_index=False)["conversion_rate"]
            .agg(["count", "mean"])
            .reset_index()
        )
        sns.barplot(
            data=prev_df,
            x="previous_visits",
            y="count",
            hue="previous_visits",
            palette="crest",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Distribution of Previous Visits")
        axes[1].set_xlabel("Number of Previous Visits")
        axes[1].set_ylabel("Record Count")

        fig.suptitle(
            f"Track A: Visitor Type & Repeat Visit Analysis (n={row_count:,})",
            fontsize=13,
            fontweight="bold",
        )
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_a_visitor_type_comparison.png", dpi=150)
        plt.close(fig)

        # Chart 3: Engagement Distributions & Conversion Rate Investigation (dynamic titles)
        fig, axes = plt.subplots(2, 2, figsize=(13, 9))
        pv_bins = int(df["page_views"].max() - df["page_views"].min() + 1)
        sns.histplot(df["page_views"], bins=pv_bins, discrete=True, color="#2b7bba", ax=axes[0, 0])
        axes[0, 0].set_title(f"Page Views Distribution ({zero_pv_count:,} rows = 0)")
        axes[0, 0].set_xlabel("Page Views")

        sns.histplot(df["session_duration"], bins=30, kde=True, color="#1b9e77", ax=axes[0, 1])
        axes[0, 1].set_title("Session Duration Distribution")
        axes[0, 1].set_xlabel("Session Duration")

        sns.histplot(df["bounce_rate"], bins=30, kde=True, color="#d95f02", ax=axes[1, 0])
        axes[1, 0].set_title("Bounce Rate Distribution")
        axes[1, 0].set_xlabel("Bounce Rate")

        sns.boxplot(
            data=df,
            x="conversion_group",
            y="session_duration",
            hue="conversion_group",
            palette="Set2",
            legend=False,
            ax=axes[1, 1],
        )
        axes[1, 1].set_title(
            f"Session Duration: CR = 1.0 ({cr_one_pct:.2f}%) vs. CR != 1.0 ({cr_not_one_pct:.2f}%)"
        )
        axes[1, 1].set_xlabel("Conversion Group")
        axes[1, 1].set_ylabel("Session Duration")

        fig.suptitle(
            f"Track A: Distributions & Conversion Rate = 1.0 Comparison (n={row_count:,})",
            fontsize=13,
            fontweight="bold",
        )
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_a_distributions_and_conversion.png", dpi=150)
        plt.close(fig)

        # Chart 4: Correlation Heatmap & Data-Quality / Review Flags
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        sns.heatmap(
            df[num_cols].corr(),
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            center=0,
            ax=axes[0],
        )
        axes[0].set_title("Numeric Feature Correlation Matrix")

        flag_df = pd.DataFrame(
            {
                "Flag": [
                    "is_conversion_rate_one\n(CR = 1.0)",
                    "is_time_inconsistent\n(Review Flag Only)",
                    "is_zero_page_views\n(Page Views = 0)",
                ],
                "Count": [
                    flags_summary["is_conversion_rate_one"],
                    flags_summary["is_time_inconsistent"],
                    flags_summary["is_zero_page_views"],
                ],
            }
        )
        sns.barplot(
            data=flag_df,
            x="Flag",
            y="Count",
            hue="Flag",
            palette="flare",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title(f"Phase 2 Analytical & Review Flag Counts (out of {row_count:,})")
        axes[1].set_xlabel("")
        axes[1].set_ylabel("Record Count")
        for p in axes[1].patches:
            cnt = int(p.get_height())
            axes[1].annotate(
                f"{cnt:,} ({safe_pct(cnt, row_count):.2f}%)",
                (p.get_x() + p.get_width() / 2.0, p.get_height()),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        fig.suptitle("Track A: Correlations & Data-Quality Flags", fontsize=13, fontweight="bold")
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_a_correlation_and_flags.png", dpi=150)
        plt.close(fig)

    return {
        "row_count": row_count,
        "col_count": col_count,
        "row_count_matches_phase2": row_count == TRACK_A_EXPECTED_ROWS,
        "dtypes": dtypes_map,
        "missing_and_unknown_breakdown": {
            "actual_null_values_in_cleaned_csv": missing_counts,
            "existing_unknown_labels_in_cleaned_csv": unknown_str_counts,
            "phase2_missing_values_replaced": 0,
        },
        "descriptive_stats": desc,
        "correlation_matrix": corr_matrix,
        "traffic_source_summary": ts_grp.round(4).to_dict(orient="records"),
        "visitor_type_summary": vt_grp.round(4).to_dict(orient="records"),
        "conversion_group_summary": cr_grp.round(4).to_dict(orient="records"),
        "flags_summary": flags_summary,
        "page_views_distribution": {int(k): int(v) for k, v in pv_counts.items()},
        "previous_visits_distribution": {int(k): int(v) for k, v in prev_visits_counts.items()},
    }


def _init_sqlite_tracker(db_path: Path) -> sqlite3.Connection:
    """Create disk-backed SQLite tables for exact user and session aggregation."""
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA temp_store = MEMORY;")
    conn.execute("PRAGMA cache_size = -65536;")
    conn.execute(
        """
        CREATE TABLE user_agg (
            user_id    INTEGER PRIMARY KEY,
            event_mask INTEGER NOT NULL,
            month_mask INTEGER NOT NULL
        );
        """
    )
    conn.execute(
        """
        CREATE TABLE session_agg (
            user_session TEXT PRIMARY KEY,
            event_mask   INTEGER NOT NULL,
            month_mask   INTEGER NOT NULL
        );
        """
    )
    return conn


def run_track_b_eda(
    save_charts: bool = True,
    files: list[str] | None = None,
    max_chunks_per_file: int | None = None,
) -> dict:
    """Perform chunked Pandas EDA with disk-backed SQLite user/session aggregation."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    target_files = files or TRACK_B_FILES
    is_partial_test = max_chunks_per_file is not None or len(target_files) < len(TRACK_B_FILES)

    file_row_counts = {}
    observed_event_types = set()
    observed_price_flags = set()

    # Track original NULLs in the cleaned CSV separately from 'unknown' / 'unknown_session' labels
    csv_null_counts = Counter()
    cleaned_unknown_label_counts = Counter()

    event_type_counts = Counter()
    monthly_event_counts = defaultdict(Counter)
    daily_event_counts = defaultdict(Counter)
    hourly_event_counts = defaultdict(Counter)
    weekday_event_counts = defaultdict(Counter)

    price_flag_counts = defaultdict(Counter)
    price_flag_sums = defaultdict(float)
    neg_price_by_month = defaultdict(lambda: {"count": 0, "sum": 0.0, "min": None})
    valid_purchase_rev_by_month = defaultdict(float)
    valid_purchase_count_by_month = Counter()

    product_stats = defaultdict(lambda: [0, 0, 0, 0.0])  # views, carts, purchases, valid_rev
    brand_stats = defaultdict(lambda: [0, 0, 0, 0, 0.0])  # events, views, carts, purchases, valid_rev
    cat_id_stats = defaultdict(lambda: [0, 0, 0, 0.0])  # events, views, purchases, valid_rev
    cat_code_stats = defaultdict(lambda: [0, 0, 0, 0.0])  # events, views, purchases, valid_rev

    et_bit_map = {"view": 1, "cart": 2, "remove_from_cart": 4, "purchase": 8}
    month_bit_map = {
        "2019-10": 1,
        "2019-11": 2,
        "2019-12": 4,
        "2020-01": 8,
        "2020-02": 16,
    }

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
        "user_id",
        "user_session",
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
        "user_id": "int64",
        "user_session": "string",
    }

    tmp_dir = tempfile.TemporaryDirectory(prefix="phase4_sqlite_")
    db_path = Path(tmp_dir.name) / "phase4_agg.db"
    conn = _init_sqlite_tracker(db_path)

    try:
        for fname in target_files:
            fpath = PROCESSED_DIR / fname
            month_rows = 0
            chunk_idx = 0
            expected_month = TRACK_B_MONTH_MAP[fname]
            m_bit = month_bit_map[expected_month]

            try:
                reader = pd.read_csv(
                    fpath,
                    chunksize=CHUNK_SIZE,
                    usecols=usecols,
                    dtype=dtypes,
                    keep_default_na=True,
                )
                for chunk in reader:
                    chunk_idx += 1
                    month_rows += len(chunk)

                    # Validate event types and price flags in every chunk
                    chunk_ets = set(chunk["event_type"].dropna().unique())
                    unexpected_ets = chunk_ets - EXPECTED_EVENT_TYPES
                    if unexpected_ets:
                        raise ValueError(
                            f"Unexpected event_type {unexpected_ets} in {fname} chunk {chunk_idx}"
                        )
                    observed_event_types.update(chunk_ets)

                    chunk_pfs = set(chunk["price_flag"].dropna().unique())
                    unexpected_pfs = chunk_pfs - EXPECTED_PRICE_FLAGS
                    if unexpected_pfs:
                        raise ValueError(
                            f"Unexpected price_flag {unexpected_pfs} in {fname} chunk {chunk_idx}"
                        )
                    observed_price_flags.update(chunk_pfs)

                    # 1) Measure actual NULL values present in the cleaned CSV before fallback fillna
                    for col, n_cnt in chunk.isna().sum().items():
                        if n_cnt > 0:
                            csv_null_counts[col] += int(n_cnt)

                    # Safe NULL handling prior to grouping
                    brand_non_null = chunk["brand"].fillna("__NULL__")
                    cc_non_null = chunk["category_code"].fillna("__NULL__")
                    sess_non_null = chunk["user_session"].fillna("__NULL__")

                    # 2) Measure values labelled 'unknown' / 'unknown_session' in cleaned CSV
                    cleaned_unknown_label_counts["brand_unknown"] += int(
                        (brand_non_null == "unknown").sum()
                    )
                    cleaned_unknown_label_counts["category_code_unknown"] += int(
                        (cc_non_null == "unknown").sum()
                    )
                    cleaned_unknown_label_counts["user_session_unknown"] += int(
                        (sess_non_null == "unknown_session").sum()
                    )

                    chunk["brand"] = chunk["brand"].fillna("unknown")
                    chunk["category_code"] = chunk["category_code"].fillna("unknown")
                    chunk["user_session"] = chunk["user_session"].fillna("unknown_session")

                    # Event-type, month, date, hour, weekday aggregations
                    for et, cnt in chunk["event_type"].value_counts().items():
                        event_type_counts[str(et)] += int(cnt)

                    for (m, et), cnt in chunk.groupby(["event_month", "event_type"]).size().items():
                        monthly_event_counts[str(m)][str(et)] += int(cnt)

                    for (d, et), cnt in chunk.groupby(["event_date", "event_type"]).size().items():
                        daily_event_counts[str(d)][str(et)] += int(cnt)

                    for (h, et), cnt in chunk.groupby(["event_hour", "event_type"]).size().items():
                        hourly_event_counts[int(h)][str(et)] += int(cnt)

                    for (dow, et), cnt in chunk.groupby(["day_of_week", "event_type"]).size().items():
                        weekday_event_counts[str(dow)][str(et)] += int(cnt)

                    # Price flags & negative prices
                    pf_grp = chunk.groupby(["price_flag", "event_type"])["price"].agg(["count", "sum"])
                    for (pf, et), row in pf_grp.iterrows():
                        price_flag_counts[str(pf)][str(et)] += int(row["count"])
                        price_flag_sums[(str(pf), str(et))] += float(row["sum"])

                    neg_pur = chunk[
                        (chunk["event_type"] == "purchase") & (chunk["price_flag"] == "negative")
                    ]
                    if not neg_pur.empty:
                        for m, grp in neg_pur.groupby("event_month"):
                            m_str = str(m)
                            neg_price_by_month[m_str]["count"] += int(len(grp))
                            neg_price_by_month[m_str]["sum"] += float(grp["price"].sum())
                            m_min = float(grp["price"].min())
                            if (
                                neg_price_by_month[m_str]["min"] is None
                                or m_min < neg_price_by_month[m_str]["min"]
                            ):
                                neg_price_by_month[m_str]["min"] = m_min

                    val_pur = chunk[
                        (chunk["event_type"] == "purchase") & (chunk["price_flag"] == "valid")
                    ]
                    if not val_pur.empty:
                        for m, grp in (
                            val_pur.groupby("event_month")["price"].agg(["count", "sum"]).iterrows()
                        ):
                            m_str = str(m)
                            valid_purchase_count_by_month[m_str] += int(grp["count"])
                            valid_purchase_rev_by_month[m_str] += float(grp["sum"])

                    # Product, brand, category aggregations
                    chunk["is_view"] = (chunk["event_type"] == "view").astype("int8")
                    chunk["is_cart"] = (chunk["event_type"] == "cart").astype("int8")
                    chunk["is_purchase"] = (chunk["event_type"] == "purchase").astype("int8")
                    chunk["valid_rev"] = np.where(
                        (chunk["event_type"] == "purchase") & (chunk["price_flag"] == "valid"),
                        chunk["price"],
                        0.0,
                    )
                    chunk["one"] = np.int8(1)

                    p_grp = chunk.groupby("product_id")[
                        ["is_view", "is_cart", "is_purchase", "valid_rev"]
                    ].sum()
                    for pid, r in p_grp.iterrows():
                        st = product_stats[int(pid)]
                        st[0] += int(r["is_view"])
                        st[1] += int(r["is_cart"])
                        st[2] += int(r["is_purchase"])
                        st[3] += float(r["valid_rev"])

                    b_grp = chunk.groupby("brand")[
                        ["one", "is_view", "is_cart", "is_purchase", "valid_rev"]
                    ].sum()
                    for br, r in b_grp.iterrows():
                        st = brand_stats[str(br)]
                        st[0] += int(r["one"])
                        st[1] += int(r["is_view"])
                        st[2] += int(r["is_cart"])
                        st[3] += int(r["is_purchase"])
                        st[4] += float(r["valid_rev"])

                    cid_grp = chunk.groupby("category_id")[
                        ["one", "is_view", "is_purchase", "valid_rev"]
                    ].sum()
                    for cid, r in cid_grp.iterrows():
                        st = cat_id_stats[str(cid)]
                        st[0] += int(r["one"])
                        st[1] += int(r["is_view"])
                        st[2] += int(r["is_purchase"])
                        st[3] += float(r["valid_rev"])

                    known_cc = chunk[chunk["category_code"] != "unknown"]
                    if not known_cc.empty:
                        cc_grp = known_cc.groupby("category_code")[
                            ["one", "is_view", "is_purchase", "valid_rev"]
                        ].sum()
                        for cc, r in cc_grp.iterrows():
                            st = cat_code_stats[str(cc)]
                            st[0] += int(r["one"])
                            st[1] += int(r["is_view"])
                            st[2] += int(r["is_purchase"])
                            st[3] += float(r["valid_rev"])

                    # Exact disk-backed SQLite user aggregation
                    chunk["et_bit"] = chunk["event_type"].map(et_bit_map).astype("int8")
                    u_dedup = (
                        chunk[["user_id", "et_bit"]]
                        .drop_duplicates()
                        .groupby("user_id", as_index=False)["et_bit"]
                        .sum()
                    )
                    u_records = [
                        (int(uid), int(emask), m_bit)
                        for uid, emask in zip(u_dedup["user_id"], u_dedup["et_bit"])
                    ]
                    conn.executemany(
                        """
                        INSERT INTO user_agg (user_id, event_mask, month_mask)
                        VALUES (?, ?, ?)
                        ON CONFLICT(user_id) DO UPDATE SET
                            event_mask = event_mask | excluded.event_mask,
                            month_mask = month_mask | excluded.month_mask;
                        """,
                        u_records,
                    )

                    # Exact disk-backed SQLite valid session aggregation (excluding 'unknown_session')
                    valid_sess = chunk[chunk["user_session"] != "unknown_session"]
                    if not valid_sess.empty:
                        s_dedup = (
                            valid_sess[["user_session", "et_bit"]]
                            .drop_duplicates()
                            .groupby("user_session", as_index=False)["et_bit"]
                            .sum()
                        )
                        s_records = [
                            (str(sid), int(emask), m_bit)
                            for sid, emask in zip(s_dedup["user_session"], s_dedup["et_bit"])
                        ]
                        conn.executemany(
                            """
                            INSERT INTO session_agg (user_session, event_mask, month_mask)
                            VALUES (?, ?, ?)
                            ON CONFLICT(user_session) DO UPDATE SET
                                event_mask = event_mask | excluded.event_mask,
                                month_mask = month_mask | excluded.month_mask;
                            """,
                            s_records,
                        )
                    conn.commit()

                    if max_chunks_per_file is not None and chunk_idx >= max_chunks_per_file:
                        break
            except Exception as exc:
                raise RuntimeError(
                    f"Processing error in {fname} at chunk {chunk_idx}: {exc}"
                ) from exc

            file_row_counts[fname] = month_rows
            print(f"  Processed {fname}: {month_rows:,} rows ({chunk_idx} chunks)", flush=True)

        # Query exact unique user and valid session metrics from SQLite
        u_row = conn.execute(
            """
            SELECT
                COUNT(*),
                COALESCE(SUM(CASE WHEN (event_mask & 8) > 0 THEN 1 ELSE 0 END), 0)
            FROM user_agg;
            """
        ).fetchone()
        total_unique_users = int(u_row[0])
        buying_users = int(u_row[1])

        s_row = conn.execute(
            """
            SELECT
                COUNT(*),
                COALESCE(SUM(CASE WHEN (event_mask & 1) > 0 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN (event_mask & 2) > 0 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN (event_mask & 8) > 0 THEN 1 ELSE 0 END), 0)
            FROM session_agg;
            """
        ).fetchone()
        total_valid_sessions = int(s_row[0])
        sessions_with_view = int(s_row[1])
        sessions_with_cart = int(s_row[2])
        sessions_with_purchase = int(s_row[3])

        monthly_unique_users = {}
        monthly_unique_valid_sessions = {}
        for m_str, m_bit in month_bit_map.items():
            monthly_unique_users[m_str] = int(
                conn.execute(
                    "SELECT COUNT(*) FROM user_agg WHERE (month_mask & ?) > 0;", (m_bit,)
                ).fetchone()[0]
            )
            monthly_unique_valid_sessions[m_str] = int(
                conn.execute(
                    "SELECT COUNT(*) FROM session_agg WHERE (month_mask & ?) > 0;", (m_bit,)
                ).fetchone()[0]
            )
    finally:
        conn.close()
        tmp_dir.cleanup()

    total_events = sum(file_row_counts.values())
    row_verification = {
        fname: {
            "actual": file_row_counts[fname],
            "expected": TRACK_B_EXPECTED_ROWS[fname],
            "matches": file_row_counts[fname] == TRACK_B_EXPECTED_ROWS[fname],
        }
        for fname in target_files
    }
    total_matches_phase2 = (not is_partial_test) and all(
        v["matches"] for v in row_verification.values()
    ) and (total_events == sum(TRACK_B_EXPECTED_ROWS.values()))

    if not is_partial_test and not total_matches_phase2:
        raise ValueError(f"Row count mismatch against Phase 2 reports: {row_verification}")

    # Distinguish Phase 2 imputed-from-NULL counts vs. pre-existing 'unknown' labels
    phase2_replaced_totals = Counter()
    for fname in target_files:
        for col, cnt in PHASE2_MISSING_REPLACED[fname].items():
            phase2_replaced_totals[col] += cnt

    missing_and_unknown_breakdown = {
        "actual_null_values_in_cleaned_csv": dict(csv_null_counts),
        "values_labelled_unknown_in_cleaned_csv": dict(cleaned_unknown_label_counts),
        "phase2_missing_values_replaced_with_unknown": {
            "brand": int(phase2_replaced_totals["brand"]),
            "category_code": int(phase2_replaced_totals["category_code"]),
            "user_session": int(phase2_replaced_totals["user_session"]),
        },
        "pre_existing_unknown_before_phase2": (
            {
                "brand": int(
                    cleaned_unknown_label_counts["brand_unknown"] - phase2_replaced_totals["brand"]
                ),
                "category_code": int(
                    cleaned_unknown_label_counts["category_code_unknown"]
                    - phase2_replaced_totals["category_code"]
                ),
                "user_session": int(
                    cleaned_unknown_label_counts["user_session_unknown"]
                    - phase2_replaced_totals["user_session"]
                ),
            }
            if not is_partial_test
            else "partial_chunk_run_not_compared_to_full_phase2_totals"
        ),
    }

    session_conversion_rate_pct = safe_pct(sessions_with_purchase, total_valid_sessions)

    months_sorted = sorted(monthly_event_counts.keys())
    monthly_summary = []
    for m in months_sorted:
        c = monthly_event_counts[m]
        m_tot = sum(c.values())
        views = c["view"]
        carts = c["cart"]
        removals = c["remove_from_cart"]
        purchases = c["purchase"]
        monthly_summary.append(
            {
                "event_month": m,
                "total_events": m_tot,
                "unique_users": monthly_unique_users[m],
                "unique_valid_sessions": monthly_unique_valid_sessions[m],
                "view": views,
                "cart": carts,
                "remove_from_cart": removals,
                "purchase": purchases,
                "cart_to_view_event_ratio_pct": safe_pct(carts, views),
                "purchase_to_cart_event_ratio_pct": safe_pct(purchases, carts),
                "purchase_to_view_event_ratio_pct": safe_pct(purchases, views),
                "valid_purchase_items": valid_purchase_count_by_month[m],
                "valid_purchase_revenue": round(valid_purchase_rev_by_month[m], 2),
                "negative_purchase_rows": neg_price_by_month[m]["count"],
                "negative_purchase_sum": round(neg_price_by_month[m]["sum"], 2),
            }
        )

    daily_df = pd.DataFrame(
        [
            {
                "event_date": d,
                "total_events": sum(c.values()),
                "view": c["view"],
                "cart": c["cart"],
                "remove_from_cart": c["remove_from_cart"],
                "purchase": c["purchase"],
            }
            for d, c in sorted(daily_event_counts.items())
        ]
    )

    hourly_df = pd.DataFrame(
        [
            {
                "event_hour": h,
                "total_events": sum(hourly_event_counts[h].values()),
                "purchase": hourly_event_counts[h]["purchase"],
            }
            for h in range(24)
        ]
    )

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday_df = pd.DataFrame(
        [
            {
                "day_of_week": d,
                "total_events": sum(weekday_event_counts[d].values()),
                "view": weekday_event_counts[d]["view"],
                "cart": weekday_event_counts[d]["cart"],
                "purchase": weekday_event_counts[d]["purchase"],
            }
            for d in weekday_order
        ]
    )

    top_products = sorted(
        (
            {
                "product_id": pid,
                "views": st[0],
                "carts": st[1],
                "purchases": st[2],
                "valid_purchase_revenue": round(st[3], 2),
            }
            for pid, st in product_stats.items()
        ),
        key=lambda x: x["purchases"],
        reverse=True,
    )[:10]

    named_brands = sorted(
        (
            {
                "brand": br,
                "events": st[0],
                "views": st[1],
                "carts": st[2],
                "purchases": st[3],
                "valid_purchase_revenue": round(st[4], 2),
            }
            for br, st in brand_stats.items()
            if br != "unknown"
        ),
        key=lambda x: x["valid_purchase_revenue"],
        reverse=True,
    )[:10]

    unknown_brand_stats = brand_stats.get("unknown", [0, 0, 0, 0, 0.0])

    top_categories_id = sorted(
        (
            {
                "category_id": cid,
                "events": st[0],
                "views": st[1],
                "purchases": st[2],
                "valid_purchase_revenue": round(st[3], 2),
            }
            for cid, st in cat_id_stats.items()
        ),
        key=lambda x: x["valid_purchase_revenue"],
        reverse=True,
    )[:10]

    top_category_codes = sorted(
        (
            {
                "category_code": cc,
                "events": st[0],
                "views": st[1],
                "purchases": st[2],
                "valid_purchase_revenue": round(st[3], 2),
            }
            for cc, st in cat_code_stats.items()
        ),
        key=lambda x: x["events"],
        reverse=True,
    )[:10]

    price_flag_summary = {}
    for pf, c in price_flag_counts.items():
        price_flag_summary[pf] = {
            "total_events": sum(c.values()),
            "by_event_type": dict(c),
            "sum_by_event_type": {et: round(price_flag_sums[(pf, et)], 2) for et in c},
        }

    if save_charts:
        total_events_label = (
            f"{total_events / 1e6:.2f}M Events" if total_events >= 1_000_000 else f"{total_events:,} Events"
        )
        month_span_label = (
            f"{months_sorted[0]} to {months_sorted[-1]}" if len(months_sorted) > 1 else months_sorted[0]
        )
        date_span_label = (
            f"{daily_df['event_date'].iloc[0]} to {daily_df['event_date'].iloc[-1]}"
            if not daily_df.empty
            else ""
        )

        # Chart B1: Event Type Distribution & Monthly Funnel Trends
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        et_df = pd.DataFrame(
            [{"event_type": k, "count": v} for k, v in event_type_counts.items()]
        ).sort_values("count", ascending=False)
        sns.barplot(
            data=et_df,
            x="event_type",
            y="count",
            hue="event_type",
            palette="Blues_d",
            legend=False,
            ax=axes[0],
        )
        axes[0].set_title(f"Overall Event-Type Distribution ({total_events_label})")
        axes[0].set_xlabel("Event Type")
        axes[0].set_ylabel("Event Count (Millions)")
        axes[0].yaxis.set_major_formatter(lambda x, pos: f"{x/1e6:.1f}M")
        for p in axes[0].patches:
            h = p.get_height()
            lbl = f"{h/1e6:.2f}M" if h >= 1_000_000 else f"{int(h):,}"
            axes[0].annotate(
                lbl,
                (p.get_x() + p.get_width() / 2.0, h),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        m_df = pd.DataFrame(monthly_summary)
        m_melt = m_df.melt(
            id_vars=["event_month"],
            value_vars=["view", "cart", "remove_from_cart", "purchase"],
            var_name="event_type",
            value_name="count",
        )
        sns.lineplot(
            data=m_melt,
            x="event_month",
            y="count",
            hue="event_type",
            marker="o",
            ax=axes[1],
        )
        axes[1].set_title(f"Monthly Event Trends ({month_span_label})")
        axes[1].set_xlabel("Month")
        axes[1].set_ylabel("Event Count (Millions)")
        axes[1].yaxis.set_major_formatter(lambda x, pos: f"{x/1e6:.1f}M")

        fig.suptitle("Track B: E-Commerce Event Volume & Monthly Trends", fontsize=13, fontweight="bold")
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_b_event_distribution_and_monthly.png", dpi=150)
        plt.close(fig)

        # Chart B2: Daily Event & Purchase Trends
        fig, axes = plt.subplots(2, 1, figsize=(14, 7), sharex=True)
        daily_dt = pd.to_datetime(daily_df["event_date"])
        axes[0].plot(daily_dt, daily_df["total_events"], color="#1f77b4", linewidth=1.3)
        axes[0].set_title(f"Daily Total Events ({date_span_label})")
        axes[0].set_ylabel("Total Events")

        axes[1].plot(daily_dt, daily_df["purchase"], color="#2ca02c", linewidth=1.3)
        axes[1].set_title(f"Daily Purchase Events ({date_span_label})")
        axes[1].set_xlabel("Date")
        axes[1].set_ylabel("Purchase Events")

        fig.suptitle("Track B: Daily Traffic & Purchase Spikes", fontsize=13, fontweight="bold")
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_b_daily_trends.png", dpi=150)
        plt.close(fig)

        # Chart B3: Hourly (UTC) & Weekday Patterns
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        sns.lineplot(
            data=hourly_df, x="event_hour", y="total_events", marker="o", color="#4c72b0", ax=axes[0]
        )
        axes[0].set_title("Events by Hour of Day (UTC)")
        axes[0].set_xlabel("Hour of Day (0-23 UTC)")
        axes[0].set_ylabel("Total Events")
        axes[0].set_xticks(range(0, 24, 2))

        sns.barplot(
            data=weekday_df,
            x="day_of_week",
            y="total_events",
            hue="day_of_week",
            palette="viridis",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Events by Day of Week")
        axes[1].set_xlabel("Day of Week")
        axes[1].set_ylabel("Total Events (Millions)")
        axes[1].yaxis.set_major_formatter(lambda x, pos: f"{x/1e6:.2f}M")
        axes[1].tick_params(axis="x", rotation=20)

        fig.suptitle("Track B: Peak Shopping Hours & Weekday Patterns", fontsize=13, fontweight="bold")
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_b_hourly_and_weekday.png", dpi=150)
        plt.close(fig)

        # Chart B4: Top 10 Named Brands & Brand Coverage
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        b_df = pd.DataFrame(named_brands)
        if not b_df.empty:
            sns.barplot(
                data=b_df,
                y="brand",
                x="valid_purchase_revenue",
                hue="brand",
                palette="magma",
                legend=False,
                ax=axes[0],
            )
        axes[0].set_title(f"Top {len(b_df)} Named Brands by Valid Purchase Revenue")
        axes[0].set_xlabel("Valid Purchase Amount ($)")
        axes[0].set_ylabel("Brand")

        named_events = total_events - unknown_brand_stats[0]
        cov_df = pd.DataFrame(
            {
                "Status": ["Named Brand", "'unknown' Brand"],
                "Events": [named_events, unknown_brand_stats[0]],
            }
        )
        sns.barplot(
            data=cov_df,
            x="Status",
            y="Events",
            hue="Status",
            palette="Set2",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Named vs. 'unknown' Brand Event Volume")
        axes[1].set_ylabel("Total Events (Millions)")
        axes[1].yaxis.set_major_formatter(lambda x, pos: f"{x/1e6:.1f}M")
        for p in axes[1].patches:
            h = p.get_height()
            axes[1].annotate(
                f"{safe_pct(h, total_events):.1f}%",
                (p.get_x() + p.get_width() / 2.0, h),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        fig.suptitle("Track B: Brand Revenue & Missing-Value Coverage", fontsize=13, fontweight="bold")
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_b_top_brands_and_products.png", dpi=150)
        plt.close(fig)

        # Chart B5: Event Ratios vs True Session-Level Conversion & Monthly Revenue
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        funnel_compare = pd.DataFrame(
            {
                "Metric": [
                    "Event Ratio:\nCart / View",
                    "Event Ratio:\nPurchase / Cart",
                    "Event Ratio:\nPurchase / View",
                    "Session Conversion:\n% Sessions w/ Purchase",
                ],
                "Percentage": [
                    safe_pct(event_type_counts["cart"], event_type_counts["view"]),
                    safe_pct(event_type_counts["purchase"], event_type_counts["cart"]),
                    safe_pct(event_type_counts["purchase"], event_type_counts["view"]),
                    session_conversion_rate_pct,
                ],
            }
        )
        sns.barplot(
            data=funnel_compare,
            x="Metric",
            y="Percentage",
            hue="Metric",
            palette=["#4c72b0", "#55a868", "#8172b3", "#dd8452"],
            legend=False,
            ax=axes[0],
        )
        axes[0].set_title("Event Funnel Ratios vs. Session Conversion Rate")
        axes[0].set_ylabel("Percentage (%)")
        axes[0].tick_params(axis="x", rotation=10)
        for p in axes[0].patches:
            axes[0].annotate(
                f"{p.get_height():.2f}%",
                (p.get_x() + p.get_width() / 2.0, p.get_height()),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        sns.barplot(
            data=m_df,
            x="event_month",
            y="valid_purchase_revenue",
            hue="event_month",
            palette="crest",
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Monthly Valid Purchase Revenue (price_flag='valid')")
        axes[1].set_xlabel("Month")
        axes[1].set_ylabel("Valid Purchase Revenue ($)")

        fig.suptitle(
            "Track B: Funnel Metrics & Valid Purchase Revenue",
            fontsize=13,
            fontweight="bold",
        )
        plt.tight_layout()
        fig.savefig(CHARTS_DIR / "track_b_funnel_and_session_conversion.png", dpi=150)
        plt.close(fig)

    peak_hour_row = hourly_df.loc[hourly_df["total_events"].idxmax()].to_dict() if not hourly_df.empty else {}
    peak_day_row = daily_df.loc[daily_df["total_events"].idxmax()].to_dict() if not daily_df.empty else {}
    peak_purchase_day_row = daily_df.loc[daily_df["purchase"].idxmax()].to_dict() if not daily_df.empty else {}
    peak_weekday_row = weekday_df.loc[weekday_df["total_events"].idxmax()].to_dict() if not weekday_df.empty else {}

    return {
        "is_partial_test": is_partial_test,
        "files_processed": target_files,
        "observed_event_types": sorted(observed_event_types),
        "observed_price_flags": sorted(observed_price_flags),
        "total_events": total_events,
        "total_matches_phase2": total_matches_phase2,
        "file_row_verification": row_verification,
        "missing_and_unknown_breakdown": missing_and_unknown_breakdown,
        "event_type_counts": dict(event_type_counts),
        "overall_event_ratios_pct": {
            "cart_to_view": safe_pct(event_type_counts["cart"], event_type_counts["view"]),
            "purchase_to_cart": safe_pct(event_type_counts["purchase"], event_type_counts["cart"]),
            "purchase_to_view": safe_pct(event_type_counts["purchase"], event_type_counts["view"]),
        },
        "user_and_session_metrics": {
            "aggregation_engine": "disk_backed_sqlite_exact",
            "total_unique_users": total_unique_users,
            "buying_users": buying_users,
            "buying_user_pct": safe_pct(buying_users, total_unique_users),
            "total_valid_sessions": total_valid_sessions,
            "sessions_with_view": sessions_with_view,
            "sessions_with_cart": sessions_with_cart,
            "sessions_with_purchase": sessions_with_purchase,
            "session_conversion_rate_pct": session_conversion_rate_pct,
            "avg_events_per_user": safe_div(total_events, total_unique_users, 2),
            "avg_valid_sessions_per_user": safe_div(total_valid_sessions, total_unique_users, 2),
        },
        "monthly_summary": monthly_summary,
        "hourly_summary": hourly_df.to_dict(orient="records"),
        "weekday_summary": weekday_df.to_dict(orient="records"),
        "peak_highlights": {
            "peak_hour_utc": peak_hour_row,
            "peak_traffic_day": peak_day_row,
            "peak_purchase_day": peak_purchase_day_row,
            "peak_weekday": peak_weekday_row,
        },
        "price_flag_summary": price_flag_summary,
        "negative_purchase_by_month": {
            m: {
                "count": d["count"],
                "sum": round(d["sum"], 2),
                "min": d["min"],
            }
            for m, d in sorted(neg_price_by_month.items())
        },
        "top_10_products_by_purchases": top_products,
        "top_10_named_brands_by_revenue": named_brands,
        "unknown_brand_summary": {
            "events": unknown_brand_stats[0],
            "views": unknown_brand_stats[1],
            "carts": unknown_brand_stats[2],
            "purchases": unknown_brand_stats[3],
            "valid_purchase_revenue": round(unknown_brand_stats[4], 2),
        },
        "top_10_category_ids_by_revenue": top_categories_id,
        "top_10_known_category_codes": top_category_codes,
    }


def main():
    parser = argparse.ArgumentParser(description="Phase 4 EDA Pipeline")
    parser.add_argument("--test-track-a", action="store_true", help="Run Track A only.")
    parser.add_argument(
        "--test-track-b-chunk",
        action="store_true",
        help="Smoke-test Track B on 1 chunk of 2019-Oct_cleaned.csv without overwriting final outputs.",
    )
    args = parser.parse_args()

    t0 = time.time()
    print("Verifying input files, columns, and sample event types...")

    if args.test_track_a:
        verification = verify_inputs([TRACK_B_FILES[0]])
        track_a = run_track_a_eda(save_charts=True)
        print(
            f"Track A test passed: {track_a['row_count']:,} rows, "
            f"matches_phase2={track_a['row_count_matches_phase2']}"
        )
        return

    if args.test_track_b_chunk:
        verification = verify_inputs([TRACK_B_FILES[0]])
        sample_res = run_track_b_eda(
            save_charts=False,
            files=[TRACK_B_FILES[0]],
            max_chunks_per_file=1,
        )
        print(
            f"Track B small-chunk test passed: {sample_res['total_events']:,} rows, "
            f"users={sample_res['user_and_session_metrics']['total_unique_users']:,}, "
            f"valid_sessions={sample_res['user_and_session_metrics']['total_valid_sessions']:,}, "
            f"event_types={sample_res['observed_event_types']}"
        )
        return

    verification = verify_inputs()

    print("Running Track A EDA (website_wata_cleaned.csv)...")
    track_a = run_track_a_eda(save_charts=True)

    print("Running Track B chunked EDA with disk-backed SQLite (all 5 monthly CSVs)...")
    track_b = run_track_b_eda(save_charts=True)

    elapsed = round(time.time() - t0, 2)
    results = {
        "execution_seconds": elapsed,
        "input_verification": verification,
        "track_a": track_a,
        "track_b": track_b,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Phase 4 full analysis completed in {elapsed}s. Results saved to {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
