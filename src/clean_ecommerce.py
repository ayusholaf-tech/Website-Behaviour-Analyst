"""
Phase 2 Chunk-Based Cleaning Pipeline for the 5-Month E-Commerce Kaggle Dataset.

Processes 2019-Oct.csv through 2020-Feb.csv in fixed-size row chunks to keep
memory usage bounded, never modifying original CSV files.
"""

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "Raw"
OUT_DIR = BASE_DIR / "data" / "Processed"
SUMMARY_PATH = BASE_DIR / "reports" / "ecommerce_cleaning_summary.json"

MONTHLY_FILES = [
    "2019-Oct.csv",
    "2019-Nov.csv",
    "2019-Dec.csv",
    "2020-Jan.csv",
    "2020-Feb.csv",
]

CHUNK_SIZE = 100_000

OUT_COLUMNS = [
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


def iter_chunks(reader, chunk_size: int):
    """Yield lists of rows up to chunk_size from a CSV reader."""
    chunk = []
    for row in reader:
        chunk.append(row)
        if len(chunk) >= chunk_size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def parse_utc_timestamp(ts_str: str) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM:SS UTC' into a naive UTC datetime."""
    cleaned = ts_str.strip()
    if cleaned.endswith(" UTC"):
        cleaned = cleaned[:-4]
    return datetime.strptime(cleaned, "%Y-%m-%d %H:%M:%S")


def clean_monthly_file(filename: str) -> dict:
    """Clean one monthly e-commerce CSV file using chunk-based streaming."""
    raw_path = RAW_DIR / filename
    out_name = filename.replace(".csv", "_cleaned.csv")
    out_path = OUT_DIR / out_name

    raw_rows = 0
    cleaned_rows = 0
    duplicates_removed = 0
    invalid_timestamps = 0
    chunks_processed = 0

    missing_filled = Counter()
    event_types_raw = Counter()
    event_types_cleaned = Counter()
    price_flags_cleaned = Counter()
    neg_price_by_event_raw = Counter()
    min_dt = None
    max_dt = None

    # 128-bit blake2b digests ensure collision-free exact deduplication with bounded memory
    seen_digests = set()

    with raw_path.open("r", encoding="utf-8", newline="") as fin, out_path.open(
        "w", encoding="utf-8", newline=""
    ) as fout:
        reader = csv.reader(fin)
        raw_header = next(reader)
        col_idx = {name: i for i, name in enumerate(raw_header)}

        i_time = col_idx["event_time"]
        i_type = col_idx["event_type"]
        i_prod = col_idx["product_id"]
        i_cat_id = col_idx["category_id"]
        i_cat_code = col_idx["category_code"]
        i_brand = col_idx["brand"]
        i_price = col_idx["price"]
        i_user = col_idx["user_id"]
        i_sess = col_idx["user_session"]

        writer = csv.writer(fout)
        writer.writerow(OUT_COLUMNS)

        for chunk in iter_chunks(reader, CHUNK_SIZE):
            chunks_processed += 1
            out_chunk = []

            for r in chunk:
                raw_rows += 1
                raw_et = r[i_type].strip().lower()
                event_types_raw[raw_et] += 1

                raw_price = float(r[i_price])
                if raw_price < 0:
                    neg_price_by_event_raw[raw_et] += 1

                # Exact full-row deduplication across all 9 raw columns
                row_digest = hashlib.blake2b(
                    "\x1f".join(r).encode("utf-8"), digest_size=16
                ).digest()
                if row_digest in seen_digests:
                    duplicates_removed += 1
                    continue
                seen_digests.add(row_digest)

                try:
                    dt = parse_utc_timestamp(r[i_time])
                except ValueError:
                    invalid_timestamps += 1
                    continue

                if min_dt is None or dt < min_dt:
                    min_dt = dt
                if max_dt is None or dt > max_dt:
                    max_dt = dt

                cat_code = r[i_cat_code].strip().lower()
                if cat_code == "":
                    cat_code = "unknown"
                    missing_filled["category_code"] += 1

                brand = r[i_brand].strip().lower()
                if brand == "":
                    brand = "unknown"
                    missing_filled["brand"] += 1

                user_session = r[i_sess].strip()
                if user_session == "":
                    user_session = "unknown_session"
                    missing_filled["user_session"] += 1

                if raw_price < 0:
                    price_flag = "negative"
                elif raw_price == 0:
                    price_flag = "zero"
                else:
                    price_flag = "valid"

                event_types_cleaned[raw_et] += 1
                price_flags_cleaned[price_flag] += 1

                out_chunk.append(
                    [
                        dt.strftime("%Y-%m-%d %H:%M:%S"),
                        dt.strftime("%Y-%m-%d"),
                        dt.strftime("%Y-%m"),
                        dt.hour,
                        dt.strftime("%A"),
                        raw_et,
                        r[i_prod].strip(),
                        r[i_cat_id].strip(),
                        cat_code,
                        brand,
                        f"{raw_price:.2f}",
                        price_flag,
                        r[i_user].strip(),
                        user_session,
                    ]
                )

            writer.writerows(out_chunk)
            cleaned_rows += len(out_chunk)

    return {
        "raw_file": str(raw_path),
        "cleaned_file": str(out_path),
        "chunks_processed": chunks_processed,
        "chunk_size": CHUNK_SIZE,
        "raw_rows": raw_rows,
        "duplicates_removed": duplicates_removed,
        "invalid_timestamps_dropped": invalid_timestamps,
        "cleaned_rows": cleaned_rows,
        "missing_filled_in_cleaned": dict(missing_filled),
        "event_types_raw": dict(event_types_raw),
        "event_types_cleaned": dict(event_types_cleaned),
        "price_flags_cleaned": dict(price_flags_cleaned),
        "negative_prices_by_event_raw": dict(neg_price_by_event_raw),
        "min_event_time": min_dt.strftime("%Y-%m-%d %H:%M:%S") if min_dt else None,
        "max_event_time": max_dt.strftime("%Y-%m-%d %H:%M:%S") if max_dt else None,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    results = []
    for fname in MONTHLY_FILES:
        print(f"Processing {fname} in chunks of {CHUNK_SIZE}...", flush=True)
        res = clean_monthly_file(fname)
        results.append(res)
        print(
            f"  Done {fname}: raw={res['raw_rows']:,}, "
            f"dups_removed={res['duplicates_removed']:,}, "
            f"cleaned={res['cleaned_rows']:,}",
            flush=True,
        )

    SUMMARY_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
