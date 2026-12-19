#!/usr/bin/env python3
"""
Sync active No. 1–150 Tomica lineup directly from Takara Tomy Japan's official site:
https://www.takaratomy.co.jp/products/tomica/lineup/regular/

- Upgrades matching active models with crisp Takara Tomy official studio photos & Japanese names.
- Adds any brand-new official release not yet present on Tomica Wiki.
"""

import html
import json
import re
import subprocess
import time
import urllib.parse

CATALOG_PATH = "/Users/roy/Documents/ChatGPT/tomica/data/tomica_catalog.json"
BASE_URL = "https://www.takaratomy.co.jp/products/tomica/lineup/regular/"

PAGES = [
    "index.htm",
    "021-040.htm",
    "041-060.htm",
    "061-080.htm",
    "081-100.htm",
    "101-120.htm",
    "121-140.htm",
    "141-150.htm",
]

JP_BRAND_MAP = [
    ("フェラーリ", "Ferrari"),
    ("ランボルギーニ", "Lamborghini"),
    ("トヨタ", "Toyota"),
    ("日産", "Nissan"),
    ("ニッサン", "Nissan"),
    ("ホンダ", "Honda"),
    ("Honda", "Honda"),
    ("マツダ", "Mazda"),
    ("スバル", "Subaru"),
    ("三菱ふそう", "Mitsubishi Fuso"),
    ("三菱", "Mitsubishi"),
    ("スズキ", "Suzuki"),
    ("ダイハツ", "Daihatsu"),
    ("いすゞ", "Isuzu"),
    ("日野", "Hino"),
    ("コマツ", "Komatsu"),
    ("ポルシェ", "Porsche"),
    ("メルセデス", "Mercedes-Benz"),
    ("BMW", "BMW"),
    ("アウディ", "Audi"),
    ("フォルクスワーゲン", "Volkswagen"),
    ("ジープ", "Jeep"),
    ("ハマー", "Hummer"),
    ("マクラーレン", "McLaren"),
    ("ロータス", "Lotus"),
    ("ブガッティ", "Bugatti"),
    ("アストンマーティン", "Aston Martin"),
    ("光岡", "Mitsuoka"),
    ("レクサス", "Lexus"),
]


def fetch_html(url):
    for attempt in range(3):
        try:
            out = subprocess.check_output(
                ["curl", "-sL", "--max-time", "20", "-A", "Mozilla/5.0 TomicaCodexSync/1.0", url],
                timeout=25,
            )
            return out.decode("utf-8", errors="replace")
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return ""


def parse_lineup_page(page_url, raw_html):
    entries = []
    # Match pairs of <p class="CarName...">No.XX ...</p> followed by <div class="car-pic"><img src="..."
    pattern = re.compile(
        r'<(?:p|h[2-4])[^>]*class="[^"]*CarName[^"]*"[^>]*>(.*?)</(?:p|h[2-4])>.*?<div[^>]*class="[^"]*car-pic[^"]*"[^>]*>\s*(?:<a[^>]*>)?\s*<img[^>]*src="([^"]+)"',
        re.DOTALL | re.IGNORECASE,
    )
    for m in pattern.finditer(raw_html):
        raw_name = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        raw_name = re.sub(r"\s+", " ", raw_name)
        img_rel = html.unescape(m.group(2)).strip()
        img_url = urllib.parse.urljoin(page_url, img_rel)

        no_m = re.match(r"^No\.?\s*(\d+)\s+(.+)$", raw_name, re.IGNORECASE)
        if not no_m:
            continue
        num_int = int(no_m.group(1))
        jp_title = no_m.group(2).strip()
        entries.append({
            "numInt": num_int,
            "number": f"No. {num_int}",
            "jpName": f"トミカ No.{num_int} {jp_title}",
            "shortJp": jp_title,
            "image": img_url,
            "officialUrl": page_url,
        })
    return entries


def detect_brand(text):
    for jp, en in JP_BRAND_MAP:
        if jp.lower() in text.lower():
            return en
    return ""


