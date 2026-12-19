/* TOMICA Complete Catalog (1970–2026) — Bilingual (ZH / EN) */

const STORAGE_KEY = "tomica_collector_state_v1";
const LANG_KEY = "tomica_lang_v1";
const THEME_KEY = "tomica_theme_v1";
const PAGE_SIZE = 60;
const WIKI_API = "https://tomica.fandom.com/api.php";

const galleryCache = new Map();

const SERIES_ORDER = {
  black_box: 1,
  blue_box: 2,
  red_white_box: 3,
  long_tomica: 4,
  building: 5,
  premium: 6,
  tlv: 7,
  dream_collab: 8,
  special: 9,
};

const I18N = {
  zh: {
    pageTitle: "TOMICA 全圖鑑 1970–2026｜歷代小汽車與建築場景收藏系統",
    siteTitle: "全圖鑑",
    siteSubtitle: "歷代黑盒・藍盒・紅白盒・長車・建築場景・Premium・TLV・聯名・限定全收錄",
    ownedLabel: "已收藏",
    wishLabel: "願望清單",
    tab_all: "全部圖鑑",
    tab_black_box: "黑盒經典",
    tab_blue_box: "藍盒外國車",
    tab_red_white_box: "紅白盒標準",
    tab_long_tomica: "長車系列",
    tab_building: "建築與場景",
    tab_premium: "Premium 高階",
    tab_tlv: "Limited / TLV",
    tab_dream_collab: "聯名與角色",
    tab_special: "禮盒・限定・Dandy",
    searchPlaceholder: "搜尋編號 (No. 1 / F1 / LV-N01)、車名（英／日文）、品牌或建築...",
    filterBtn: "篩選",
    allSubSeries: "所有子系列",
    allDecades: "所有年代",
    allBrands: "所有品牌",
    allTags: "所有類型",
    statusAll: "全部狀態",
    statusOwned: "✓ 已收藏",
    statusWish: "★ 願望清單",
    statusUnowned: "⬜ 尚未收藏",
    sortNumber: "編號順序 (No.1→150)",
    sortYearAsc: "發售年份 (舊→新)",
    sortYearDesc: "發售年份 (新→舊)",
    sortName: "名稱 (A–Z)",
    viewGrid: "卡片",
    viewLineage: "歷代編號表",
    resetFilters: "重設所有篩選",
    emptyTitle: "找不到符合條件的 Tomica 款式",
    emptySub: "試試調整關鍵字或清除篩選條件。",
    showAll: "顯示全部圖鑑",
    loadMore: "載入更多款式",
    noImage: "暫無標準圖片",
    imgError: "圖片載入失敗",
    cardOwned: "✓ 已收藏",
    cardAddOwn: "+ 收藏",
    cardWished: "★ 願望中",
    cardAddWish: "☆ 願望",
    modalOwnedActive: "✓ 已在收藏清單中",
    modalOwnedBtn: "✓ 標記已收藏",
    modalWishActive: "★ 已在願望清單",
    modalWishBtn: "★ 加入願望清單",
    specRelease: "發售日期",
    specRetired: "停產／改代",
    specScale: "比例 (Scale)",
    specActions: "可動機關",
    unknownDate: "未詳",
    unknownYear: "年代未詳",
    descHeading: "簡介與特色",
    galleryHeading: "更多照片與外盒照",
    notesLabel: "我的收藏筆記（購入價格、盒況、擺放位置等）",
    notesPlaceholder: "例如：2024 年東京購入、盒況九成新、放在展示櫃...",
    linkSource: "官方／Wiki 原頁 ↗",
    linkGoogle: "Google 圖片搜尋 ↗",
    linkYahoo: "日拍行情參考 ↗",
    footerDisclaimer: "本網站為非營利粉絲整理之非官方圖鑑專案（Tomica Codex），與 TAKARA TOMY / TOMYTEC 無任何官方關聯。所有商標、車款名稱與外部連結圖片之版權均歸原權利人所有。",
    footerSources: "資料來源：",
    resultsFmt: (shown, total) => `顯示 ${shown.toLocaleString()} 款（全圖鑑共 ${total.toLocaleString()} 款）`,
    lineageTitleFmt: (num, cnt) => `${num} 歷代演變（共 ${cnt} 代）`,
    lineageGroupCount: (cnt) => `共 ${cnt} 代／款`,
    lineageOwnedFmt: (own, tot) => `已收藏 ${own} / ${tot}`,
    seriesLabels: {
      black_box: "黑盒經典 (1970–1984)",
      blue_box: "藍盒外國車 (1976–1988)",
      red_white_box: "紅白盒標準 (1984–至今)",
      long_tomica: "長車系列 (L / No.121–150)",
      building: "建築與場景 (Tomica Town / Plarail)",
      premium: "Premium 高階系列",
      tlv: "Limited / TLV 復古精裝",
      dream_collab: "聯名與角色 (Dream / Disney / Cars)",
      special: "禮盒・限定・Dandy・特警",
    },
  },
  en: {
    pageTitle: "TOMICA Complete Catalog 1970–2026",
    siteTitle: "Complete Catalog",
    siteSubtitle: "Black Box · Blue Box · Red & White · Long · Tomica Town · Premium · TLV · Collab · Special",
    ownedLabel: "Owned",
    wishLabel: "Wishlist",
    tab_all: "All Items",
    tab_black_box: "Black Box",
    tab_blue_box: "Blue Box",
    tab_red_white_box: "Red & White",
    tab_long_tomica: "Long Tomica",
    tab_building: "Buildings & Town",
    tab_premium: "Premium",
    tab_tlv: "Limited / TLV",
    tab_dream_collab: "Dream & Collab",
    tab_special: "Special & Vintage",
    searchPlaceholder: "Search number (No. 1 / F1 / LV-N01), model name, brand, or building...",
    filterBtn: "Filters",
    allSubSeries: "All Sub-series",
    allDecades: "All Decades",
    allBrands: "All Brands",
    allTags: "All Types",
    statusAll: "All Status",
    statusOwned: "✓ Owned",
    statusWish: "★ Wishlist",
    statusUnowned: "⬜ Not Owned",
    sortNumber: "By Number (No.1→150)",
    sortYearAsc: "Release Year (Oldest)",
    sortYearDesc: "Release Year (Newest)",
    sortName: "Name (A–Z)",
    viewGrid: "Grid",
    viewLineage: "By Number",
    resetFilters: "Reset Filters",
    emptyTitle: "No matching Tomica items found",
    emptySub: "Try adjusting your search keywords or clearing active filters.",
    showAll: "Show All Items",
    loadMore: "Load More",
    noImage: "No studio image",
    imgError: "Image unavailable",
    cardOwned: "✓ Owned",
    cardAddOwn: "+ Own",
    cardWished: "★ Wished",
    cardAddWish: "☆ Wish",
    modalOwnedActive: "✓ In My Collection",
    modalOwnedBtn: "✓ Mark as Owned",
    modalWishActive: "★ On My Wishlist",
    modalWishBtn: "★ Add to Wishlist",
    specRelease: "Release Date",
    specRetired: "Retired",
    specScale: "Scale",
    specActions: "Features",
    unknownDate: "Unknown",
    unknownYear: "Unknown Year",
    descHeading: "Description",
    galleryHeading: "More Photos & Box Art",
    notesLabel: "My Collector Notes (price, box condition, display shelf, etc.)",
    notesPlaceholder: "e.g. Bought in Tokyo 2024, mint with box...",
    linkSource: "Official / Wiki Page ↗",
    linkGoogle: "Google Images ↗",
    linkYahoo: "Yahoo Auctions JP ↗",
    footerDisclaimer: "Tomica Codex is an unofficial, non-commercial fan-made catalog project and is not affiliated with or endorsed by TAKARA TOMY or TOMYTEC. All trademarks, product names, and externally linked images belong to their respective owners.",
    footerSources: "Data Sources: ",
    resultsFmt: (shown, total) => `Showing ${shown.toLocaleString()} of ${total.toLocaleString()} items`,
    lineageTitleFmt: (num, cnt) => `${num} Generation Lineage (${cnt} models)`,
    lineageGroupCount: (cnt) => `${cnt} models`,
    lineageOwnedFmt: (own, tot) => `Owned ${own} / ${tot}`,
    seriesLabels: {
      black_box: "Black Box Classic (1970–1984)",
      blue_box: "Foreign Blue Box (1976–1988)",
      red_white_box: "Red & White Box (1984–Present)",
      long_tomica: "Long Type Tomica (L / No.121–150)",
      building: "Buildings & Dioramas (Tomica Town / Plarail)",
      premium: "Tomica Premium Series",
      tlv: "Tomica Limited & TLV (1/64)",
      dream_collab: "Dream Tomica / Disney / Cars",
      special: "Gift Sets / Expo / Dandy / Hyper",
    },
  },
};

