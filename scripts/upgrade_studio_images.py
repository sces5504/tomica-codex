#!/usr/bin/env python3
"""
Upgrade catalog images to clean white-background studio photos:
1. Fetch official Tomytec studio images (TLV, TLV-NEO, Tomicarama Vintage, Tomica Ebbro)
   from minicar.tomytec.co.jp and match LV-/LV-N codes + add Tomica Ebbro & Tomicarama Vintage items.
2. Replace Tomica Wiki '*box.jpg' images with clean non-box car images from each page's image list.
"""

import concurrent.futures
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

CATALOG_PATH = "/Users/roy/Documents/ChatGPT/tomica/data/tomica_catalog.json"
TOMYTEC_API = "https://minicar.tomytec.co.jp/lineup/common/api/product_series_lineup.php"
WIKI_API = "https://tomica.fandom.com/api.php"


def post_tomytec(series_id, page):
    for attempt in range(3):
        try:
            out = subprocess.check_output(
                [
                    "curl", "-sL", "--max-time", "20",
                    "-X", "POST",
                    "-d", f"page={page}&series_id={series_id}",
                    "-A", "TomicaCatalogBuilder/2.0",
                    TOMYTEC_API,
                ],
                timeout=25,
            )
            return json.loads(out.decode("utf-8"))
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return {}


def parse_tomytec_li(html_src):
    items = []
    for li in re.findall(r"<li>(.*?)</li>", html_src, re.DOTALL):
        m_img = re.search(r'<img\s+src="([^"]+)"', li)
        m_h3 = re.search(r"<h3>(.*?)</h3>", li, re.DOTALL)
        m_href = re.search(r'<a\s+href="([^"]+)"', li)
        m_p = re.search(r"<p>(.*?)</p>", li, re.DOTALL)
        if not m_img or not m_h3:
            continue
        img_path = html.unescape(m_img.group(1))
        img_url = img_path if img_path.startswith("http") else ("https://minicar.tomytec.co.jp" + img_path)
        title = html.unescape(re.sub(r"<[^>]+>", "", m_h3.group(1))).strip()
        detail_url = ""
        if m_href:
            href = html.unescape(m_href.group(1))
            detail_url = href if href.startswith("http") else ("https://minicar.tomytec.co.jp" + href)
        spec_txt = html.unescape(re.sub(r"<[^>]+>", "\n", m_p.group(1))) if m_p else ""
        ym = re.search(r"発売時期[：:]\s*(\d{4})年(\d{1,2}月)?", spec_txt)
        rel_year = int(ym.group(1)) if ym else None
        rel_date = f"{ym.group(1)}/{ym.group(2).replace('月','')}" if (ym and ym.group(2)) else (str(rel_year) if rel_year else "")
        sm = re.search(r"スケール[：:]\s*(1/\d+)", spec_txt)
        scale = sm.group(1) if sm else ""
        items.append({
            "title": title,
            "image": img_url,
            "detailUrl": detail_url,
            "releaseYear": rel_year,
            "releaseDate": rel_date,
            "scale": scale,
        })
    return items


def fetch_tomytec_series(series_id, label, max_pages=160):
    all_items = []
    for page in range(1, max_pages + 1):
        data = post_tomytec(series_id, page)
        src = data.get("dblineup_src", "")
        if not src:
            break
        batch = parse_tomytec_li(src)
        all_items.extend(batch)
        if not data.get("btn_flg"):
            break
        if page % 25 == 0:
            print(f"  [Tomytec {label}] page {page}: {len(all_items)} items", flush=True)
    print(f"  [Tomytec {label}] DONE: {len(all_items)} official items", flush=True)
    return all_items


def wiki_query(params):
    params = dict(params)
    params["format"] = "json"
    url = WIKI_API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            out = subprocess.check_output(
                ["curl", "-sL", "--max-time", "25", "-A", "TomicaCatalogBuilder/2.0", url],
                timeout=30,
            )
            return json.loads(out.decode("utf-8"))
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return {}


def find_clean_wiki_images(pageids):
    """For pages whose main image has 'box' in filename, find a clean non-box image from prop=images."""
    page_to_candidate_file = {}
    batches = [pageids[i : i + 45] for i in range(0, len(pageids), 45)]

    def fetch_imgs_batch(batch):
        data = wiki_query({
            "action": "query",
            "pageids": "|".join(str(x) for x in batch),
            "prop": "images",
            "imlimit": "20",
        })
        out = {}
        for pid, p in data.get("query", {}).get("pages", {}).items():
            imgs = [im["title"] for im in p.get("images", [])]
            # Pick first image that looks like a product photo (jpg/png/webp), NOT box, NOT icon/logo/flag
            good = []
            for fn in imgs:
                low = fn.lower()
                if not low.endswith((".jpg", ".jpeg", ".png", ".webp")):
                    continue
                if any(bad in low for bad in ("box", "logo", "flag", "icon", "placeholder", "stub", "wiki", "tomicalogo", "card", "blister", "pack")):
                    continue
                good.append(fn)
            if good:
                out[int(pid)] = good[0]
        return out

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(fetch_imgs_batch, batches):
            page_to_candidate_file.update(res)

    print(f"  Found {len(page_to_candidate_file)} clean non-box candidate files on Wiki", flush=True)

    # Resolve file titles to actual thumbnail URLs
    unique_files = sorted(set(page_to_candidate_file.values()))
    file_to_url = {}
    fbatches = [unique_files[i : i + 45] for i in range(0, len(unique_files), 45)]

    def fetch_url_batch(fbatch):
        data = wiki_query({
            "action": "query",
            "titles": "|".join(fbatch),
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": "420",
        })
        out = {}
        for _, p in data.get("query", {}).get("pages", {}).items():
            ii = p.get("imageinfo", [])
            if ii:
                url = ii[0].get("thumburl") or ii[0].get("url")
                if url:
                    out[p["title"]] = url
        return out

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(fetch_url_batch, fbatches):
            file_to_url.update(res)

    pid_to_url = {}
    for pid, fn in page_to_candidate_file.items():
        if fn in file_to_url:
            pid_to_url[pid] = file_to_url[fn]
    print(f"  Resolved {len(pid_to_url)} clean car image URLs!", flush=True)
    return pid_to_url