def tokens_overlap(short_jp, item):
    """Check if an official Japanese entry matches an existing catalog item for the same No. X."""
    jp_existing = (item.get("jpName") or "").lower()
    name_existing = (item.get("name") or "").lower()
    # Direct Japanese model match (ignoring whitespace/fullwidth spaces)
    norm_new = re.sub(r"[\s　・\-()（）]+", "", short_jp.lower())
    norm_old = re.sub(r"[\s　・\-()（）]+", "", re.sub(r"^トミカ\s*no\.?\s*\d+", "", jp_existing, flags=re.I))
    if norm_old and (norm_new in norm_old or norm_old in norm_new):
        return True
    # Model code / alphanumeric token match (e.g. F80, CX-5, GT-R, STO, PC200, GR, M55, CB1000F)
    codes = re.findall(r"[a-z0-9]{2,}", short_jp.lower())
    if codes and any(c in name_existing for c in codes):
        return True
    # Brand + newest generation fallback (only if brand matches AND item is >= 2024)
    brand = detect_brand(short_jp)
    if brand and brand.lower() in name_existing and (item.get("releaseYear") or 0) >= 2024:
        return True
    return False


def main():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    items = catalog["items"]

    official_entries = []
    for p in PAGES:
        url = urllib.parse.urljoin(BASE_URL, p)
        raw = fetch_html(url)
        parsed = parse_lineup_page(url, raw)
        print(f"  [Takara Tomy {p}] parsed {len(parsed)} active models", flush=True)
        official_entries.extend(parsed)

    print(f"Total active official No. 1–150 models parsed: {len(official_entries)}", flush=True)

    upgraded = 0
    added = 0
    existing_ids = {it["id"] for it in items}

    for ent in official_entries:
        num = ent["number"]
        num_int = ent["numInt"]
        # Find candidate items with same number
        same_num = [it for it in items if it.get("number") == num and it.get("series") in ("red_white_box", "long_tomica", "black_box")]
        # Prefer exact match
        matched = [it for it in same_num if tokens_overlap(ent["shortJp"], it)]
        if matched:
            # Sort newest first and upgrade the active regular (non-Special First Edition) model
            matched.sort(key=lambda x: (
                1 if "special first" in x.get("name", "").lower() else 0,
                -(x.get("releaseYear") or 0),
            ))
            target = matched[0]
            target["image"] = ent["image"]
            if not target.get("jpName"):
                target["jpName"] = ent["jpName"]
            if not target.get("brand"):
                b = detect_brand(ent["shortJp"])
                if b:
                    target["brand"] = b
            upgraded += 1
        else:
            # Brand-new active release not yet in catalog -> add cleanly!
            cid = f"tt-official-no{num_int}-{re.sub(r'[^a-z0-9]+', '', ent['shortJp'].lower())[:16] or 'latest'}"
            if cid in existing_ids:
                continue
            existing_ids.add(cid)
            is_long = num_int >= 121
            items.append({
                "id": cid,
                "number": num,
                "numberSort": num_int,
                "name": f"{num} {ent['shortJp']}",
                "jpName": ent["jpName"],
                "series": "long_tomica" if is_long else "red_white_box",
                "subSeries": "Long Type Tomica" if is_long else "Red & White Box",
                "eraLabel": "長車系列 (L / No.121–150)" if is_long else "紅白盒標準 (1984–至今)",
                "releaseYear": int(time.strftime("%Y")),
                "releaseDate": time.strftime("%Y"),
                "retiredYear": None,
                "retiredDate": "",
                "scale": "",
                "brand": detect_brand(ent["shortJp"]),
                "tags": [],
                "actions": [],
                "image": ent["image"],
                "description": "",
                "wikiUrl": ent["officialUrl"],
            })
            added += 1

    # Re-sort and save
    order = {"black_box": 1, "blue_box": 2, "red_white_box": 3, "long_tomica": 4, "building": 5, "premium": 6, "tlv": 7, "dream_collab": 8, "special": 9}
    items.sort(key=lambda x: (order.get(x["series"], 99), x.get("numberSort", 9999), x.get("releaseYear") or 9999, x.get("name", "")))

    stats = {}
    with_img = 0
    for it in items:
        stats[it["series"]] = stats.get(it["series"], 0) + 1
        if it.get("image"):
            with_img += 1

    catalog["generatedAt"] = time.strftime("%Y-%m-%d %H:%M:%S")
    catalog["total"] = len(items)
    catalog["withImages"] = with_img
    catalog["seriesCounts"] = stats
    catalog["items"] = items

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, separators=(",", ":"))

    print(f"DONE! Upgraded {upgraded} active models with Takara Tomy official studio photos, added {added} brand-new official models.")
    print(f"Total catalog: {len(items)} items ({with_img} with images). Breakdown: {stats}")


if __name__ == "__main__":
    main()