const TAG_EN = {
  "警車": "Police",
  "消防車": "Fire Engine",
  "救護車": "Ambulance",
  "巴士": "Bus",
  "卡車": "Truck",
  "工程車": "Construction",
  "緊急車輛": "Emergency",
  "賽車": "Racing",
  "跑車": "Sports Car",
  "計程車": "Taxi",
  "鐵道列車": "Train",
  "機車": "Motorcycle",
  "航空器": "Aircraft",
  "軍用車": "Military",
  "農用車": "Agricultural",
  "廂型車": "Van",
  "休旅車": "SUV",
  "輕自動車": "Kei Car",
  "場景組": "Playset",
  "Plarail 鐵道": "Plarail",
  "Cars 閃電麥坤": "Cars Tomica",
  "禮盒套組": "Gift Set",
  "會場限定": "Event Model",
  "Tomica 博覽會": "Tomica Expo",
  "Hyper 特警": "Hyper Series",
};

const ACTION_EN = {
  "避震懸吊": "Suspension",
  "車門可開": "Opening Doors",
  "引擎蓋可開": "Opening Hood",
  "後車門/尾門可開": "Opening Rear Door",
  "超高速輪": "Super Speed",
  "可動機關": "Movable Parts",
};

function detectDefaultLang() {
  const saved = localStorage.getItem(LANG_KEY);
  if (saved === "zh" || saved === "en") return saved;
  const langs =
    Array.isArray(navigator.languages) && navigator.languages.length
      ? navigator.languages
      : [navigator.language || "en"];
  return langs.some((l) => /^zh\b/i.test(l)) ? "zh" : "en";
}

const state = {
  lang: detectDefaultLang(),
  theme: localStorage.getItem(THEME_KEY) === "dark" ? "dark" : "light",
  allItems: [],
  filteredItems: [],
  renderedCount: 0,
  lineageGroups: [],
  lineageRenderedCount: 0,
  series: "all",
  subSeries: "all",
  search: "",
  decade: "all",
  brand: "all",
  tag: "all",
  status: "all",
  sort: "number",
  viewMode: "grid",
  activeModalId: null,
  modalPhotos: [],
  modalPhotoIndex: 0,
  user: {
    owned: {},
    wishlist: {},
    notes: {},
  },
};

function applyTheme() {
  document.documentElement.setAttribute("data-theme", state.theme);
}

function t(key) {
  return I18N[state.lang][key] ?? I18N.zh[key] ?? key;
}

function translateTag(tag) {
  return state.lang === "en" ? (TAG_EN[tag] || tag) : tag;
}

function translateAction(act) {
  return state.lang === "en" ? (ACTION_EN[act] || act) : act;
}

function getEraLabel(item) {
  if (state.lang === "en") {
    return I18N.en.seriesLabels[item.series] || item.subSeries || "";
  }
  return item.eraLabel || I18N.zh.seriesLabels[item.series] || "";
}

// ---------------- LocalStorage State ----------------
function loadUserState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      state.user = {
        owned: parsed.owned || {},
        wishlist: parsed.wishlist || {},
        notes: parsed.notes || {},
      };
    }
  } catch (e) {
    console.warn("Failed to load collector state:", e);
  }
}

