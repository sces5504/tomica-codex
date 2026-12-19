#!/usr/bin/env python3
"""
Fetch comprehensive Tomica catalog data (1970-present) from Tomica Wiki MediaWiki API.
Covers 10 major Tomica collector lines:
1. Black Box Classic (1970-1984)
2. Foreign Tomica Blue Box (F1-F70)
3. Red & White Box Mainline (No. 1-120)
4. Long Type Tomica (L-series & No. 121-150)
5. Buildings & Dioramas (Tomica Town, Build City, Tomica System, Tomica World, Plarail, Playsets)
6. Tomica Premium (Premium, Unlimited, RS)
7. Tomica Limited & TLV (Limited, TLV, TLV-NEO)
8. Dream & Collab (Dream Tomica, Disney Motors, Cars Tomica)
9. Special & Vintage Lines (Gift Sets, Event Models, Tomica Expo, Tomica Dandy, Hyper Series)
"""

import concurrent.futures
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

API = "https://tomica.fandom.com/api.php"
OUT_PATH = "/Users/roy/Documents/ChatGPT/tomica/data/tomica_catalog.json"

KNOWN_BRANDS = {
    "Toyota", "Nissan", "Honda", "Mazda", "Subaru", "Mitsubishi", "Suzuki",
    "Daihatsu", "Isuzu", "Hino", "Mitsubishi Fuso", "UD Trucks", "Komatsu",
    "Hitachi", "Kobelco", "Tadano", "Sakai", "Mitsuoka", "Lexus", "Datsun",
    "Ferrari", "Lamborghini", "Porsche", "Mercedes-Benz", "BMW", "Audi",
    "Volkswagen", "Ford", "Chevrolet", "Dodge", "Jeep", "Cadillac", "Lincoln",
    "Pontiac", "Buick", "Oldsmobile", "Lotus", "Mini", "Jaguar", "Aston Martin",
    "McLaren", "Rolls-Royce", "Bentley", "Land Rover", "Alfa Romeo", "Fiat",
    "Maserati", "Lancia", "Peugeot", "Renault", "Citroën", "Volvo", "Scania",
    "Bugatti", "Koenigsegg", "Abarth", "Yamaha", "Kawasaki", "Harley-Davidson",
    "Caterpillar", "John Deere", "Winnebago", "Hato Bus", "JR", "ANA", "JAL",
    "Disney", "Pixar", "Pixar Cars", "Sanrio", "Pokémon", "Mario", "Snoopy",
    "Initial D", "Wangan Midnight", "Fast & Furious", "Back to the Future",
    "7-Eleven", "McDonald's", "ENEOS", "Sushiro", "AEON", "Toys R Us",
}

VEHICLE_TAGS = {
    "Police Vehicles": "警車",
    "Fire Engines": "消防車",
    "Ambulances": "救護車",
    "Buses": "巴士",
    "Trucks": "卡車",
    "Construction Vehicles": "工程車",
    "Emergency Vehicles": "緊急車輛",
    "Racing Cars": "賽車",
    "Sports Cars": "跑車",
    "Taxis": "計程車",
    "Trains": "鐵道列車",
    "Motorcycles": "機車",
    "Aircraft": "航空器",
    "Military Vehicles": "軍用車",
    "Agricultural Vehicles": "農用車",
    "Vans": "廂型車",
    "SUVs": "休旅車",
    "Kei Cars": "輕自動車",
    "Playsets": "場景組",
    "Tomica Town": "Tomica Town",
    "Tomica Town Build City": "Build City",
    "Tomica System": "Tomica System",
    "Tomica World Toys": "Tomica World",
    "Plarail": "Plarail 鐵道",
    "Tomica Premium": "Premium",
    "Tomica Premium Unlimited": "Premium Unlimited",
    "Tomica Premium RS": "Premium RS",
    "Tomica Limited": "Tomica Limited",
    "Tomica Limited Vintage": "TLV",
    "Tomica Limited Vintage Neo": "TLV-NEO",
    "Dream Tomica": "Dream Tomica",
    "Disney Motors": "Disney Motors",
    "Cars Tomica": "Cars 閃電麥坤",
    "Gift Sets": "禮盒套組",
    "Event Models": "會場限定",
    "Tomica Expo": "Tomica 博覽會",
    "Tomica Dandy": "Dandy 1/43",
    "Hyper Series Toys": "Hyper 特警",
    "Hyper Rescue": "Hyper Rescue",
}