def main():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    items = catalog["items"]
    print(f"Loaded {len(items)} items from catalog.", flush=True)

    # Step 1: Fetch Tomytec official studio photos
    print("\n1) Fetching Tomytec official white-background studio photos...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        f_tlv = ex.submit(fetch_tomytec_series, 1, "TLV")
        f_neo = ex.submit(fetch_tomytec_series, 2, "TLV-NEO")
        f_trv = ex.submit(fetch_tomytec_series, 7, "Tomicarama Vintage")
        f_ebbro = ex.submit(fetch_tomytec_series, 17, "Tomica Ebbro")
        tomytec_tlv = f_tlv.result()
        tomytec_neo = f_neo.result()
        tomytec_trv = f_trv.result()
        tomytec_ebbro = f_ebbro.result()

    # Build code -> official studio image map (e.g. LV-N267F -> url, LV-01A -> url)
    lv_map = {}
    for t in tomytec_tlv + tomytec_neo:
        m = re.match(r"^(LV-N?\d+[a-z]?)\b", t["title"], re.IGNORECASE)
        if m:
            code = m.group(1).upper()
            lv_map[code] = t
            # Also store base code without trailing variant letter as fallback
            base = re.sub(r"[A-Z]$", "", code)
            if base not in lv_map:
                lv_map[base] = t

    tomytec_matched = 0
    for it in items:
        num = (it.get("number") or "").upper()
        if num in lv_map:
            it["image"] = lv_map[num]["image"]
            if not it.get("jpName"):
                it["jpName"] = lv_map[num]["title"]
            tomytec_matched += 1
        elif num.startswith("LV-"):
            base = re.sub(r"[A-Z]$", "", num)
            if base in lv_map:
                it["image"] = lv_map[base]["image"]
                tomytec_matched += 1
    print(f"  Matched {tomytec_matched} TLV / TLV-NEO items with official Tomytec studio photos!", flush=True)

    # Add Tomica Ebbro & Tomicarama Vintage (if not already present)
    existing_ids = {it["id"] for it in items}
    added_tomytec = 0

    for idx, t in enumerate(tomytec_ebbro):
        cid = f"tomytec-ebbro-{idx+1}"
        if cid in existing_ids:
            continue
        items.append({
            "id": cid,
            "number": "EBBRO",
            "numberSort": 6950 + idx,
            "name": t["title"],
            "jpName": t["title"],
            "series": "tlv",
            "subSeries": "Tomica Ebbro",
            "eraLabel": "Tomica Ebbro 聯名精裝",
            "releaseYear": t["releaseYear"],
            "releaseDate": t["releaseDate"],
            "retiredYear": None,
            "retiredDate": "",
            "scale": t["scale"] or "1/24",
            "brand": "",
            "tags": ["Tomica Ebbro"],
            "actions": [],
            "image": t["image"],
            "description": "",
            "wikiUrl": t["detailUrl"],
        })
        added_tomytec += 1

    for idx, t in enumerate(tomytec_trv):
        cid = f"tomytec-trv-{idx+1}"
        if cid in existing_ids:
            continue
        items.append({
            "id": cid,
            "number": "TLV Diorama",
            "numberSort": 5200 + idx,
            "name": t["title"],
            "jpName": t["title"],
            "series": "building",
            "subSeries": "Tomicarama Vintage",
            "eraLabel": "Tomicarama Vintage 1/64 建築場景",
            "releaseYear": t["releaseYear"],
            "releaseDate": t["releaseDate"],
            "retiredYear": None,
            "retiredDate": "",
            "scale": t["scale"] or "1/64",
            "brand": "TOMYTEC",
            "tags": ["場景組", "Tomicarama Vintage"],
            "actions": [],
            "image": t["image"],
            "description": "",
            "wikiUrl": t["detailUrl"],
        })
        added_tomytec += 1

    print(f"  Added {added_tomytec} official Tomica Ebbro & Tomicarama Vintage items!", flush=True)

    # Step 2: Replace Wiki '*box.jpg' images with clean non-box car images
    box_pids = [
        int(it["pageid"])
        for it in items
        if it.get("pageid") and it.get("image") and "box" in it["image"].lower() and "tomytec.co.jp" not in it["image"]
    ]
    print(f"\n2) Upgrading {len(box_pids)} Wiki '*box.jpg' images to clean non-box car photos...", flush=True)
    clean_map = find_clean_wiki_images(box_pids)

    swapped = 0
    for it in items:
        pid = it.get("pageid")
        if pid and int(pid) in clean_map:
            it["image"] = clean_map[int(pid)]
            swapped += 1
    print(f"  Swapped {swapped} box photos to clean car photos!", flush=True)

    # Re-sort & save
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

    print(f"\nDONE! Saved {len(items)} items ({with_img} with images). Breakdown: {stats}", flush=True)


if __name__ == "__main__":
    main()