function saveUserState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.user));
  } catch {
    // ignore quota errors
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function buildSearchIndex(item) {
  item._search = [
    item.number,
    item.name,
    item.jpName,
    item.brand,
    item.subSeries,
    item.eraLabel,
    item.releaseYear ? String(item.releaseYear) : "",
    ...(item.tags || []),
    ...(item.tags || []).map((tg) => TAG_EN[tg] || ""),
    ...(item.actions || []),
  ]
    .join(" ")
    .toLowerCase();
}

// ---------------- Language Application ----------------
function applyLanguage() {
  document.documentElement.lang = state.lang === "en" ? "en" : "zh-Hant";
  document.title = t("pageTitle");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (typeof I18N[state.lang][k] === "string") {
      el.textContent = I18N[state.lang][k];
    }
  });

  document.getElementById("searchInput").placeholder = t("searchPlaceholder");
  document.getElementById("modalNotesInput").placeholder = t("notesPlaceholder");

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === state.lang);
  });

  if (state.allItems.length > 0) {
    populateFilterDropdowns();
    populateSubSeriesFilter();
    applyFilters();
    if (state.activeModalId) {
      const item = state.allItems.find((x) => x.id === state.activeModalId);
      if (item) renderModalContent(item);
    }
  }
}

// ---------------- Data Loading & Filter Setup ----------------
async function init() {
  applyTheme();
  loadUserState();
  applyLanguage();

  try {
    const res = await fetch("data/tomica_catalog.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.allItems = data.items || [];
    state.allItems.forEach(buildSearchIndex);
  } catch (err) {
    document.getElementById("resultsSummary").textContent =
      state.lang === "en"
        ? "Failed to load data/tomica_catalog.json. Please open via local HTTP server."
        : "無法載入 data/tomica_catalog.json，請透過本地伺服器開啟本頁面。";
    console.error(err);
    return;
  }

  populateFilterDropdowns();
  populateSubSeriesFilter();
  updateSeriesCounts();
  updateHeaderStats();
  bindEvents();
  applyFilters();
}

function populateFilterDropdowns() {
  const brandCounts = {};
  const tagCounts = {};
  for (const item of state.allItems) {
    if (item.brand) brandCounts[item.brand] = (brandCounts[item.brand] || 0) + 1;
    for (const tg of item.tags || []) {
      tagCounts[tg] = (tagCounts[tg] || 0) + 1;
    }
  }

  const brandSel = document.getElementById("brandFilter");
  const curBrand = state.brand;
  brandSel.innerHTML = `<option value="all">${escapeHtml(t("allBrands"))}</option>`;
  Object.entries(brandCounts)
    .sort((a, b) => b[1] - a[1])
    .forEach(([brand, count]) => {
      const opt = document.createElement("option");
      opt.value = brand;
      opt.textContent = `${brand} (${count})`;
      brandSel.appendChild(opt);
    });
  brandSel.value = curBrand;

  const tagSel = document.getElementById("tagFilter");
  const curTag = state.tag;
  tagSel.innerHTML = `<option value="all">${escapeHtml(t("allTags"))}</option>`;
  Object.entries(tagCounts)
    .sort((a, b) => b[1] - a[1])
    .forEach(([tag, count]) => {
      const opt = document.createElement("option");
      opt.value = tag;
      opt.textContent = `${translateTag(tag)} (${count})`;
      tagSel.appendChild(opt);
    });
  tagSel.value = curTag;
}

function populateSubSeriesFilter() {
  const sel = document.getElementById("subSeriesFilter");
  const counts = {};
  for (const item of state.allItems) {
    if (state.series !== "all" && item.series !== state.series) continue;
    if (item.subSeries) counts[item.subSeries] = (counts[item.subSeries] || 0) + 1;
  }
  sel.innerHTML = `<option value="all">${escapeHtml(t("allSubSeries"))}</option>`;
  Object.entries(counts)
    .sort((a, b) => b[1] - a[1])
    .forEach(([sub, count]) => {
      const opt = document.createElement("option");
      opt.value = sub;
      opt.textContent = `${sub} (${count})`;
      sel.appendChild(opt);
    });
  if (!counts[state.subSeries]) state.subSeries = "all";
  sel.value = state.subSeries;
}

function updateSeriesCounts() {
  const counts = {
    all: state.allItems.length,
    black_box: 0,
    blue_box: 0,
    red_white_box: 0,
    long_tomica: 0,
    building: 0,
    premium: 0,
    tlv: 0,
    dream_collab: 0,
    special: 0,
  };
  for (const it of state.allItems) {
    if (counts[it.series] !== undefined) counts[it.series]++;
  }
  document.querySelectorAll("[data-count]").forEach((el) => {
    const k = el.getAttribute("data-count");
    el.textContent = (counts[k] || 0).toLocaleString();
  });
}

function updateHeaderStats() {
  const total = state.allItems.length;
  const owned = Object.keys(state.user.owned).filter((id) => state.user.owned[id]).length;
  const wish = Object.keys(state.user.wishlist).filter((id) => state.user.wishlist[id]).length;
  document.getElementById("totalCount").textContent = total.toLocaleString();
  document.getElementById("ownedCount").textContent = owned.toLocaleString();
  document.getElementById("wishCount").textContent = wish.toLocaleString();
  const pct = total > 0 ? Math.min(100, (owned / total) * 100) : 0;
  document.getElementById("ownedProgress").style.width = `${pct.toFixed(1)}%`;
}

// ---------------- Filtering & Sorting ----------------
function applyFilters() {
  const q = state.search.trim().toLowerCase();

  let list = state.allItems.filter((item) => {
    if (state.series !== "all" && item.series !== state.series) return false;
    if (state.subSeries !== "all" && item.subSeries !== state.subSeries) return false;
    if (state.decade !== "all") {
      const d = Number(state.decade);
      if (!item.releaseYear || item.releaseYear < d || item.releaseYear >= d + 10) return false;
    }
    if (state.brand !== "all" && item.brand !== state.brand) return false;
    if (state.tag !== "all" && !(item.tags || []).includes(state.tag)) return false;

    if (state.status === "owned" && !state.user.owned[item.id]) return false;
    if (state.status === "wishlist" && !state.user.wishlist[item.id]) return false;
    if (state.status === "unowned" && state.user.owned[item.id]) return false;

    if (q) {
      const note = (state.user.notes[item.id] || "").toLowerCase();
      if (!(item._search || "").includes(q) && !note.includes(q)) return false;
    }
    return true;
  });

  list.sort((a, b) => {
    if (state.sort === "year_asc") {
      return (a.releaseYear || 9999) - (b.releaseYear || 9999) || a.numberSort - b.numberSort;
    }
    if (state.sort === "year_desc") {
      return (b.releaseYear || 0) - (a.releaseYear || 0) || a.numberSort - b.numberSort;
    }
    if (state.sort === "name") {
      return a.name.localeCompare(b.name);
    }
    return (
      (SERIES_ORDER[a.series] || 99) - (SERIES_ORDER[b.series] || 99) ||
      a.numberSort - b.numberSort ||
      (a.releaseYear || 9999) - (b.releaseYear || 9999) ||
      a.name.localeCompare(b.name)
    );
  });

  state.filteredItems = list;
  state.renderedCount = 0;

  const isFiltered =
    state.series !== "all" ||
    state.subSeries !== "all" ||
    state.search.trim() !== "" ||
    state.decade !== "all" ||
    state.brand !== "all" ||
    state.tag !== "all" ||
    state.status !== "all";

  document.getElementById("btnResetFilters").hidden = !isFiltered;
  document.getElementById("resultsSummary").textContent = t("resultsFmt")(list.length, state.allItems.length);
  updateMobileFilterBadge();

  renderCurrentView();
}

function updateMobileFilterBadge() {
  const badge = document.getElementById("activeFilterBadge");
  if (!badge) return;
  let active = 0;
  if (state.subSeries !== "all") active++;
  if (state.decade !== "all") active++;
  if (state.brand !== "all") active++;
  if (state.tag !== "all") active++;
  if (state.status !== "all") active++;
  if (state.sort !== "number") active++;
  if (state.viewMode !== "grid") active++;
  badge.hidden = active === 0;
  badge.textContent = String(active);
}

function renderCurrentView() {
  const grid = document.getElementById("catalogGrid");
  const lineage = document.getElementById("lineageView");
  const empty = document.getElementById("emptyState");
  const loadMoreWrap = document.getElementById("loadMoreSentinel");

  grid.innerHTML = "";
  lineage.innerHTML = "";

  if (state.filteredItems.length === 0) {
    grid.hidden = true;
    lineage.hidden = true;
    loadMoreWrap.hidden = true;
    empty.hidden = false;
    return;
  }

  empty.hidden = true;

  if (state.viewMode === "lineage") {
    grid.hidden = true;
    lineage.hidden = false;
    renderLineageView();
  } else {
    lineage.hidden = true;
    grid.hidden = false;
    renderMoreCards();
  }
}

function createCardElement(item) {
  const isOwned = !!state.user.owned[item.id];
  const isWish = !!state.user.wishlist[item.id];
  const imgSrc = item.image || "";

  const card = document.createElement("article");
  card.className = `card${isOwned ? " is-owned" : ""}`;
  card.dataset.id = item.id;

  const metaTags = [];
  if (item.brand) metaTags.push(item.brand);
  if (item.scale) metaTags.push(item.scale);
  if (item.series === "building" && item.subSeries) metaTags.push(item.subSeries);
  else if (item.tags && item.tags[0]) metaTags.push(translateTag(item.tags[0]));

  card.innerHTML = `
    <div class="card-era-strip era-${escapeHtml(item.series)}"></div>
    <div class="card-media">
      <span class="card-number-badge badge-${escapeHtml(item.series)}">${escapeHtml(item.number || item.subSeries)}</span>
      ${item.releaseYear ? `<span class="card-year-badge">${item.releaseYear}</span>` : ""}
      ${
        imgSrc
          ? `<img src="${escapeHtml(imgSrc)}" alt="${escapeHtml(item.name)}" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.hidden=false;" /><div class="img-placeholder" hidden>${escapeHtml(t("imgError"))}</div>`
          : `<div class="img-placeholder">${escapeHtml(t("noImage"))}</div>`
      }
    </div>
    <div class="card-body">
      <h3 class="card-title">${escapeHtml(item.name)}</h3>
      <p class="card-jp">${escapeHtml(item.jpName || getEraLabel(item))}</p>
      <div class="card-meta-row">
        ${metaTags.slice(0, 3).map((tg) => `<span class="mini-tag">${escapeHtml(tg)}</span>`).join("")}
      </div>
    </div>
    <div class="card-footer">
      <button class="card-act-btn ${isOwned ? "active-owned" : ""}" data-action="owned" data-id="${escapeHtml(item.id)}">
        ${escapeHtml(isOwned ? t("cardOwned") : t("cardAddOwn"))}
      </button>
      <button class="card-act-btn ${isWish ? "active-wish" : ""}" data-action="wish" data-id="${escapeHtml(item.id)}">
        ${escapeHtml(isWish ? t("cardWished") : t("cardAddWish"))}
      </button>
    </div>
  `;

  return card;
}

function renderMoreCards() {
  const grid = document.getElementById("catalogGrid");
  const loadMoreWrap = document.getElementById("loadMoreSentinel");
  const nextSlice = state.filteredItems.slice(state.renderedCount, state.renderedCount + PAGE_SIZE);

  const frag = document.createDocumentFragment();
  nextSlice.forEach((item, idx) => {
    const el = createCardElement(item);
    el.style.animationDelay = `${Math.min(idx * 16, 220)}ms`;
    frag.appendChild(el);
  });
  grid.appendChild(frag);
  state.renderedCount += nextSlice.length;

  loadMoreWrap.hidden = state.renderedCount >= state.filteredItems.length;
}

function renderLineageView() {
  const container = document.getElementById("lineageView");
  const groups = new Map();

  for (const item of state.filteredItems) {
    const key =
      item.number && item.numberSort < 4500
        ? item.number
        : `${I18N[state.lang].seriesLabels[item.series]?.split(" ")[0] || item.series}｜${item.subSeries || ""}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  }

  state.lineageGroups = [...groups.entries()].sort((a, b) => {
    const sa = a[1][0].numberSort;
    const sb = b[1][0].numberSort;
    return sa - sb || a[0].localeCompare(b[0]);
  });
  state.lineageRenderedCount = 0;
  container.innerHTML = "";
  renderMoreLineageGroups();
}

