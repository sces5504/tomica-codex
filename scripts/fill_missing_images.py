#!/usr/bin/env python3
"""
Find fallback images (box art, gallery photos, or Wiki file search matches)
for items in data/tomica_catalog.json that currently have no image.
"""

import json
import re
import subprocess
import time
import urllib.parse

CATALOG_PATH = "/Users/roy/Documents/ChatGPT/tomica/data/tomica_catalog.json"
WIKI_API = "https://tomica.fandom.com/api.php"


def wiki_query(params):
    params = dict(params)
    params["format"] = "json"
    url = WIKI_API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            out = subprocess.check_output(
                ["curl", "-sL", "--max-time", "20", "-A", "TomicaCatalogBuilder/2.0", url],
                timeout=25,
            )
            return json.loads(out.decode("utf-8"))
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return {}


def main():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    items = catalog["items"]
    missing = [it for it in items if not it.get("image")]
    print(f"Total missing images: {len(missing)}", flush=True)

    # 1) Query prop=images for all missing pageids (including box art!)
    pids = [int(it["pageid"]) for it in missing if it.get("pageid")]
    pid_to_file = {}
    for i in range(0, len(pids), 40):
        batch = pids[i : i + 40]
        data = wiki_query({
            "action": "query",
            "pageids": "|".join(str(x) for x in batch),
            "prop": "images",
            "imlimit": "20",
        })
        for pid, p in data.get("query", {}).get("pages", {}).items():
            imgs = [im["title"] for im in p.get("images", [])]
            good = []
            for fn in imgs:
                low = fn.lower()
                if not low.endswith((".jpg", ".jpeg", ".png", ".webp")):
                    continue
                if any(bad in low for bad in ("logo", "flag", "icon", "placeholder", "stub", "wiki", "disambig")):
                    continue
                good.append(fn)
            if good:
                # Prefer non-box first, otherwise take box art!
                non_box = [g for g in good if "box" not in g.lower()]
                pid_to_file[int(pid)] = non_box[0] if non_box else good[0]

    print(f"Found {len(pid_to_file)} images directly on missing pages", flush=True)

    # Resolve file titles to URLs
    file_to_url = {}
    files = sorted(set(pid_to_file.values()))
    for i in range(0, len(files), 40):
        batch = files[i : i + 40]
        data = wiki_query({
            "action": "query",
            "titles": "|".join(batch),
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": "420",
        })
        for _, p in data.get("query", {}).get("pages", {}).items():
            ii = p.get("imageinfo", [])
            if ii:
                u = ii[0].get("thumburl") or ii[0].get("url")
                if u:
                    file_to_url[p["title"]] = u

    filled_page = 0
    for it in missing:
        pid = it.get("pageid")
        if pid and int(pid) in pid_to_file:
            fn = pid_to_file[int(pid)]
            if fn in file_to_url:
                it["image"] = file_to_url[fn]
                filled_page += 1

    # 2) For any still missing, search Wiki File namespace (ns=6) by cleaned name
    still_missing = [it for it in items if not it.get("image")]
    print(f"Filled from page images: {filled_page}. Still missing: {len(still_missing)}", flush=True)

    filled_search = 0
    for it in still_missing:
        q = re.sub(r"\([^)]*\)", "", it["name"]).strip()
        q = re.sub(r"^No\.\s*F?\d+\s*", "", q).strip()
        if len(q) < 4:
            continue
        data = wiki_query({
            "action": "query",
            "list": "search",
            "srsearch": q,
            "srnamespace": "6",
            "srlimit": "5",
        })
        hits = data.get("query", {}).get("search", [])
        cand = None
        for h in hits:
            t = h["title"]
            low = t.lower()
            if not low.endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            if any(bad in low for bad in ("logo", "flag", "icon", "placeholder", "stub", "wiki")):
                continue
            cand = t
            break
        if cand:
            info = wiki_query({
                "action": "query",
                "titles": cand,
                "prop": "imageinfo",
                "iiprop": "url",
                "iiurlwidth": "420",
            })
            for _, p in info.get("query", {}).get("pages", {}).items():
                ii = p.get("imageinfo", [])
                if ii:
                    u = ii[0].get("thumburl") or ii[0].get("url")
                    if u:
                        it["image"] = u
                        filled_search += 1
                        break

    final_missing = [it for it in items if not it.get("image")]
    with_img = len(items) - len(final_missing)
    catalog["withImages"] = with_img
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, separators=(",", ":"))

    print(f"Filled via Wiki file search: {filled_search}")
    print(f"Final coverage: {with_img}/{len(items)} ({with_img/len(items)*100:.2f}%), remaining missing: {len(final_missing)}")
    for m in final_missing[:15]:
        print(f"  Still missing: {m['series']} | {m['number']} | {m['name']}")


if __name__ == "__main__":
    main()
