---
name: update-tomica-catalog
description: >-
  Sync newly released Tomica vehicles, Tomica Town buildings, TLV/TLV-NEO, and
  Premium models into Tomica Codex without breaking the web app, then validate
  and deploy to GitHub Pages. Use when updating the catalog with new releases,
  refreshing Tomytec studio images, or adding specific newly announced models.
---

# Update Tomica Codex Catalog

Safely add new Tomica releases to `data/tomica_catalog.json`, verify zero regressions, and deploy to `sces5504/tomica-codex` (GitHub Pages).

## Hard Guardrails

- **Data-only scope**: Edit `data/tomica_catalog.json` only. Leave `index.html`, `styles.css`, and `app.js` untouched unless the user explicitly asks for UI changes.
- **External image URLs only**: Reference images via HTTPS URLs (`static.wikia.nocookie.net` or `minicar.tomytec.co.jp`). Never download or commit image binaries into the repository.
- **Green gate before commit**: `python3 scripts/validate_catalog.py` must exit `0` before any `git commit` or `git push`.

## Workflow

### 1. Pull latest repo state
Run `git status` and `git pull --ff-only origin main` to start from a clean `main` branch. Record the current item count from `data/tomica_catalog.json` (`total`).

### 2. Sync new releases
Choose the branch that fits the user's request:

- **Full incremental sync (default)** — Run the four pipeline scripts in order (requires network access, so use `BypassSandbox: true` for these fetch commands):
  1. `python3 scripts/fetch_tomica_data.py` — incrementally fetches only new pages across all 26 Tomica Wiki categories (including `2024–2026_Tomica`) plus uncategorized `No. ` pages and year-table release dates.
  2. `python3 scripts/sync_takaratomy_official.py` — syncs the live active `No. 1–150` lineup directly from Takara Tomy Japan (`takaratomy.co.jp`), upgrading active models with official white-background studio photos and adding brand-new releases not yet on Wiki.
  3. `python3 scripts/upgrade_studio_images.py` — pulls latest official white-background studio photos from `minicar.tomytec.co.jp` (TLV, TLV-NEO, Tomicarama Vintage, Tomica Ebbro) and swaps Wiki `*box.jpg` thumbnails to clean car photos.
  4. `python3 scripts/fill_missing_images.py` — fills any remaining missing images from Wiki page attachments or file search.

- **Manual single-model addition** — If the user names specific newly announced models not yet on Tomica Wiki or Tomytec, append entries matching the **Item Schema** below, update `total`, `withImages`, `seriesCounts`, and `generatedAt`, and save compact JSON (`separators=(",", ":")`).

**Done when**: New items are present in `data/tomica_catalog.json` and `total` is `>=` the previous count.

### 3. Validate catalog & site integrity (Mandatory Gate)
Run inside the sandbox:
```bash
python3 scripts/validate_catalog.py
```
This checks JSON validity, required fields, duplicate IDs, valid `series` keys, no `LV-*` misclassified as `long_tomica`, no `Tomica YYYY` year-index pages, `>= 98%` image coverage, non-regression count, and zero committed image binaries.

If validation fails, fix the data issue (or revert with `git checkout -- data/tomica_catalog.json`) and re-run until it prints `PASS`.

### 4. Smoke-test in local browser
Serve the workspace (`python3 -m http.server 8765`) and open `http://localhost:8765` in the browser:
- Confirm zero console errors.
- Confirm the header total count matches `validate_catalog.py`.
- Search for at least one newly added model and confirm its card image and detail modal render cleanly.

### 5. Commit, push & verify GitHub Pages
Stage only `data/tomica_catalog.json` (plus any script changes if explicitly requested), commit with a clear summary of how many new items were added, and push to `origin main`:
```bash
git add data/tomica_catalog.json
git commit -m "Update catalog: +N new Tomica releases (YYYY-MM)"
git push origin main
```
Report to the user:
- Exact count of newly added items (with a short highlight list of new models)
- Final total count and image coverage percentage
- Live URL: `https://sces5504.github.io/tomica-codex/`

## Item Schema Reference

Every object in `data/tomica_catalog.json` → `items[]` uses these fields:

| Field | Type | Rules |
| :--- | :--- | :--- |
| `id` | string | Unique ID (`tw-<pageid>`, `tomytec-<line>-<n>`, or `manual-<slug>`) |
| `number` | string | Display badge (`No. 1`, `No. F1`, `No. 121`, `LV-N300a`, `P-01`, `Tomica Town`, etc.) |
| `numberSort` | int | Sort key: `1–120` regular, `121–150` long, `1001–1070` F-series, `2001+` L-series, `4000+` Premium, `5000+` buildings, `5500–6999` Limited/TLV/Ebbro, `7000+` Dream/Collab, `8000+` Special |
| `name` | string | English or primary display name |
| `jpName` | string | Original Japanese name (optional `""`) |
| `series` | string | Must be one of: `black_box`, `blue_box`, `red_white_box`, `long_tomica`, `building`, `premium`, `tlv`, `dream_collab`, `special` |
| `subSeries` | string | Sub-filter label (e.g. `Red & White Box`, `TLV-NEO`, `Tomica Town`, `Build City`, `Tomica Premium`) |
| `eraLabel` | string | Chinese era badge label shown in modal & cards |
| `releaseYear` | int\|null | 4-digit release year |
| `releaseDate` | string | Human-readable date string |
| `retiredYear` | int\|null | 4-digit retirement year or `null` |
| `retiredDate` | string | Human-readable date string or `""` |
| `scale` | string | e.g. `"1/64"` or `""` |
| `brand` | string | Automaker or theme brand (e.g. `"Toyota"`, `"Nissan"`, `"TOMYTEC"`) |
| `tags` | string[] | Chinese tags used by filter dropdown (`"警車"`, `"跑車"`, `"TLV-NEO"`, `"場景組"`, etc.) |
| `actions` | string[] | Gimmicks (`"避震懸吊"`, `"車門可開"`, `"引擎蓋可開"`, `"可動機關"`) |
| `image` | string\|null | External HTTPS image URL (`static.wikia.nocookie.net` or `minicar.tomytec.co.jp`) |
| `description` | string | Short description |
| `wikiUrl` | string | Official or Wiki reference URL |