function renderMoreLineageGroups() {
  const container = document.getElementById("lineageView");
  const loadMoreWrap = document.getElementById("loadMoreSentinel");
  const slice = state.lineageGroups.slice(state.lineageRenderedCount, state.lineageRenderedCount + 40);

  const frag = document.createDocumentFragment();
  for (const [label, items] of slice) {
    items.sort((a, b) => (a.releaseYear || 9999) - (b.releaseYear || 9999));
    const ownedInGroup = items.filter((i) => state.user.owned[i.id]).length;

    const section = document.createElement("section");
    section.className = "lineage-group";
    section.innerHTML = `
      <div class="lineage-group-header">
        <h3>
          <span class="card-number-badge badge-${escapeHtml(items[0].series)}" style="position:static">${escapeHtml(label)}</span>
          <span>${escapeHtml(t("lineageGroupCount")(items.length))}</span>
        </h3>
        <span style="font-size:12px;color:var(--ink-muted)">${escapeHtml(t("lineageOwnedFmt")(ownedInGroup, items.length))}</span>
      </div>
      <div class="lineage-row">
        ${items
          .slice(0, 60)
          .map((it) => {
            const img = it.image || "";
            const owned = !!state.user.owned[it.id];
            return `
            <div class="lineage-chip ${owned ? "is-owned" : ""}" data-id="${escapeHtml(it.id)}">
              ${img ? `<img src="${escapeHtml(img)}" alt="${escapeHtml(it.name)}" loading="lazy" referrerpolicy="no-referrer" />` : `<div style="height:112px;display:flex;align-items:center;justify-content:center;font-size:11px;color:#888">—</div>`}
              <div class="lineage-chip-info">
                <div class="lineage-chip-year">${it.releaseYear || t("unknownYear")}${owned ? " ・ ✓" : ""}</div>
                <div class="lineage-chip-name">${escapeHtml(it.name)}</div>
              </div>
            </div>`;
          })
          .join("")}
      </div>
    `;
    frag.appendChild(section);
  }
  container.appendChild(frag);
  state.lineageRenderedCount += slice.length;
  loadMoreWrap.hidden = state.lineageRenderedCount >= state.lineageGroups.length;
}

