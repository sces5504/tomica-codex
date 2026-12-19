#!/usr/bin/env python3
"""
Safety gate validator for Tomica Codex (data/tomica_catalog.json + frontend files).
Exits 0 only when schema, classification, image coverage, and non-regression checks pass.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(ROOT, "data", "tomica_catalog.json")

VALID_SERIES = {
    "black_box",
    "blue_box",
    "red_white_box",
    "long_tomica",
    "building",
    "premium",
    "tlv",
    "dream_collab",
    "special",
}

MIN_ITEMS = 6400
MIN_IMG_RATIO = 0.98


def main():
    errors = []

    # 1. Required frontend files exist
    for fname in ("index.html", "styles.css", "app.js", "data/tomica_catalog.json"):
        fpath = os.path.join(ROOT, fname)
        if not os.path.isfile(fpath) or os.path.getsize(fpath) == 0:
            errors.append(f"Missing or empty required file: {fname}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)

    # 2. Parse catalog JSON
    try:
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"FAIL: Invalid JSON in data/tomica_catalog.json: {e}", file=sys.stderr)
        sys.exit(1)

    items = data.get("items")
    if not isinstance(items, list):
        print("FAIL: 'items' must be a JSON array", file=sys.stderr)
        sys.exit(1)

    total = len(items)
    if total < MIN_ITEMS:
        errors.append(f"Regression detected: only {total} items (expected >= {MIN_ITEMS})")

    seen_ids = set()
    with_img = 0
    bad_series = []
    misclassified_lv = []
    year_index_pages = []
    missing_fields = []

    for idx, it in enumerate(items):
        iid = it.get("id")
        name = (it.get("name") or "").strip()
        series = it.get("series")
        num = (it.get("number") or "").strip()

        if not iid or not name or not series or "numberSort" not in it:
            missing_fields.append(f"index {idx}: id={iid!r}, name={name!r}, series={series!r}")
        if iid in seen_ids:
            errors.append(f"Duplicate id: {iid}")
        seen_ids.add(iid)

        if series not in VALID_SERIES:
            bad_series.append(f"{iid}: {series!r}")

        if series == "long_tomica" and num.upper().startswith("LV-"):
            misclassified_lv.append(f"{iid}: {num} {name}")

        if re.match(r"^Tomica\s+(19|20)\d{2}$", name):
            year_index_pages.append(f"{iid}: {name}")

        img = it.get("image") or ""
        if img:
            with_img += 1
            if not img.startswith("http://") and not img.startswith("https://"):
                errors.append(f"Non-HTTP image URL on {iid}: {img[:60]}")

    if missing_fields:
        errors.append(f"{len(missing_fields)} items missing required fields (first: {missing_fields[0]})")
    if bad_series:
        errors.append(f"{len(bad_series)} items with invalid series (first: {bad_series[0]})")
    if misclassified_lv:
        errors.append(f"{len(misclassified_lv)} LV-* items misclassified as long_tomica (first: {misclassified_lv[0]})")
    if year_index_pages:
        errors.append(f"{len(year_index_pages)} non-product year-index pages found (first: {year_index_pages[0]})")

    img_ratio = with_img / total if total else 0.0
    if img_ratio < MIN_IMG_RATIO:
        errors.append(f"Image coverage dropped to {img_ratio*100:.2f}% ({with_img}/{total}, min {MIN_IMG_RATIO*100:.0f}%)")

    if data.get("total") != total:
        errors.append(f"Metadata mismatch: total={data.get('total')} vs len(items)={total}")

    # 3. Ensure no copyrighted image binaries were accidentally staged in repo
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep):
            continue
        for fn in filenames:
            if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
                errors.append(f"Image binary found in repo (external URLs only): {rel}")

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(
        f"PASS: {total} items validated | {with_img}/{total} with images ({img_ratio*100:.2f}%) | "
        f"series={data.get('seriesCounts')}"
    )


if __name__ == "__main__":
    main()
