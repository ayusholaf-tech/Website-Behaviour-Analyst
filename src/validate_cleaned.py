"""
Phase 2 Validation Script for all cleaned datasets in data/Processed/.

Checks row counts, zero remaining missing values, strict column data types,
and preservation of identifiers and flagged anomalies.
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "Processed"
OUT_JSON = BASE_DIR / "reports" / "validation_results.json"

VALID_DAYS = {
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
}
VALID_EVENT_TYPES = {"view", "cart", "remove_from_cart", "purchase"}
VALID_PRICE_FLAGS = {"valid", "zero", "negative"}

INT_RE = re.compile(r"^\d+$")
FLOAT_RE = re.compile(r"^-?\d+\.\d+$")


def validate_website_wata() -> dict:
    path = PROCESSED_DIR / "website_wata_cleaned.csv"
    expected_cols = [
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
    rows = 0
    missing = {c: 0 for c in expected_cols}
    type_errors = 0

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == expected_cols, f"Header mismatch: {header}"
        for r in reader:
            rows += 1
            for c, v in zip(header, r):
                if v.strip() == "":
                    missing[c] += 1
            try:
                int(r[0])
                float(r[1])
                float(r[2])
                assert r[3] in {"Organic", "Paid", "Referral", "Social", "Direct"}
                float(r[4])
                int(r[5])
                float(r[6])
                assert r[7] in {"New", "Returning"}
                assert r[8] in {"0", "1"}
                assert r[9] in {"0", "1"}
                assert r[10] in {"0", "1"}
            except Exception:
                type_errors += 1

    return {
        "file": path.name,
        "rows": rows,
        "columns": len(header),
        "remaining_missing": sum(missing.values()),
        "type_errors": type_errors,
    }


def validate_ecommerce_file(filename: str) -> dict:
    path = PROCESSED_DIR / filename
    expected_cols = [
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
    rows = 0
    missing = [0] * len(expected_cols)
    type_errors = 0
    sample_rows = []

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == expected_cols, f"Header mismatch in {filename}: {header}"
        for r in reader:
            rows += 1
            if rows <= 3:
                sample_rows.append(dict(zip(header, r)))
            for i, v in enumerate(r):
                if v == "":
                    missing[i] += 1
            # Validate types & formats
            ok = True
            if len(r[0]) != 19 or r[1] != r[0][:10] or r[2] != r[0][:7]:
                ok = False
            try:
                hr = int(r[3])
                if not (0 <= hr <= 23):
                    ok = False
            except ValueError:
                ok = False
            if r[4] not in VALID_DAYS:
                ok = False
            if r[5] not in VALID_EVENT_TYPES:
                ok = False
            if not INT_RE.match(r[6]) or not INT_RE.match(r[7]) or not INT_RE.match(r[12]):
                ok = False
            if not FLOAT_RE.match(r[10]):
                ok = False
            if r[11] not in VALID_PRICE_FLAGS:
                ok = False
            if not ok:
                type_errors += 1

        # Spot-check datetime parsing on sample rows
        for sr in sample_rows:
            datetime.strptime(sr["event_time"], "%Y-%m-%d %H:%M:%S")

    return {
        "file": filename,
        "rows": rows,
        "columns": len(header),
        "remaining_missing": sum(missing),
        "missing_by_col": dict(zip(expected_cols, missing)),
        "type_errors": type_errors,
        "sample_first_row": sample_rows[0] if sample_rows else None,
    }


def main():
    results = {
        "website_wata": validate_website_wata(),
        "ecommerce": [],
    }
    for fname in [
        "2019-Oct_cleaned.csv",
        "2019-Nov_cleaned.csv",
        "2019-Dec_cleaned.csv",
        "2020-Jan_cleaned.csv",
        "2020-Feb_cleaned.csv",
    ]:
        print(f"Validating {fname}...", flush=True)
        res = validate_ecommerce_file(fname)
        results["ecommerce"].append(res)
        print(
            f"  OK: rows={res['rows']:,}, missing={res['remaining_missing']}, type_errors={res['type_errors']}",
            flush=True,
        )

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Website Wata:", results["website_wata"])


if __name__ == "__main__":
    main()