// ---------------- Multi-Photo Gallery Loader ----------------
function normalizeImgKey(url) {
  if (!url) return "";
  const m = url.match(/\/images\/[a-z0-9]+\/[a-z0-9]+\/([^/]+)/i);
  return m ? m[1].toLowerCase() : url.toLowerCase();
}

function probeImage(url) {
  return new Promise((resolve) => {
    const img = new Image();
    img.referrerPolicy = "no-referrer";
    const timer = setTimeout(() => resolve(false), 3500);
    img.onload = () => {
      clearTimeout(timer);
      resolve(img.naturalWidth > 120 && img.naturalHeight > 80);
    };
    img.onerror = () => {
      clearTimeout(timer);
      resolve(false);
    };
    img.src = url;
  });
}

async function fetchExtraGalleryPhotos(item) {
  if (galleryCache.has(item.id)) return galleryCache.get(item.id);

  const photos = [];
  const seenKeys = new Set();
  const addPhoto = (url, isBox = false) => {
    if (!url) return;
    const key = normalizeImgKey(url);
    if (seenKeys.has(key)) return;
    seenKeys.add(key);
    photos.push({ url, isBox });
  };

  if (item.image) {
    addPhoto(item.image, item.image.toLowerCase().includes("box"));
  }

  // 1) If official Tomytec studio photo with jancode, probe num=2..6 in parallel
  const janMatch = (item.image || "").match(/jancode=(\d+)/);
  if (janMatch) {
    const jan = janMatch[1];
    const candidates = [2, 3, 4, 5, 6].map(
      (n) => `https://minicar.tomytec.co.jp/common/api/image.php?jancode=${jan}&num=${n}`
    );
    const checks = await Promise.all(candidates.map((u) => probeImage(u).then((ok) => (ok ? u : null))));
    checks.filter(Boolean).forEach((u) => addPhoto(u, false));
  }

  // 2) If Tomica Wiki pageid exists, fetch all gallery/box images via CORS MediaWiki API
  if (item.pageid) {
    try {
      const url = `${WIKI_API}?action=query&pageids=${item.pageid}&generator=images&gimlimit=20&prop=imageinfo&iiprop=url&iiurlwidth=640&format=json&origin=*`;
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        const pages = Object.values(data.query?.pages || {});
        const extras = [];
        for (const p of pages) {
          const title = (p.title || "").toLowerCase();
          if (!title.endsWith(".jpg") && !title.endsWith(".jpeg") && !title.endsWith(".png") && !title.endsWith(".webp")) {
            continue;
          }
          if (/(logo|flag|icon|placeholder|stub|wiki|tomicalogo|disambig)/.test(title)) continue;
          const ii = p.imageinfo?.[0];
          const imgUrl = ii?.thumburl || ii?.url;
          if (!imgUrl) continue;
          const isBox = /box|pack|blister|card/.test(title);
          extras.push({ url: imgUrl, isBox });
        }
        // Show non-box shots first, then box shots cleanly
        extras.sort((a, b) => Number(a.isBox) - Number(b.isBox));
        extras.forEach((e) => addPhoto(e.url, e.isBox));
      }
    } catch {
      // silent fallback to primary image
    }
  }

  galleryCache.set(item.id, photos);
  return photos;
}