CATEGORIES = [
    # Core Mainline & Buildings (already fetched before, kept for completeness)
    "Classic_Tomica",
    "Foreign_Tomica",
    "Long_Type_Tomica",
    "Tomica_Town",
    "Tomica_Town_Build_City",
    "Tomica_System",
    "Playsets",
    "Tomica_World_Toys",
    "Plarail",
    # Premium
    "Tomica_Premium",
    "Tomica_Premium_Unlimited",
    "Tomica_Premium_RS",
    # Limited & TLV
    "Tomica_Limited",
    "Tomica_Limited_Vintage",
    "Tomica_Limited_Vintage_Neo",
    # Dream & Collab
    "Dream_Tomica",
    "Disney_Motors",
    "Cars_Tomica",
    # Special, Gift Sets, Expo, Dandy, Hyper
    "Gift_Sets",
    "Event_Models",
    "Tomica_Expo",
    "Tomica_Dandy",
    "Hyper_Series_Toys",
    # Recent year categories (catches newly released cars missing series categories)
    "2024_Tomica",
    "2025_Tomica",
    "2026_Tomica",
]

YEAR_INDEX_PAGES = ["Tomica_2024", "Tomica_2025", "Tomica_2026"]


def api_query(params, retries=3):
    params = dict(params)
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            out = subprocess.check_output(
                ["curl", "-sL", "--max-time", "25", "-A", "TomicaCatalogBuilder/2.0", url],
                timeout=30,
            )
            return json.loads(out.decode("utf-8"))
        except Exception as e:
            if attempt == retries - 1:
                print(f"ERROR querying API: {e}", file=sys.stderr)
                return {}
            time.sleep(1.0 * (attempt + 1))
    return {}


def fetch_category_ids(cat_name):
    ids = []
    cmcontinue = None
    while True:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:{cat_name}",
            "cmnamespace": "0",
            "cmlimit": "500",
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        data = api_query(params)
        for m in data.get("query", {}).get("categorymembers", []):
            ids.append(int(m["pageid"]))
        cmcontinue = data.get("continue", {}).get("cmcontinue")
        if not cmcontinue:
            break
    print(f"  [{cat_name}] {len(ids)} pages listed", flush=True)
    return cat_name, ids


def fetch_allpages_prefix(prefix="No. "):
    """Catch uncategorized mainline/long/foreign pages (e.g. brand-new 2025-2026 stubs)."""
    ids = []
    apcontinue = None
    while True:
        params = {
            "action": "query",
            "list": "allpages",
            "apprefix": prefix,
            "apnamespace": "0",
            "apfilterredir": "nonredirects",
            "aplimit": "500",
        }
        if apcontinue:
            params["apcontinue"] = apcontinue
        data = api_query(params)
        for p in data.get("query", {}).get("allpages", []):
            ids.append(int(p["pageid"]))
        apcontinue = data.get("continue", {}).get("apcontinue")
        if not apcontinue:
            break
    print(f"  [allpages '{prefix}'] {len(ids)} pages listed", flush=True)
    return ids


def fetch_year_release_dates():
    """Extract release dates from Tomica_2024/2025/2026 tables for stub pages missing Overview text."""
    title_to_date = {}
    for ypage in YEAR_INDEX_PAGES:
        data = api_query({"action": "parse", "page": ypage, "prop": "wikitext"})
        wt = data.get("parse", {}).get("wikitext", {}).get("*", "")
        for m in re.finditer(r"\|\[\[([^|\]]+)(?:\|[^\]]+)?\]\]\s*\n\|\s*([0-9/]+)", wt):
            t = m.group(1).strip()
            d = m.group(2).strip()
            title_to_date[t] = d
    print(f"  [year tables] {len(title_to_date)} release dates extracted", flush=True)
    return title_to_date


def fetch_batch(batch):
    params = {
        "action": "query",
        "pageids": "|".join(str(x) for x in batch),
        "prop": "pageimages|categories|revisions",
        "piprop": "thumbnail|original",
        "pithumbsize": "420",
        "pilimit": "50",
        "cllimit": "500",
        "rvprop": "content",
        "rvslots": "main",
    }
    data = api_query(params)
    pages = data.get("query", {}).get("pages", {})
    return {int(pid): p for pid, p in pages.items() if int(pid) >= 0}


