"""
Phase 2 Cleaning Pipeline for website_wata.csv.

Reads data/Raw/website_wata.csv (read-only), standardizes column names and
text formatting, preserves all original records and measurements, adds
analytical and review flags, and writes:
  - data/Processed/website_wata_cleaned.csv
  - reports/website_wata_cleaning_summary.json
"""

import csv
import json
from collections import Counter
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "Raw" / "website_wata.csv"
OUT_PATH = BASE_DIR / "data" / "Processed" / "website_wata_cleaned.csv"
SUMMARY_PATH = BASE_DIR / "reports" / "website_wata_cleaning_summary.json"

OUT_COLUMNS = [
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


def clean_website_wata() -> dict:
    """Clean website_wata.csv while preserving all original records and measurements."""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    raw_rows = 0
    cleaned_rows = 0
    row_patterns = Counter()

    traffic_counts = Counter()
    visitor_counts = Counter()
    conversion_rate_one_count = 0
    zero_pv_count = 0
    time_review_flag_count = 0

    with RAW_PATH.open("r", encoding="utf-8", newline="") as fin, OUT_PATH.open(
        "w", encoding="utf-8", newline=""
    ) as fout:
        reader = csv.DictReader(fin)
        writer = csv.writer(fout)
        writer.writerow(OUT_COLUMNS)

        for row in reader:
            raw_rows += 1

            # Preserve exact original numeric strings while validating their types
            raw_page_views = row["Page Views"].strip()
            raw_session_duration = row["Session Duration"].strip()
            raw_bounce_rate = row["Bounce Rate"].strip()
            raw_time_on_page = row["Time on Page"].strip()
            raw_previous_visits = row["Previous Visits"].strip()
            raw_conversion_rate = row["Conversion Rate"].strip()

            page_views = int(raw_page_views)
            session_duration = float(raw_session_duration)
            _ = float(raw_bounce_rate)
            traffic_source = row["Traffic Source"].strip().title()
            time_on_page = float(raw_time_on_page)
            previous_visits = int(raw_previous_visits)
            conversion_rate = float(raw_conversion_rate)

            canonical = (
                raw_page_views,
                raw_session_duration,
                raw_bounce_rate,
                traffic_source,
                raw_time_on_page,
                raw_previous_visits,
                raw_conversion_rate,
            )
            row_patterns[canonical] += 1

            visitor_type = "New" if previous_visits == 0 else "Returning"
            is_conversion_rate_one = 1 if conversion_rate == 1.0 else 0
            is_zero_page_views = 1 if page_views == 0 else 0
            # Review flag only: do not treat as a confirmed data error until
            # units and definitions of session_duration and time_on_page are verified.
            is_time_inconsistent = 1 if time_on_page > session_duration else 0

            traffic_counts[traffic_source] += 1
            visitor_counts[visitor_type] += 1
            conversion_rate_one_count += is_conversion_rate_one
            zero_pv_count += is_zero_page_views
            time_review_flag_count += is_time_inconsistent

            writer.writerow(
                [
                    raw_page_views,
                    raw_session_duration,
                    raw_bounce_rate,
                    traffic_source,
                    raw_time_on_page,
                    raw_previous_visits,
                    raw_conversion_rate,
                    visitor_type,
                    is_conversion_rate_one,
                    is_zero_page_views,
                    is_time_inconsistent,
                ]
            )
            cleaned_rows += 1

    exact_duplicate_rows = sum(cnt - 1 for cnt in row_patterns.values() if cnt > 1)

    summary = {
        "raw_file": str(RAW_PATH),
        "cleaned_file": str(OUT_PATH),
        "raw_rows": raw_rows,
        "exact_duplicate_rows_detected": exact_duplicate_rows,
        "duplicate_rows_removed": 0,
        "cleaned_rows": cleaned_rows,
        "all_original_records_preserved": raw_rows == cleaned_rows == 2000,
        "columns": OUT_COLUMNS,
        "traffic_source_counts": dict(traffic_counts),
        "visitor_type_counts": dict(visitor_counts),
        "is_conversion_rate_one_count": conversion_rate_one_count,
        "is_zero_page_views_count": zero_pv_count,
        "is_time_inconsistent_review_flag_count": time_review_flag_count,
        "notes": {
            "is_conversion_rate_one": "Flags rows where conversion_rate equals 1.0 without assuming censoring or capping.",
            "is_time_inconsistent": "Review flag only where time_on_page > session_duration; not classified as an error until units and metric definitions are verified.",
        },
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = clean_website_wata()
    print(json.dumps(result, indent=2))