function setModalPhoto(index) {
  const photos = state.modalPhotos;
  if (!photos.length) return;
  const safeIdx = ((index % photos.length) + photos.length) % photos.length;
  state.modalPhotoIndex = safeIdx;

  const imgEl = document.getElementById("modalImg");
  const fallbackEl = document.getElementById("modalImgFallback");
  const counterEl = document.getElementById("galleryCounter");
  const prevBtn = document.getElementById("galleryPrev");
  const nextBtn = document.getElementById("galleryNext");

  const photo = photos[safeIdx];
  // Re-trigger smooth cross-fade animation
  imgEl.style.animation = "none";
  void imgEl.offsetWidth;
  imgEl.style.animation = "";
  imgEl.src = photo.url;
  imgEl.hidden = false;
  fallbackEl.hidden = true;

  const hasMulti = photos.length > 1;
  prevBtn.hidden = !hasMulti;
  nextBtn.hidden = !hasMulti;
  counterEl.hidden = !hasMulti;
  if (hasMulti) {
    counterEl.textContent = `${safeIdx + 1} / ${photos.length}`;
  }

  document.querySelectorAll("#modalThumbs .thumb-btn").forEach((btn, i) => {
    btn.classList.toggle("active", i === safeIdx);
  });
}

function renderGalleryThumbs(photos) {
  const head = document.getElementById("modalGalleryHead");
  const countPill = document.getElementById("galleryCountPill");
  const thumbs = document.getElementById("modalThumbs");

  if (photos.length <= 1) {
    head.hidden = true;
    thumbs.innerHTML = "";
    return;
  }

  head.hidden = false;
  countPill.textContent = `${photos.length} ${state.lang === "en" ? "photos" : "張"}`;
  thumbs.innerHTML = photos
    .map(
      (p, i) => `
      <button class="thumb-btn ${i === state.modalPhotoIndex ? "active" : ""}" data-photo-idx="${i}" type="button">
        <img src="${escapeHtml(p.url)}" alt="" loading="lazy" referrerpolicy="no-referrer" />
        ${p.isBox ? `<span class="thumb-box-tag">BOX</span>` : ""}
      </button>`
    )
    .join("");
}

// ---------------- Detail Modal ----------------
function openDetailModal(id) {
  const item = state.allItems.find((x) => x.id === id);
  if (!item) return;

  state.activeModalId = id;
  state.modalPhotos = item.image ? [{ url: item.image, isBox: item.image.toLowerCase().includes("box") }] : [];
  state.modalPhotoIndex = 0;

  renderModalContent(item);
  document.getElementById("detailModal").hidden = false;
  document.body.style.overflow = "hidden";

  // Load extra photos (box art, multiple angles, gallery) asynchronously
  const thumbs = document.getElementById("modalThumbs");
  if (!galleryCache.has(id) && (item.pageid || (item.image || "").includes("jancode="))) {
    thumbs.innerHTML = `<div class="thumb-skeleton"></div><div class="thumb-skeleton"></div><div class="thumb-skeleton"></div>`;
  }

  fetchExtraGalleryPhotos(item).then((photos) => {
    if (state.activeModalId !== id) return;
    state.modalPhotos = photos;
    renderGalleryThumbs(photos);
    if (photos.length > 0) {
      setModalPhoto(0);
    }
  });
}

function renderModalContent(item) {
  const id = item.id;
  const imgEl = document.getElementById("modalImg");
  const fallbackEl = document.getElementById("modalImgFallback");
  const prevBtn = document.getElementById("galleryPrev");
  const nextBtn = document.getElementById("galleryNext");
  const counterEl = document.getElementById("galleryCounter");

  prevBtn.hidden = true;
  nextBtn.hidden = true;
  counterEl.hidden = true;

  const src = item.image || "";
  if (src) {
    imgEl.src = src;
    imgEl.alt = item.name;
    imgEl.hidden = false;
    fallbackEl.hidden = true;
    imgEl.onerror = () => {
      imgEl.hidden = true;
      fallbackEl.hidden = false;
    };
  } else {
    imgEl.hidden = true;
    fallbackEl.hidden = false;
  }

  renderGalleryThumbs(state.modalPhotos);

  // Badges
  const badges = [
    `<span class="card-number-badge badge-${escapeHtml(item.series)}" style="position:static">${escapeHtml(item.number || item.subSeries)}</span>`,
    `<span class="mini-tag">${escapeHtml(getEraLabel(item))}</span>`,
  ];
  if (item.brand) badges.push(`<span class="mini-tag">${escapeHtml(item.brand)}</span>`);
  (item.tags || []).forEach((tg) => badges.push(`<span class="mini-tag">${escapeHtml(translateTag(tg))}</span>`));
  document.getElementById("modalBadges").innerHTML = badges.join("");

  document.getElementById("modalTitle").textContent = item.name;
  document.getElementById("modalJpName").textContent = item.jpName || "";

  // Collect buttons
  const isOwned = !!state.user.owned[id];
  const isWish = !!state.user.wishlist[id];
  const ownBtn = document.getElementById("modalToggleOwned");
  const wishBtn = document.getElementById("modalToggleWish");
  ownBtn.classList.toggle("active", isOwned);
  ownBtn.textContent = isOwned ? t("modalOwnedActive") : t("modalOwnedBtn");
  wishBtn.classList.toggle("active", isWish);
  wishBtn.textContent = isWish ? t("modalWishActive") : t("modalWishBtn");

  // Specs
  const sep = state.lang === "en" ? ", " : "、";
  const actionsText = (item.actions && item.actions.length) ? item.actions.map(translateAction).join(sep) : "—";
  const specs = [
    [t("specRelease"), item.releaseDate || (item.releaseYear ? String(item.releaseYear) : t("unknownDate"))],
    [t("specRetired"), item.retiredDate || (item.retiredYear ? String(item.retiredYear) : "—")],
    [t("specScale"), item.scale || "—"],
    [t("specActions"), actionsText],
  ];
  document.getElementById("modalSpecs").innerHTML = specs
    .map(([k, v]) => `<div class="spec-item"><dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd></div>`)
    .join("");

  // Description
  const descWrap = document.getElementById("modalDescWrap");
  if (item.description) {
    descWrap.hidden = false;
    document.getElementById("modalDesc").textContent = item.description;
  } else {
    descWrap.hidden = true;
  }

  // Notes
  document.getElementById("modalNotesInput").value = state.user.notes[id] || "";

  // External Links
  const qGoogle = encodeURIComponent(`Tomica ${item.jpName || item.name}`);
  const qYahoo = encodeURIComponent(item.jpName || `トミカ ${item.name}`);
  const links = [];
  if (item.wikiUrl) {
    links.push(`<a class="ext-link" href="${escapeHtml(item.wikiUrl)}" target="_blank" rel="noopener">${escapeHtml(t("linkSource"))}</a>`);
  }
  links.push(`<a class="ext-link" href="https://www.google.com/search?tbm=isch&q=${qGoogle}" target="_blank" rel="noopener">${escapeHtml(t("linkGoogle"))}</a>`);
  links.push(`<a class="ext-link" href="https://auctions.yahoo.co.jp/search/search?p=${qYahoo}" target="_blank" rel="noopener">${escapeHtml(t("linkYahoo"))}</a>`);
  document.getElementById("modalLinks").innerHTML = links.join("");

  // Same-Number Lineage Strip
  const lineageWrap = document.getElementById("modalLineage");
  if (item.number && item.numberSort < 4500) {
    const siblings = state.allItems
      .filter((x) => x.number === item.number)
      .sort((a, b) => (a.releaseYear || 9999) - (b.releaseYear || 9999));

    if (siblings.length > 1) {
      lineageWrap.hidden = false;
      document.getElementById("modalLineageTitle").textContent = t("lineageTitleFmt")(item.number, siblings.length);
      document.getElementById("modalLineageStrip").innerHTML = siblings
        .map((s) => {
          const img = s.image || "";
          return `
          <div class="lineage-mini ${s.id === id ? "current" : ""}" data-jump-id="${escapeHtml(s.id)}">
            ${img ? `<img src="${escapeHtml(img)}" alt="${escapeHtml(s.name)}" referrerpolicy="no-referrer" />` : `<div style="height:70px;display:flex;align-items:center;justify-content:center;font-size:11px;color:#888">—</div>`}
            <div class="yr">${s.releaseYear || "?"}</div>
            <div class="nm">${escapeHtml(s.name.replace(/^No\.\s*F?\d+\s*/i, ""))}</div>
          </div>`;
        })
        .join("");
    } else {
      lineageWrap.hidden = true;
    }
  } else {
    lineageWrap.hidden = true;
  }
}