def fetch_pages_concurrent(pageids, workers=5):
    batches = [pageids[i : i + 35] for i in range(0, len(pageids), 35)]
    results = {}
    done = 0
    total = len(batches)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(fetch_batch, b) for b in batches]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.update(res)
            done += 1
            if done % 15 == 0 or done == total:
                print(f"  Fetched batch {done}/{total} ({len(results)} pages)", flush=True)
    return results


def parse_item(page, source_cats, year_dates=None):
    title = page.get("title", "").strip()
    if not title:
        return None
    low_t = title.lower()
    if (
        title.startswith("List of ")
        or "(toyline)" in low_t
        or "(series)" in low_t
        or "(sub-line)" in low_t
        or re.match(r"^Tomica\s+(19|20)\d{2}$", title)
    ):
        return None

    wt = ""
    revs = page.get("revisions", [])
    if revs:
        wt = revs[0].get("slots", {}).get("main", {}).get("*", "") or ""

    cats = [c["title"].replace("Category:", "") for c in page.get("categories", [])]
    cat_set = set(cats) | set(source_cats)

    # Image URL
    image = None
    if "thumbnail" in page and page["thumbnail"].get("source"):
        image = page["thumbnail"]["source"]
    elif "original" in page and page["original"].get("source"):
        image = page["original"]["source"]

    # Japanese name
    jp_name = ""
    m_jp = re.search(r"'''[^']+'''\s*\(([^)]*[\u3040-\u30ff\u4e00-\u9fff][^)]*)\)", wt[:700])
    if m_jp:
        jp_name = m_jp.group(1).strip()

    # Release date & year
    release_date = ""
    release_year = None
    retired_date = ""
    retired_year = None

    m_rel = re.search(
        r"(?:was\s+)?released\s+(?:in\s+|on\s+)?([A-Z][a-z]+\s+\d{1,2},?\s+\d{4}|[A-Z][a-z]+,?\s+\d{4}|\d{4})",
        wt[:2200],
    )
    if m_rel:
        release_date = m_rel.group(1).strip()
        ym = re.search(r"(19\d{2}|20\d{2})", release_date)
        if ym:
            release_year = int(ym.group(1))

    if not release_year:
        for c in cats:
            ym = re.match(r"^(19\d{2}|20\d{2})\s+Tomica$", c)
            if ym:
                release_year = int(ym.group(1))
                break

    if not release_year and year_dates and title in year_dates:
        release_date = year_dates[title]
        ym = re.search(r"(19\d{2}|20\d{2})", release_date)
        if ym:
            release_year = int(ym.group(1))

    m_ret = re.search(
        r"retired\s+(?:in\s+|on\s+)?([A-Z][a-z]+\s+\d{1,2},?\s+\d{4}|[A-Z][a-z]+,?\s+\d{4}|\d{4})",
        wt[:2200],
    )
    if m_ret:
        retired_date = m_ret.group(1).strip()
        ym = re.search(r"(19\d{2}|20\d{2})", retired_date)
        if ym:
            retired_year = int(ym.group(1))

    # Scale
    scale = ""
    for c in cats:
        ms = re.match(r"^Scale\s+(1/\d+)$", c)
        if ms:
            scale = ms.group(1)
            break
    if not scale:
        ms = re.search(r"\b(1/\d{2,3})\s+(?:model|scale)\b", wt[:2500], re.IGNORECASE)
        if ms:
            scale = ms.group(1)

    # Number extraction (handles No. 1, No. F1, No. 121, L1, LV-01, LV-N01, TL-0001, Dandy 01, Premium 01)
    number_str = ""
    number_sort = 9999

    m_no = re.match(r"^No\.\s*(F?\d+)\b", title)
    m_lv = re.match(r"^(LV-N?\d+[a-z]?)\b", title, re.IGNORECASE)
    m_tl = re.match(r"^(?:Tomica\s+Limited\s+)?(TL-?\d+|No\.\s*\d{4})\b", title, re.IGNORECASE)
    m_l = re.match(r"^(?:Long\s+Tomica\s+)?(L\d+)\b", title)
    m_prem = re.match(r"^(?:Tomica\s+Premium\s+)?(?:No\.\s*)?(\d{2})\b", title)
    m_dandy = re.match(r"^(?:Tomica\s+Dandy\s+)?(F?\d{2,3}|D\d+)\b", title)

    if m_no:
        raw_no = m_no.group(1)
        number_str = f"No. {raw_no}"
        number_sort = (1000 + int(raw_no[1:])) if raw_no.startswith("F") else int(raw_no)
    elif m_lv:
        code = m_lv.group(1).upper()
        number_str = code
        dm = re.search(r"\d+", code)
        base = 6500 if code.startswith("LV-N") else 6000
        number_sort = base + (int(dm.group()) if dm else 0)
    elif m_l:
        raw_l = m_l.group(1)
        number_str = raw_l
        number_sort = 2000 + int(raw_l[1:])
    elif m_tl:
        number_str = m_tl.group(1).upper()
        dm = re.search(r"\d+", number_str)
        number_sort = 5500 + (int(dm.group()) if dm else 0)
    elif m_prem and ("Tomica Premium" in cat_set or "Tomica Premium Unlimited" in cat_set):
        number_str = f"P-{m_prem.group(1)}"
        number_sort = 4000 + int(m_prem.group(1))
    elif m_dandy and "Tomica Dandy" in cat_set:
        number_str = f"D-{m_dandy.group(1)}"
        dm = re.search(r"\d+", m_dandy.group(1))
        number_sort = 8000 + (int(dm.group()) if dm else 0)
    else:
        for c in cats:
            mc = re.match(r"^No\.\s*(F?\d+)$", c)
            if mc:
                raw_no = mc.group(1)
                number_str = f"No. {raw_no}"
                number_sort = (1000 + int(raw_no[1:])) if raw_no.startswith("F") else int(raw_no)
                break

    # Classify into 9 clean series buckets
    is_classic = "Classic Tomica" in cat_set or (1 <= number_sort <= 120 and not ("Tomica Premium" in cat_set or "Tomica Limited" in cat_set))
    is_foreign = "Foreign Tomica" in cat_set or number_str.startswith("No. F")
    is_long = "Long Type Tomica" in cat_set or bool(re.match(r"^L\d+$", number_str)) or (121 <= number_sort <= 150)
    is_premium = bool(cat_set & {"Tomica Premium", "Tomica Premium Unlimited", "Tomica Premium RS"})
    is_tlv = bool(cat_set & {"Tomica Limited", "Tomica Limited Vintage", "Tomica Limited Vintage Neo"})
    is_dream = bool(cat_set & {"Dream Tomica", "Disney Motors", "Cars Tomica"})
    is_building = bool(cat_set & {"Tomica Town", "Tomica Town Build City", "Tomica System", "Playsets", "Tomica World Toys", "Plarail"})
    is_special = bool(cat_set & {"Gift Sets", "Event Models", "Tomica Expo", "Tomica Dandy", "Hyper Series Toys"})

    if is_classic:
        if release_year and release_year <= 1983:
            series = "black_box"
            sub_series = "Black Box"
            era_label = "黑盒經典 (1970–1984)"
        else:
            series = "red_white_box"
            sub_series = "Red & White Box"
            era_label = "紅白盒標準 (1984–至今)"
    elif is_foreign:
        series = "blue_box"
        sub_series = "Foreign Tomica"
        era_label = "藍盒外國車 (1976–1988)"
    elif is_long:
        series = "long_tomica"
        sub_series = "Long Type Tomica"
        era_label = "長車系列 (L / No.121–150)"
    elif is_premium:
        series = "premium"
        if "Tomica Premium Unlimited" in cat_set:
            sub_series = "Premium Unlimited"
            era_label = "Premium Unlimited 影視聯名"
        elif "Tomica Premium RS" in cat_set:
            sub_series = "Premium RS"
            era_label = "Premium RS 1/43"
        else:
            sub_series = "Tomica Premium"
            era_label = "Tomica Premium 黑盒高階"
        if not number_str:
            number_str = sub_series
            number_sort = 4500
    elif is_tlv:
        series = "tlv"
        if "Tomica Limited Vintage Neo" in cat_set:
            sub_series = "TLV-NEO"
            era_label = "TLV-NEO (1/64 精細復古)"
        elif "Tomica Limited Vintage" in cat_set:
            sub_series = "TLV"
            era_label = "TLV (1/64 昭和經典)"
        else:
            sub_series = "Tomica Limited"
            era_label = "Tomica Limited (膠胎精裝)"
        if not number_str:
            number_str = sub_series
            number_sort = 6900
    elif is_dream:
        series = "dream_collab"
        if "Disney Motors" in cat_set:
            sub_series = "Disney Motors"
            era_label = "Disney Motors 迪士尼"
        elif "Cars Tomica" in cat_set:
            sub_series = "Cars Tomica"
            era_label = "Cars 閃電麥坤"
        else:
            sub_series = "Dream Tomica"
            era_label = "Dream Tomica 聯名"
        if not number_str:
            number_str = sub_series
            number_sort = 7000
    elif is_building:
        series = "building"
        if "Tomica Town Build City" in cat_set or "Build City" in title:
            sub_series = "Build City"
            era_label = "Build City 建築"
        elif "Tomica System" in cat_set or "Tomica System" in title:
            sub_series = "Tomica System"
            era_label = "Tomica System 道路"
        elif "Plarail" in cat_set or "Plarail" in title:
            sub_series = "Plarail"
            era_label = "Plarail 鐵道連動"
        elif "Tomica Town" in cat_set or "Tomica Town" in title:
            sub_series = "Tomica Town"
            era_label = "Tomica Town 建築"
        else:
            sub_series = "Tomica World & Playsets"
            era_label = "場景與軌道組"
        if not number_str:
            number_str = sub_series
            number_sort = 5000
    else:
        series = "special"
        if "Tomica Dandy" in cat_set:
            sub_series = "Tomica Dandy"
            era_label = "Tomica Dandy (1/43 復古)"
        elif "Hyper Series Toys" in cat_set:
            sub_series = "Hyper Series"
            era_label = "Hyper 特警／救援系列"
        elif "Gift Sets" in cat_set:
            sub_series = "Gift Sets"
            era_label = "Gift Sets 禮盒套組"
        elif "Tomica Expo" in cat_set or "Event Models" in cat_set:
            sub_series = "Event & Expo"
            era_label = "Tomica 博覽會／會場限定"
        else:
            sub_series = "Special"
            era_label = "特別限定款"
        if not number_str:
            number_str = sub_series
            number_sort = 8500

    # Brand
    brand = ""
    for c in cats:
        if c in KNOWN_BRANDS:
            brand = c
            break
    if not brand:
        for b in KNOWN_BRANDS:
            if re.search(r"\b" + re.escape(b) + r"\b", title, re.IGNORECASE):
                brand = b
                break

    # Tags
    tags = sorted({VEHICLE_TAGS[c] for c in cats if c in VEHICLE_TAGS})

    # Gimmicks / Actions
    actions = []
    wt_lower = wt[:3000].lower()
    if "suspension" in wt_lower:
        actions.append("避震懸吊")
    if "doors can be opened" in wt_lower or "opening doors" in wt_lower or "door can be opened" in wt_lower:
        actions.append("車門可開")
    if "hood can be opened" in wt_lower or "bonnet can be opened" in wt_lower:
        actions.append("引擎蓋可開")
    if "rear door" in wt_lower or "trunk can be opened" in wt_lower or "tailgate" in wt_lower:
        actions.append("後車門/尾門可開")
    if "super speed" in wt_lower:
        actions.append("超高速輪")
    if "crane" in wt_lower or "ladder" in wt_lower or "bed can" in wt_lower or "rotates" in wt_lower:
        actions.append("可動機關")

    clean_title = re.sub(r"\s*\(Toy\)\s*$", "", title).strip()

    desc = ""
    m_desc = re.search(r"==\s*Description\s*==\s*(.*?)(?:\n==|$)", wt, re.DOTALL)
    if m_desc:
        raw_d = m_desc.group(1)
        raw_d = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", raw_d)
        raw_d = re.sub(r"\[\[([^\]]+)\]\]", r"\1", raw_d)
        raw_d = re.sub(r"'''?", "", raw_d)
        raw_d = re.sub(r"<[^>]+>", "", raw_d)
        lines = [ln.strip() for ln in raw_d.splitlines() if ln.strip() and not ln.strip().startswith("[[File:")]
        desc = " ".join(lines)[:240]

    wiki_url = "https://tomica.fandom.com/wiki/" + urllib.parse.quote(title.replace(" ", "_"))

    return {
        "id": f"tw-{page['pageid']}",
        "pageid": page["pageid"],
        "number": number_str,
        "numberSort": number_sort,
        "name": clean_title,
        "jpName": jp_name,
        "series": series,
        "subSeries": sub_series,
        "eraLabel": era_label,
        "releaseYear": release_year,
        "releaseDate": release_date,
        "retiredYear": retired_year,
        "retiredDate": retired_date,
        "scale": scale,
        "brand": brand,
        "tags": tags,
        "actions": actions,
        "image": image,
        "description": desc,
        "wikiUrl": wiki_url,
    }