function closeDetailModal() {
  document.getElementById("detailModal").hidden = true;
  document.body.style.overflow = "";
  state.activeModalId = null;
}

// ---------------- Collection Toggles ----------------
function triggerPulse(el, cls = "pop-bounce") {
  if (!el) return;
  el.classList.remove(cls);
  void el.offsetWidth;
  el.classList.add(cls);
}

function toggleOwned(id) {
  const becomingOwned = !state.user.owned[id];
  if (state.user.owned[id]) {
    delete state.user.owned[id];
  } else {
    state.user.owned[id] = true;
    delete state.user.wishlist[id];
  }
  saveUserState();
  updateHeaderStats();
  refreshCardState(id, "owned");
  if (becomingOwned) {
    triggerPulse(document.getElementById("statOwnedPill"), "pulse-glow");
  }
}

function toggleWish(id) {
  if (state.user.wishlist[id]) {
    delete state.user.wishlist[id];
  } else {
    state.user.wishlist[id] = true;
  }
  saveUserState();
  updateHeaderStats();
  refreshCardState(id, "wish");
}

function refreshCardState(id, animatedAction = null) {
  const card = document.querySelector(`.card[data-id="${CSS.escape(id)}"]`);
  if (!card) return;
  const isOwned = !!state.user.owned[id];
  const isWish = !!state.user.wishlist[id];
  card.classList.toggle("is-owned", isOwned);
  const ownBtn = card.querySelector('[data-action="owned"]');
  const wishBtn = card.querySelector('[data-action="wish"]');
  if (ownBtn) {
    ownBtn.classList.toggle("active-owned", isOwned);
    ownBtn.textContent = isOwned ? t("cardOwned") : t("cardAddOwn");
    if (animatedAction === "owned") triggerPulse(ownBtn);
  }
  if (wishBtn) {
    wishBtn.classList.toggle("active-wish", isWish);
    wishBtn.textContent = isWish ? t("cardWished") : t("cardAddWish");
    if (animatedAction === "wish") triggerPulse(wishBtn);
  }
}