def main():
    # Load existing items to reuse already-fetched core entries when not needing re-fetch
    existing_by_pid = {}
    non_wiki_items = []
    if os.path.exists(OUT_PATH):
        try:
            with open(OUT_PATH, "r", encoding="utf-8") as f:
                old_data = json.load(f)
            for it in old_data.get("items", []):
                if "pageid" in it:
                    existing_by_pid[int(it["pageid"])] = it
                else:
                    non_wiki_items.append(it)
            print(f"Loaded {len(existing_by_pid)} cached Wiki items + {len(non_wiki_items)} official non-Wiki items.", flush=True)
        except Exception as e:
            print(f"Note: could not load existing cache: {e}", flush=True)

    page_source_cats = {}
    print("Listing all category members...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for cat_name, ids in ex.map(fetch_category_ids, CATEGORIES):
            clean_cat = cat_name.replace("_", " ")
            for pid in ids:
                if pid not in page_source_cats:
                    page_source_cats[pid] = set()
                page_source_cats[pid].add(clean_cat)

    # Also catch uncategorized 'No. ' pages (e.g. brand-new 2025-2026 stubs like No. 34 Ferrari F80)
    for pid in fetch_allpages_prefix("No. "):
        if pid not in page_source_cats:
            page_source_cats[pid] = set()

    year_dates = fetch_year_release_dates()

    all_ids = sorted(page_source_cats.keys())
    new_ids = [pid for pid in all_ids if pid not in existing_by_pid]
    print(f"\nTotal unique pages across all {len(CATEGORIES)} categories + 'No. ' scan: {len(all_ids)}", flush=True)
    print(f"Already cached: {len(all_ids) - len(new_ids)} | New pages to fetch: {len(new_ids)}", flush=True)

    fetched_pages = fetch_pages_concurrent(new_ids, workers=5) if new_ids else {}

    items = list(non_wiki_items)
    # Keep existing cached items
    for pid, it in existing_by_pid.items():
        items.append(it)

    # Parse newly fetched pages
    for pid, page in fetched_pages.items():
        item = parse_item(page, page_source_cats.get(pid, set()), year_dates=year_dates)
        if item:
            items.append(item)

    series_order = {
        "black_box": 1,
        "blue_box": 2,
        "red_white_box": 3,
        "long_tomica": 4,
        "building": 5,
        "premium": 6,
        "tlv": 7,
        "dream_collab": 8,
        "special": 9,
    }
    items.sort(
        key=lambda x: (
            series_order.get(x["series"], 99),
            x.get("numberSort", 9999),
            x.get("releaseYear") or 9999,
            x.get("name", ""),
        )
    )

    stats = {}
    with_img = 0
    for it in items:
        s = it["series"]
        stats[s] = stats.get(s, 0) + 1
        if it.get("image"):
            with_img += 1

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    payload = {
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source": "Tomica Wiki (tomica.fandom.com)",
        "total": len(items),
        "withImages": with_img,
        "seriesCounts": stats,
        "items": items,
    }
    # Compact JSON for fast browser load (~2-3 MB)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    size_mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    print(f"\nSaved {len(items)} items ({with_img} with standardized images, {size_mb:.2f} MB) to {OUT_PATH}")
    print("Series breakdown:", json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