// ---------------- Event Bindings ----------------
function bindEvents() {
  // Mobile collapsible filter drawer toggle
  const mobileFilterBtn = document.getElementById("mobileFilterToggle");
  const filterControls = document.getElementById("filterControls");
  if (mobileFilterBtn && filterControls) {
    mobileFilterBtn.addEventListener("click", () => {
      const open = filterControls.classList.toggle("is-open");
      mobileFilterBtn.setAttribute("aria-expanded", String(open));
    });
  }

  // Theme switcher (Sun / Moon icon)
  document.getElementById("themeToggle").addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    localStorage.setItem(THEME_KEY, state.theme);
    applyTheme();
  });

  // Language switcher
  document.querySelector(".lang-switch").addEventListener("click", (e) => {
    const btn = e.target.closest(".lang-btn");
    if (!btn || btn.dataset.lang === state.lang) return;
    state.lang = btn.dataset.lang;
    localStorage.setItem(LANG_KEY, state.lang);
    applyLanguage();
  });

  // Series tabs
  document.getElementById("seriesTabs").addEventListener("click", (e) => {
    const btn = e.target.closest(".tab-btn");
    if (!btn) return;
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.series = btn.dataset.series;
    state.subSeries = "all";
    populateSubSeriesFilter();
    applyFilters();
  });

  // Search with slight debounce
  let searchTimer = null;
  document.getElementById("searchInput").addEventListener("input", (e) => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.search = e.target.value;
      applyFilters();
    }, 140);
  });

  // Dropdown filters
  document.getElementById("subSeriesFilter").addEventListener("change", (e) => {
    state.subSeries = e.target.value;
    applyFilters();
  });
  document.getElementById("decadeFilter").addEventListener("change", (e) => {
    state.decade = e.target.value;
    applyFilters();
  });
  document.getElementById("brandFilter").addEventListener("change", (e) => {
    state.brand = e.target.value;
    applyFilters();
  });
  document.getElementById("tagFilter").addEventListener("change", (e) => {
    state.tag = e.target.value;
    applyFilters();
  });
  document.getElementById("statusFilter").addEventListener("change", (e) => {
    state.status = e.target.value;
    applyFilters();
  });
  document.getElementById("sortSelect").addEventListener("change", (e) => {
    state.sort = e.target.value;
    applyFilters();
  });

  // Stat pill shortcuts
  document.getElementById("statOwnedPill").addEventListener("click", () => {
    state.status = state.status === "owned" ? "all" : "owned";
    document.getElementById("statusFilter").value = state.status;
    applyFilters();
  });
  document.getElementById("statWishPill").addEventListener("click", () => {
    state.status = state.status === "wishlist" ? "all" : "wishlist";
    document.getElementById("statusFilter").value = state.status;
    applyFilters();
  });

  // Reset filters
  const resetAll = () => {
    state.series = "all";
    state.subSeries = "all";
    state.search = "";
    state.decade = "all";
    state.brand = "all";
    state.tag = "all";
    state.status = "all";
    document.getElementById("searchInput").value = "";
    document.getElementById("decadeFilter").value = "all";
    document.getElementById("brandFilter").value = "all";
    document.getElementById("tagFilter").value = "all";
    document.getElementById("statusFilter").value = "all";
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.series === "all"));
    populateSubSeriesFilter();
    applyFilters();
  };
  document.getElementById("btnResetFilters").addEventListener("click", resetAll);
  document.getElementById("btnEmptyReset").addEventListener("click", resetAll);

  // View toggles
  document.getElementById("viewGrid").addEventListener("click", () => {
    state.viewMode = "grid";
    document.getElementById("viewGrid").classList.add("active");
    document.getElementById("viewLineage").classList.remove("active");
    updateMobileFilterBadge();
    renderCurrentView();
  });
  document.getElementById("viewLineage").addEventListener("click", () => {
    state.viewMode = "lineage";
    document.getElementById("viewLineage").classList.add("active");
    document.getElementById("viewGrid").classList.remove("active");
    updateMobileFilterBadge();
    renderCurrentView();
  });

  // Grid & Lineage click delegation
  document.getElementById("catalogGrid").addEventListener("click", (e) => {
    const actBtn = e.target.closest("[data-action]");
    if (actBtn) {
      e.stopPropagation();
      const id = actBtn.dataset.id;
      if (actBtn.dataset.action === "owned") toggleOwned(id);
      if (actBtn.dataset.action === "wish") toggleWish(id);
      return;
    }
    const card = e.target.closest(".card");
    if (card) openDetailModal(card.dataset.id);
  });

  document.getElementById("lineageView").addEventListener("click", (e) => {
    const chip = e.target.closest(".lineage-chip");
    if (chip) openDetailModal(chip.dataset.id);
  });

  // Load more + IntersectionObserver
  const loadMoreHandler = () => {
    if (state.viewMode === "lineage") renderMoreLineageGroups();
    else renderMoreCards();
  };
  document.getElementById("btnLoadMore").addEventListener("click", loadMoreHandler);
  const observer = new IntersectionObserver(
    (entries) => {
      if (!entries[0].isIntersecting) return;
      if (state.viewMode === "grid" && state.renderedCount < state.filteredItems.length) {
        renderMoreCards();
      } else if (state.viewMode === "lineage" && state.lineageRenderedCount < state.lineageGroups.length) {
        renderMoreLineageGroups();
      }
    },
    { rootMargin: "320px" }
  );
  observer.observe(document.getElementById("loadMoreSentinel"));

  // Detail Modal Events
  document.getElementById("modalClose").addEventListener("click", closeDetailModal);
  document.getElementById("detailModal").addEventListener("click", (e) => {
    if (e.target.id === "detailModal") closeDetailModal();
  });
  document.getElementById("galleryPrev").addEventListener("click", () => {
    setModalPhoto(state.modalPhotoIndex - 1);
  });
  document.getElementById("galleryNext").addEventListener("click", () => {
    setModalPhoto(state.modalPhotoIndex + 1);
  });
  document.getElementById("modalThumbs").addEventListener("click", (e) => {
    const btn = e.target.closest(".thumb-btn");
    if (btn) setModalPhoto(Number(btn.dataset.photoIdx));
  });
  document.addEventListener("keydown", (e) => {
    if (document.getElementById("detailModal").hidden) return;
    if (e.key === "Escape") closeDetailModal();
    else if (e.key === "ArrowLeft" && state.modalPhotos.length > 1) setModalPhoto(state.modalPhotoIndex - 1);
    else if (e.key === "ArrowRight" && state.modalPhotos.length > 1) setModalPhoto(state.modalPhotoIndex + 1);
  });

  document.getElementById("modalToggleOwned").addEventListener("click", () => {
    if (!state.activeModalId) return;
    toggleOwned(state.activeModalId);
    const item = state.allItems.find((x) => x.id === state.activeModalId);
    if (item) renderModalContent(item);
  });

  document.getElementById("modalToggleWish").addEventListener("click", () => {
    if (!state.activeModalId) return;
    toggleWish(state.activeModalId);
    const item = state.allItems.find((x) => x.id === state.activeModalId);
    if (item) renderModalContent(item);
  });

  document.getElementById("modalNotesInput").addEventListener("input", (e) => {
    if (!state.activeModalId) return;
    const val = e.target.value.trim();
    if (val) state.user.notes[state.activeModalId] = val;
    else delete state.user.notes[state.activeModalId];
    saveUserState();
  });

  document.getElementById("modalLineageStrip").addEventListener("click", (e) => {
    const el = e.target.closest("[data-jump-id]");
    if (el) openDetailModal(el.dataset.jumpId);
  });
}

init();
