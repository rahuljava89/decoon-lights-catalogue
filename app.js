/* ==========================================================================
   DECOON Lights — Static Product Catalogue Application Logic
   Zero-dependency vanilla JavaScript with live URL sync, variant-aware
   Quote List quantities, modal navigation, fullscreen lightbox & smart filters
   ========================================================================== */

(function () {
  "use strict";

  const PAGE_SIZE = 36;
  const WHATSAPP_NUMBER = "919814441802";
  const STORAGE_KEY = "decoon_lights_shortlist_v1";
  const COMPARE_STORAGE_KEY = "decoon_lights_compare_v1";
  const MAX_COMPARE = 3;
  const BASE_TITLE = "DECOON Lights — Luxury Chandeliers, Wall & Outdoor Lighting Catalogue 2026";
  const LED_MOOD_META = {
    warm: { label: "3000K Warm Gold", shortLabel: "Warm Gold" },
    neutral: { label: "4000K Natural White", shortLabel: "Natural" },
    cool: { label: "6000K Cool Daylight", shortLabel: "Daylight" },
  };

  const state = {
    brand: null,
    categories: [],
    products: [],
    productsById: new Map(),
    newArrivalProducts: [],
    filtered: [],
    selectedCategory: "All",
    selectedFinish: "all",
    selectedPrice: "all",
    sortBy: "featured",
    searchQuery: "",
    similarToId: null,
    gridDensity: "4",
    visibleCount: PAGE_SIZE,
    activeVariantIndex: new Map(),
    shortlist: loadShortlist(),
    compareIds: loadCompareList(),
    compareViewIndex: new Map(),
    ledMood: "warm",
    modalProduct: null,
    modalNavList: [],
    lightboxOpen: false,
  };

  const el = {
    searchInput: document.getElementById("searchInput"),
    searchClearBtn: document.getElementById("searchClearBtn"),
    shortlistToggleBtn: document.getElementById("shortlistToggleBtn"),
    shortlistBadge: document.getElementById("shortlistBadge"),
    mobileMenuBtn: document.getElementById("mobileMenuBtn"),
    mobileNavDrawer: document.getElementById("mobileNavDrawer"),
    mobileNavCloseBtn: document.getElementById("mobileNavCloseBtn"),
    collectionsDropdown: document.getElementById("collectionsDropdown"),
    collectionsDropdownBtn: document.getElementById("collectionsDropdownBtn"),
    collectionsDropdownMenu: document.getElementById("collectionsDropdownMenu"),
    collectionsDropdownGrid: document.getElementById("collectionsDropdownGrid"),
    dropdownAllCount: document.getElementById("dropdownAllCount"),
    dropdownOverviewLink: document.getElementById("dropdownOverviewLink"),
    mobileCollectionsToggle: document.getElementById("mobileCollectionsToggle"),
    mobileCollectionsSubmenu: document.getElementById("mobileCollectionsSubmenu"),
    metricTotal: document.getElementById("metricTotal"),
    metricCategories: document.getElementById("metricCategories"),
    metricNew: document.getElementById("metricNew"),
    aboutDesignCount: document.getElementById("aboutDesignCount"),
    arrivalsTrack: document.getElementById("arrivalsTrack"),
    arrivalsPrevBtn: document.getElementById("arrivalsPrevBtn"),
    arrivalsNextBtn: document.getElementById("arrivalsNextBtn"),
    arrivalsProgressWrap: document.getElementById("arrivalsProgressWrap"),
    arrivalsProgressFill: document.getElementById("arrivalsProgressFill"),
    arrivalsCounter: document.getElementById("arrivalsCounter"),
    viewAllNewBtn: document.getElementById("viewAllNewBtn"),
    collectionsGrid: document.getElementById("collectionsGrid"),
    filterBar: document.getElementById("filterBar"),
    categoryPillsRail: document.getElementById("categoryPillsRail"),
    categoryPills: document.getElementById("categoryPills"),
    filtersPopoverWrap: document.getElementById("filtersPopoverWrap"),
    filtersPopoverBtn: document.getElementById("filtersPopoverBtn"),
    filtersActiveBadge: document.getElementById("filtersActiveBadge"),
    filtersPopover: document.getElementById("filtersPopover"),
    filtersPopoverCloseBtn: document.getElementById("filtersPopoverCloseBtn"),
    filtersPopoverResetBtn: document.getElementById("filtersPopoverResetBtn"),
    filtersPopoverDoneBtn: document.getElementById("filtersPopoverDoneBtn"),
    categoryChipGroup: document.getElementById("categoryChipGroup"),
    priceChipGroup: document.getElementById("priceChipGroup"),
    finishChipGroup: document.getElementById("finishChipGroup"),
    finishFilter: document.getElementById("finishFilter"),
    priceFilter: document.getElementById("priceFilter"),
    sortSelect: document.getElementById("sortSelect"),
    density4Btn: document.getElementById("density4Btn"),
    density3Btn: document.getElementById("density3Btn"),
    similarBanner: document.getElementById("similarBanner"),
    similarBannerImg: document.getElementById("similarBannerImg"),
    similarBannerTitle: document.getElementById("similarBannerTitle"),
    similarBannerClearBtn: document.getElementById("similarBannerClearBtn"),
    activeFiltersBar: document.getElementById("activeFiltersBar"),
    resultsSummary: document.getElementById("resultsSummary"),
    shareFiltersBtn: document.getElementById("shareFiltersBtn"),
    resetFiltersBtn: document.getElementById("resetFiltersBtn"),
    productGrid: document.getElementById("productGrid"),
    emptyState: document.getElementById("emptyState"),
    emptyResetBtn: document.getElementById("emptyResetBtn"),
    loadMoreWrap: document.getElementById("loadMoreWrap"),
    loadMoreInfo: document.getElementById("loadMoreInfo"),
    loadMoreBtn: document.getElementById("loadMoreBtn"),
    footerCategories: document.getElementById("footerCategories"),

    modal: document.getElementById("productModal"),
    modalCloseBtn: document.getElementById("modalCloseBtn"),
    modalVisual: document.getElementById("modalVisual"),
    modalStage: document.getElementById("modalStage"),
    modalMainImg: document.getElementById("modalMainImg"),
    modalLedBadge: document.getElementById("modalLedBadge"),
    modalLedBadgeDot: document.getElementById("modalLedBadgeDot"),
    modalLedBadgeText: document.getElementById("modalLedBadgeText"),
    modalLedMoodBar: document.getElementById("modalLedMoodBar"),
    modalPrevBtn: document.getElementById("modalPrevBtn"),
    modalNextBtn: document.getElementById("modalNextBtn"),
    modalNavCounter: document.getElementById("modalNavCounter"),
    modalFullscreenBtn: document.getElementById("modalFullscreenBtn"),
    modalThumbs: document.getElementById("modalThumbs"),
    modalCategory: document.getElementById("modalCategory"),
    modalTitle: document.getElementById("modalTitle"),
    modalPrice: document.getElementById("modalPrice"),
    modalPriceNote: document.getElementById("modalPriceNote"),
    modalVariantsSection: document.getElementById("modalVariantsSection"),
    modalVariantsList: document.getElementById("modalVariantsList"),
    modalSpecsList: document.getElementById("modalSpecsList"),
    modalWhatsappBtn: document.getElementById("modalWhatsappBtn"),
    modalShortlistBtn: document.getElementById("modalShortlistBtn"),
    modalCompareBtn: document.getElementById("modalCompareBtn"),
    modalCopyBtn: document.getElementById("modalCopyBtn"),
    modalShareBtn: document.getElementById("modalShareBtn"),
    modalSimilarSection: document.getElementById("modalSimilarSection"),
    modalSimilarGrid: document.getElementById("modalSimilarGrid"),
    modalViewAllSimilarBtn: document.getElementById("modalViewAllSimilarBtn"),

    lightbox: document.getElementById("fullscreenLightbox"),
    lightboxCloseBtn: document.getElementById("lightboxCloseBtn"),
    lightboxStage: document.getElementById("lightboxStage"),
    lightboxImg: document.getElementById("lightboxImg"),
    lightboxLedMoodBar: document.getElementById("lightboxLedMoodBar"),
    lightboxCaption: document.getElementById("lightboxCaption"),

    compareModal: document.getElementById("compareModal"),
    compareModalCloseBtn: document.getElementById("compareModalCloseBtn"),
    compareGrid: document.getElementById("compareGrid"),
    compareModalClearBtn: document.getElementById("compareModalClearBtn"),
    compareModalAddMoreBtn: document.getElementById("compareModalAddMoreBtn"),
    compareWhatsappBtn: document.getElementById("compareWhatsappBtn"),
    compareTray: document.getElementById("compareTray"),
    compareTrayCount: document.getElementById("compareTrayCount"),
    compareTraySlots: document.getElementById("compareTraySlots"),
    compareTrayClearBtn: document.getElementById("compareTrayClearBtn"),
    compareTrayOpenBtn: document.getElementById("compareTrayOpenBtn"),

    drawer: document.getElementById("shortlistDrawer"),
    drawerCloseBtn: document.getElementById("drawerCloseBtn"),
    drawerBody: document.getElementById("drawerBody"),
    drawerCount: document.getElementById("drawerCount"),
    drawerTotal: document.getElementById("drawerTotal"),
    drawerWhatsappBtn: document.getElementById("drawerWhatsappBtn"),
    drawerClearBtn: document.getElementById("drawerClearBtn"),

    contactForm: document.getElementById("contactEnquiryForm"),
    contactName: document.getElementById("contactName"),
    contactPhone: document.getElementById("contactPhone"),
    contactEmail: document.getElementById("contactEmail"),
    contactType: document.getElementById("contactType"),
    contactCategory: document.getElementById("contactCategory"),
    contactMessage: document.getElementById("contactMessage"),
    contactIncludeShortlist: document.getElementById("contactIncludeShortlist"),
    contactShortlistLabel: document.getElementById("contactShortlistLabel"),
    contactEmailSubmitBtn: document.getElementById("contactEmailSubmitBtn"),

    backToTopBtn: document.getElementById("backToTopBtn"),
    toast: document.getElementById("toast"),
  };

  /* ------------------------------------------------------------------------
     Formatting, Shortlist Storage (Keyed by modelId::variantIdx + qty)
     ------------------------------------------------------------------------ */
  function formatINR(amount) {
    if (amount === null || amount === undefined || Number.isNaN(amount)) {
      return "Price on Request";
    }
    return "₹" + Number(amount).toLocaleString("en-IN");
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function makeShortlistKey(productId, variantIdx) {
    return `${productId}::${Number(variantIdx) || 0}`;
  }

  function loadShortlist() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = JSON.parse(raw || "[]");
      if (!Array.isArray(parsed)) return [];
      // Migrate legacy entries seamlessly into { key, id, variantIdx, qty }
      const seen = new Map();
      for (const item of parsed) {
        if (!item || !item.id) continue;
        const vIdx = Number.isInteger(item.variantIdx) && item.variantIdx >= 0 ? item.variantIdx : 0;
        const key = item.key || makeShortlistKey(item.id, vIdx);
        const qty = Math.max(1, Number(item.qty) || 1);
        if (seen.has(key)) {
          seen.get(key).qty += qty;
        } else {
          seen.set(key, { key, id: item.id, variantIdx: vIdx, qty });
        }
      }
      return [...seen.values()];
    } catch {
      return [];
    }
  }

  function saveShortlist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.shortlist));
    } catch {
      // Ignore storage quota issues
    }
    updateShortlistBadge();
  }

  function isShortlisted(productId, variantIdx) {
    const vIdx = variantIdx !== undefined ? variantIdx : state.activeVariantIndex.get(productId) || 0;
    const key = makeShortlistKey(productId, vIdx);
    return state.shortlist.some((item) => item.key === key);
  }

  function getTotalShortlistQty() {
    return state.shortlist.reduce((sum, item) => sum + Math.max(1, Number(item.qty) || 1), 0);
  }

  function getActiveVariant(product) {
    const idx = state.activeVariantIndex.get(product.id) || 0;
    const variants = product.variants || [];
    return variants[idx] || { model: product.model, size: "", color: product.color, price: product.price };
  }

  function loadCompareList() {
    try {
      const raw = localStorage.getItem(COMPARE_STORAGE_KEY);
      const parsed = JSON.parse(raw || "[]");
      if (!Array.isArray(parsed)) return [];
      const unique = [];
      for (const id of parsed) {
        if (typeof id === "string" && id && !unique.includes(id)) {
          unique.push(id);
        }
        if (unique.length >= MAX_COMPARE) break;
      }
      return unique;
    } catch {
      return [];
    }
  }

  function saveCompareList() {
    try {
      localStorage.setItem(COMPARE_STORAGE_KEY, JSON.stringify(state.compareIds));
    } catch {
      // Ignore storage quota issues
    }
  }

  function isCompared(productId) {
    return state.compareIds.includes(productId);
  }

  function getGalleryViewLabel(src, idx) {
    const path = String(src || "");
    if (path.includes("ai_staged_") || path.includes("xl_ai_") || path.includes("cover_")) return "Room View";
    if (path.includes("ai_detail_")) return "Close-Up";
    return idx === 0 ? "Primary" : "Studio View";
  }

  function setLedMood(mood) {
    const nextMood = LED_MOOD_META[mood] ? mood : "warm";
    state.ledMood = nextMood;
    if (el.modalStage) el.modalStage.dataset.ledMood = nextMood;
    if (el.lightboxStage) el.lightboxStage.dataset.ledMood = nextMood;

    const meta = LED_MOOD_META[nextMood];
    if (el.modalLedBadgeText) el.modalLedBadgeText.textContent = meta.label;
    if (el.modalLedBadgeDot) {
      el.modalLedBadgeDot.className = `led-swatch led-swatch--${nextMood}`;
    }

    [el.modalLedMoodBar, el.lightboxLedMoodBar].forEach((bar) => {
      if (!bar) return;
      bar.querySelectorAll(".led-mood-btn").forEach((btn) => {
        const isActive = btn.dataset.ledMood === nextMood;
        btn.classList.toggle("active", isActive);
        btn.setAttribute("aria-pressed", String(isActive));
      });
    });
  }

  /* ------------------------------------------------------------------------
     Two-Way Live URL State Synchronization
     ------------------------------------------------------------------------ */
  function buildProductShareUrl(product, variantIdx) {
    const url = new URL(window.location.href);
    const params = new URLSearchParams();
    params.set("product", product.id);
    if (variantIdx > 0) params.set("variant", String(variantIdx));
    url.search = params.toString();
    url.hash = "";
    return url.toString();
  }

  function buildCurrentShareUrl() {
    const url = new URL(window.location.href);
    const params = new URLSearchParams();
    if (state.similarToId) {
      params.set("similar", state.similarToId);
    } else {
      if (state.selectedCategory && state.selectedCategory !== "All") {
        params.set("category", state.selectedCategory);
      }
      if (state.searchQuery.trim()) {
        params.set("q", state.searchQuery.trim());
      }
      if (state.selectedFinish && state.selectedFinish !== "all") {
        params.set("finish", state.selectedFinish);
      }
      if (state.selectedPrice && state.selectedPrice !== "all") {
        params.set("price", state.selectedPrice);
      }
      if (state.sortBy && state.sortBy !== "featured") {
        params.set("sort", state.sortBy);
      }
    }
    if (state.gridDensity === "3") {
      params.set("view", "3");
    }
    if (state.modalProduct) {
      params.set("product", state.modalProduct.id);
      const vIdx = state.activeVariantIndex.get(state.modalProduct.id) || 0;
      if (vIdx > 0) params.set("variant", String(vIdx));
    }
    const qs = params.toString();
    return url.pathname + (qs ? `?${qs}` : "");
  }

  function updateDocumentTitle() {
    if (state.modalProduct) {
      const v = getActiveVariant(state.modalProduct);
      document.title = `${v.model || state.modalProduct.model} — ${state.modalProduct.category} | DECOON Lights`;
      return;
    }
    if (state.similarToId) {
      const ref = state.productsById.get(state.similarToId);
      document.title = ref ? `Similar to ${ref.model} | DECOON Lights` : BASE_TITLE;
      return;
    }
    const parts = [];
    if (state.searchQuery.trim()) parts.push(`Search "${state.searchQuery.trim()}"`);
    if (state.selectedCategory && state.selectedCategory !== "All") parts.push(state.selectedCategory);
    if (state.selectedFinish && state.selectedFinish !== "all") {
      parts.push(state.selectedFinish.replace(/\b\w/g, (c) => c.toUpperCase()));
    }
    document.title = parts.length > 0 ? `${parts.join(" • ")} | DECOON Lights` : BASE_TITLE;
  }

  function syncUrlFromState(mode = "push") {
    updateDocumentTitle();
    if (mode === "none") return;
    try {
      const nextRelative = buildCurrentShareUrl();
      const currentRelative = window.location.pathname + window.location.search;
      if (nextRelative === currentRelative && !window.location.hash) return;
      if (mode === "replace") {
        window.history.replaceState({ decoon: true }, "", nextRelative);
      } else {
        window.history.pushState({ decoon: true }, "", nextRelative);
      }
    } catch {
      // Ignore history API restrictions on file:// origins
    }
  }

  function setGridDensity(density, urlMode = "push") {
    state.gridDensity = density === "3" ? "3" : "4";
    if (el.productGrid) {
      el.productGrid.classList.toggle("editorial-3", state.gridDensity === "3");
    }
    if (el.density4Btn && el.density3Btn) {
      el.density4Btn.classList.toggle("active", state.gridDensity === "4");
      el.density3Btn.classList.toggle("active", state.gridDensity === "3");
    }
    syncUrlFromState(urlMode);
  }

  function restoreStateFromUrl(isInitialLoad = false) {
    const params = new URLSearchParams(window.location.search);

    const rawCat = params.get("category");
    let resolvedCat = "All";
    if (rawCat) {
      const low = rawCat.trim().toLowerCase();
      if (low === "new arrivals" || low === "new") {
        resolvedCat = "New Arrivals";
      } else if (low === "room views" || low === "ai room views" || low === "room") {
        resolvedCat = "Room Views";
      } else {
        const match = state.categories.find(
          (c) => c.name.toLowerCase() === low || c.slug.toLowerCase() === low
        );
        if (match) resolvedCat = match.name;
      }
    }
    state.selectedCategory = resolvedCat;

    const rawQ = params.get("q") || "";
    state.searchQuery = rawQ;
    if (el.searchInput) el.searchInput.value = rawQ;
    if (el.searchClearBtn) el.searchClearBtn.classList.toggle("visible", rawQ.length > 0);

    const rawFinish = (params.get("finish") || "all").toLowerCase();
    const validFinishes = new Set(Array.from(el.finishFilter?.options || []).map((o) => o.value));
    state.selectedFinish = validFinishes.has(rawFinish) ? rawFinish : "all";
    if (el.finishFilter) el.finishFilter.value = state.selectedFinish;

    const rawPrice = params.get("price") || "all";
    const validPrices = new Set(Array.from(el.priceFilter?.options || []).map((o) => o.value));
    state.selectedPrice = validPrices.has(rawPrice) ? rawPrice : "all";
    if (el.priceFilter) el.priceFilter.value = state.selectedPrice;

    const rawSort = params.get("sort") || "featured";
    const validSorts = new Set(Array.from(el.sortSelect?.options || []).map((o) => o.value));
    state.sortBy = validSorts.has(rawSort) ? rawSort : "featured";
    if (el.sortSelect) el.sortSelect.value = state.sortBy;

    const rawSim = params.get("similar");
    state.similarToId = rawSim && state.productsById.has(rawSim) ? rawSim : null;

    const rawView = params.get("view") === "3" ? "3" : "4";
    setGridDensity(rawView, "none");

    applyFilters(true, "none");

    const rawProduct = params.get("product");
    if (rawProduct && state.productsById.has(rawProduct)) {
      const prod = state.productsById.get(rawProduct);
      const rawVar = Number(params.get("variant"));
      if (Number.isInteger(rawVar) && rawVar >= 0 && rawVar < (prod.variants || []).length) {
        state.activeVariantIndex.set(rawProduct, rawVar);
      }
      openModal(rawProduct, { updateUrl: false });
    } else if (state.modalProduct) {
      closeModal({ updateUrl: false });
    }

    updateDocumentTitle();

    const hasFilterQuery =
      Boolean(state.similarToId) ||
      state.selectedCategory !== "All" ||
      state.searchQuery.trim() !== "" ||
      state.selectedFinish !== "all" ||
      state.selectedPrice !== "all" ||
      state.sortBy !== "featured";
    if (isInitialLoad && hasFilterQuery && !rawProduct && !window.location.hash) {
      const catEl = document.getElementById("catalogue");
      if (catEl) {
        requestAnimationFrame(() => catEl.scrollIntoView({ behavior: "smooth", block: "start" }));
      }
    }
  }

  async function copyShareLink(urlToCopy, label) {
    try {
      await navigator.clipboard.writeText(urlToCopy);
      showToast(label || "Shareable link copied to clipboard!");
    } catch {
      showToast("Copy the link from your browser address bar");
    }
  }

  function buildWhatsAppUrl(product, variant) {
    const vIdx = state.activeVariantIndex.get(product.id) || 0;
    const v = variant || getActiveVariant(product);
    const modelStr = v.model || product.model;
    const sizeStr = v.size && !modelStr.includes(v.size) ? ` (${v.size})` : "";
    const priceStr = v.price !== null && v.price !== undefined ? formatINR(v.price) : "Price on Request";
    const shareLink = buildProductShareUrl(product, vIdx);
    const msg = [
      "Hello DECOON Lights,",
      "I would like to enquire about:",
      `• Model: ${modelStr}${sizeStr}`,
      `• Category: ${product.category}`,
      product.color ? `• Finish: ${product.color}` : null,
      `• Listed Price: ${priceStr}`,
      `• Link: ${shareLink}`,
      "Please share availability and best quote.",
    ]
      .filter(Boolean)
      .join("\n");
    return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`;
  }

  let toastTimer = null;
  function showToast(message) {
    el.toast.textContent = message;
    el.toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.toast.classList.remove("show"), 2400);
  }

  function isAnyOverlayOpen() {
    const aiModal = document.getElementById("aiAdvisorModal");
    return Boolean(
      el.modal.classList.contains("open") ||
        el.drawer.classList.contains("open") ||
        (el.compareModal && el.compareModal.classList.contains("open")) ||
        (el.mobileNavDrawer && el.mobileNavDrawer.classList.contains("open")) ||
        (aiModal && aiModal.classList.contains("open")) ||
        state.lightboxOpen
    );
  }

  function updateBodyScrollLock() {
    document.body.style.overflow = isAnyOverlayOpen() ? "hidden" : "";
  }

  /* ------------------------------------------------------------------------
     Initialization
     ------------------------------------------------------------------------ */
  async function init() {
    try {
      const res = await fetch("data/products.json");
      if (!res.ok) throw new Error("Failed to load products.json");
      const data = await res.json();

      state.brand = data.brand;
      state.categories = data.categories || [];
      state.products = (data.products || []).map((p, idx) => ({
        ...p,
        _order: idx,
        _search: [
          p.model,
          p.name,
          p.category,
          p.collection,
          p.color,
          p.specs,
          p.isNew ? "new arrival 2026" : "",
          p.hasRoomView ? "room view staged lifestyle ai" : "",
          ...(p.variants || []).map((v) => `${v.model} ${v.size} ${v.color}`),
        ]
          .join(" ")
          .toLowerCase(),
      }));
      state.productsById = new Map(state.products.map((p) => [p.id, p]));
      state.newArrivalProducts = state.products.filter((p) => p.isNew);
      // Prune any stale saved compare IDs that no longer exist
      const validCompare = state.compareIds.filter((id) => state.productsById.has(id)).slice(0, MAX_COMPARE);
      if (validCompare.length !== state.compareIds.length) {
        state.compareIds = validCompare;
        saveCompareList();
      }

      const newItems = state.newArrivalProducts;
      const roomViewCount = state.products.filter((p) => p.hasRoomView).length;
      el.metricTotal.textContent = state.products.length.toLocaleString("en-IN");
      el.metricCategories.textContent = String(state.categories.length);
      if (el.metricNew) el.metricNew.textContent = String(newItems.length);
      if (el.aboutDesignCount) el.aboutDesignCount.textContent = `${state.products.length.toLocaleString("en-IN")}+`;

      populateFinishFilter();
      populateContactCategoryDropdown();
      renderNewArrivals(newItems);
      renderCollections();
      renderHeaderCollectionsMenus(newItems.length, roomViewCount);
      renderCategoryPills(newItems.length, roomViewCount);
      renderFooterCategories();
      updateShortlistBadge();
      renderCompareTray();

      restoreStateFromUrl(true);
      bindEvents();
      requestAnimationFrame(() => {
        updateCategoryRailFades();
        updateArrivalsCarouselUI();
      });
    } catch (err) {
      console.error(err);
      el.resultsSummary.textContent = "Unable to load catalogue data. Please refresh the page.";
    }
  }

  function populateFinishFilter() {
    const counts = new Map();
    const majorFinishes = [
      "Gold",
      "Black",
      "Antique Brass",
      "Antique Brown",
      "Chrome",
      "Rose Gold",
      "White",
      "Warm White",
      "Sand Grey",
      "Brass",
      "Copper",
      "Amber Glass",
      "Smoke Glass",
    ];
    for (const finish of majorFinishes) {
      const low = finish.toLowerCase();
      const n = state.products.filter((p) => (p.color || "").toLowerCase().includes(low)).length;
      if (n >= 2) counts.set(finish, n);
    }
    const sorted = [...counts.entries()].sort((a, b) => b[1] - a[1]);
    el.finishFilter.innerHTML =
      `<option value="all">All Finishes</option>` +
      sorted
        .map(([name, n]) => `<option value="${escapeHtml(name.toLowerCase())}">${escapeHtml(name)} (${n})</option>`)
        .join("");

    if (el.finishChipGroup) {
      el.finishChipGroup.innerHTML =
        `<button type="button" class="fp-chip active" data-finish-val="all">All Finishes</button>` +
        sorted
          .map(
            ([name, n]) =>
              `<button type="button" class="fp-chip" data-finish-val="${escapeHtml(name.toLowerCase())}">${escapeHtml(name)} <span class="pill-count">${n}</span></button>`
          )
          .join("");
    }
  }

  function renderHeaderCollectionsMenus(newCount = 0, roomViewCount = 0) {
    if (el.dropdownAllCount) {
      el.dropdownAllCount.textContent = String(state.products.length);
    }

    const items = [
      ...state.categories.map((cat) => ({ name: cat.name, count: cat.count })),
      ...(newCount > 0 ? [{ name: "New Arrivals", count: newCount }] : []),
      ...(roomViewCount > 0 ? [{ name: "Room Views", label: "AI Room Views", count: roomViewCount }] : []),
    ];

    if (el.collectionsDropdownGrid) {
      el.collectionsDropdownGrid.innerHTML = items
        .map(
          (item) => `
          <button type="button" class="nav-dropdown-item" data-dropdown-cat="${escapeHtml(item.name)}" role="menuitem">
            <span class="nav-dropdown-item-name">${escapeHtml(item.label || item.name)}</span>
            <span class="nav-dropdown-item-count">${item.count}</span>
          </button>
        `
        )
        .join("");
    }

    if (el.mobileCollectionsSubmenu) {
      el.mobileCollectionsSubmenu.innerHTML =
        `<button type="button" class="mobile-cat-item" data-mobile-cat="All">
          <span>All Collections</span>
          <span class="mobile-cat-count">${state.products.length}</span>
        </button>` +
        state.categories
          .map(
            (cat) => `
          <button type="button" class="mobile-cat-item" data-mobile-cat="${escapeHtml(cat.name)}">
            <span>${escapeHtml(cat.name)}</span>
            <span class="mobile-cat-count">${cat.count}</span>
          </button>
        `
          )
          .join("");
    }

    if (el.categoryChipGroup) {
      el.categoryChipGroup.innerHTML =
        `<button type="button" class="fp-chip active" data-cat-val="All">All <span class="pill-count">${state.products.length}</span></button>` +
        items
          .map(
            (item) =>
              `<button type="button" class="fp-chip" data-cat-val="${escapeHtml(item.name)}">${escapeHtml(item.label || item.name)} <span class="pill-count">${item.count}</span></button>`
          )
          .join("");
    }
  }

  function populateContactCategoryDropdown() {
    if (!el.contactCategory) return;
    const prevVal = el.contactCategory.value || "Multiple / Full Catalogue";
    el.contactCategory.innerHTML =
      `<option value="Multiple / Full Catalogue">Multiple / Full Catalogue</option>` +
      state.categories
        .map((cat) => `<option value="${escapeHtml(cat.name)}">${escapeHtml(cat.name)} (${cat.count})</option>`)
        .join("");
    if (Array.from(el.contactCategory.options).some((o) => o.value === prevVal)) {
      el.contactCategory.value = prevVal;
    }
  }

  /* ------------------------------------------------------------------------
     New Arrivals Carousel + Dynamic Arrows & Progress Bar
     ------------------------------------------------------------------------ */
  function renderNewArrivals(newItems) {
    if (!el.arrivalsTrack || newItems.length === 0) return;
    el.arrivalsTrack.innerHTML = newItems
      .map((p) => {
        const priceLabel = p.price !== null && p.price !== undefined ? formatINR(p.price) : "Price on Request";
        return `
          <article class="arrival-card" data-open-modal="${escapeHtml(p.id)}" data-modal-source="arrivals">
            <div class="arrival-media">
              <span class="arrival-tag">New 2026</span>
              <img src="${escapeHtml(p.image)}" alt="${escapeHtml(p.name)}" loading="lazy" decoding="async" />
              <div class="arrival-scrim"></div>
              <div class="arrival-overlay">
                <div class="arrival-cat">${escapeHtml(p.category)}</div>
                <h3 class="arrival-model">${escapeHtml(p.model)}</h3>
                <div class="arrival-specs">${escapeHtml(p.specs || p.name)}</div>
                <div class="arrival-bottom">
                  <span class="arrival-price">${escapeHtml(priceLabel)}</span>
                  <span class="arrival-cta">Inspect &rarr;</span>
                </div>
              </div>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function updateArrivalsCarouselUI() {
    const track = el.arrivalsTrack;
    if (!track) return;
    const total = state.newArrivalProducts.length;
    if (total === 0) return;

    const maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
    const cur = track.scrollLeft;

    if (el.arrivalsPrevBtn) el.arrivalsPrevBtn.disabled = cur <= 4;
    if (el.arrivalsNextBtn) el.arrivalsNextBtn.disabled = maxScroll <= 4 || cur >= maxScroll - 4;

    const firstCard = track.querySelector(".arrival-card");
    const step = firstCard ? firstCard.offsetWidth + 20 : 300;
    const visibleCards = Math.max(1, Math.min(total, Math.round(track.clientWidth / step)));
    const startIdx = Math.min(total - visibleCards, Math.max(0, Math.round(cur / step)));
    const endIdx = Math.min(total, startIdx + visibleCards);

    if (el.arrivalsCounter) {
      el.arrivalsCounter.textContent = `${startIdx + 1}–${endIdx} of ${total}`;
    }
    if (el.arrivalsProgressFill) {
      const pct = maxScroll <= 4 ? 100 : Math.min(100, Math.max((visibleCards / total) * 100, ((cur + track.clientWidth) / track.scrollWidth) * 100));
      el.arrivalsProgressFill.style.width = `${pct.toFixed(1)}%`;
    }
  }

  /* ------------------------------------------------------------------------
     Collections, Category Rail & Edge Fade Cues
     ------------------------------------------------------------------------ */
  function renderCollections() {
    el.collectionsGrid.innerHTML = state.categories
      .map((cat) => {
        const isActive = state.selectedCategory === cat.name;
        const fromPrice = cat.minPrice ? `From ${formatINR(cat.minPrice)}` : "Price on Request";
        return `
          <button type="button" class="collection-card ${isActive ? "active" : ""}" data-category="${escapeHtml(cat.name)}">
            <div class="collection-thumb" data-tone="${escapeHtml(cat.coverTone || "ambient")}">
              <img src="${escapeHtml(cat.coverImage)}" alt="${escapeHtml(cat.name)}" loading="lazy" decoding="async" />
            </div>
            <div class="collection-scrim"></div>
            <div class="collection-overlay">
              <span class="collection-rule"></span>
              <span class="collection-name">${escapeHtml(cat.name)}</span>
              <span class="collection-meta">${cat.count} designs &bull; ${escapeHtml(fromPrice)}</span>
            </div>
          </button>
        `;
      })
      .join("");
  }

  function renderCategoryPills(newCount, roomViewCount) {
    const allPill = `
      <button type="button" class="pill-btn ${state.selectedCategory === "All" ? "active" : ""}" data-category="All" role="tab" aria-selected="${state.selectedCategory === "All"}">
        All <span class="pill-count">${state.products.length}</span>
      </button>
    `;
    const newPill =
      newCount > 0
        ? `
      <button type="button" class="pill-btn pill-new ${state.selectedCategory === "New Arrivals" ? "active" : ""}" data-category="New Arrivals" role="tab" aria-selected="${state.selectedCategory === "New Arrivals"}">
        New Arrivals <span class="pill-count">${newCount}</span>
      </button>
    `
        : "";
    const roomPill =
      roomViewCount > 0
        ? `
      <button type="button" class="pill-btn pill-room ${state.selectedCategory === "Room Views" ? "active" : ""}" data-category="Room Views" role="tab" aria-selected="${state.selectedCategory === "Room Views"}">
        AI Room Views <span class="pill-count">${roomViewCount}</span>
      </button>
    `
        : "";
    const catPills = state.categories
      .map(
        (cat) => `
      <button type="button" class="pill-btn ${state.selectedCategory === cat.name ? "active" : ""}" data-category="${escapeHtml(cat.name)}" role="tab" aria-selected="${state.selectedCategory === cat.name}">
        ${escapeHtml(cat.name)} <span class="pill-count">${cat.count}</span>
      </button>
    `
      )
      .join("");
    el.categoryPills.innerHTML = allPill + newPill + roomPill + catPills;
  }

  function updateCategoryRailFades() {
    const scroller = el.categoryPills;
    const rail = el.categoryPillsRail;
    if (!scroller || !rail) return;
    const maxScroll = scroller.scrollWidth - scroller.clientWidth;
    rail.classList.toggle("has-left-fade", scroller.scrollLeft > 6);
    rail.classList.toggle("has-right-fade", maxScroll > 6 && scroller.scrollLeft < maxScroll - 6);
  }

  function renderFooterCategories() {
    el.footerCategories.innerHTML = state.categories
      .map(
        (cat) =>
          `<li><a href="${escapeHtml(cat.slug)}/" data-footer-cat="${escapeHtml(cat.name)}">${escapeHtml(cat.name)} (${cat.count})</a></li>`
      )
      .join("");
  }

  /* ------------------------------------------------------------------------
     Filtering, Smart Cross-Tab Reset & Removable Active Filter Chips
     ------------------------------------------------------------------------ */
  function getSimilarProducts(product) {
    if (!product) return [];
    if (Array.isArray(product.similar) && product.similar.length > 0) {
      return product.similar.map((id) => state.productsById.get(id)).filter(Boolean);
    }
    return state.products
      .filter((p) => p.id !== product.id && p.category === product.category)
      .slice(0, 6);
  }

  function filterProductsForCriteria(category, finish, price, query) {
    const q = (query || "").trim().toLowerCase();
    const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
    return state.products.filter((p) => {
      if (category === "New Arrivals") {
        if (!p.isNew) return false;
      } else if (category === "Room Views") {
        if (!p.hasRoomView) return false;
      } else if (category !== "All" && p.category !== category) {
        return false;
      }
      if (finish !== "all") {
        if (!(p.color || "").toLowerCase().includes(finish)) return false;
      }
      if (price !== "all") {
        if (price === "request") {
          if (p.price !== null) return false;
        } else {
          if (p.price === null) return false;
          const [lo, hi] = price.split("-").map(Number);
          if (p.price < lo || p.price > hi) return false;
        }
      }
      if (tokens.length > 0) {
        for (const t of tokens) {
          if (!p._search.includes(t)) return false;
        }
      }
      return true;
    });
  }

  function selectCategorySmart(categoryName, options = {}) {
    const { scrollToCatalogue = false, urlMode = "push" } = options;
    state.similarToId = null;
    state.selectedCategory = categoryName;

    // Prevent cross-tab 0-result filter traps by resetting incompatible Finish/Price filters
    const hasSubFilters = state.selectedFinish !== "all" || state.selectedPrice !== "all";
    if (hasSubFilters) {
      const candidateCount = filterProductsForCriteria(
        categoryName,
        state.selectedFinish,
        state.selectedPrice,
        state.searchQuery
      ).length;
      if (candidateCount === 0) {
        const cleared = [];
        if (state.selectedFinish !== "all") {
          state.selectedFinish = "all";
          if (el.finishFilter) el.finishFilter.value = "all";
          cleared.push("finish");
        }
        if (state.selectedPrice !== "all") {
          state.selectedPrice = "all";
          if (el.priceFilter) el.priceFilter.value = "all";
          cleared.push("price");
        }
        if (cleared.length > 0) {
          showToast(`Cleared ${cleared.join(" & ")} filter to show ${categoryName}`);
        }
      }
    }

    applyFilters(true, urlMode);
    if (scrollToCatalogue) {
      document.getElementById("catalogue")?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function activateSimilarFilter(productId) {
    const ref = state.productsById.get(productId);
    if (!ref) return;
    state.similarToId = productId;
    state.selectedCategory = "All";
    state.selectedFinish = "all";
    state.selectedPrice = "all";
    state.searchQuery = "";
    if (el.searchInput) el.searchInput.value = "";
    if (el.searchClearBtn) el.searchClearBtn.classList.remove("visible");
    if (el.finishFilter) el.finishFilter.value = "all";
    if (el.priceFilter) el.priceFilter.value = "all";
    applyFilters(true, "push");
    const catEl = document.getElementById("catalogue");
    if (catEl) catEl.scrollIntoView({ behavior: "smooth", block: "start" });
    showToast(`Showing fixtures visually similar to ${ref.model}`);
  }

  function clearSimilarFilter() {
    if (!state.similarToId) return;
    state.similarToId = null;
    applyFilters(true, "push");
  }

  function renderActiveFilterChips() {
    if (!el.activeFiltersBar) return;
    const chips = [];

    if (state.selectedCategory !== "All" && !state.similarToId) {
      chips.push({ key: "category", label: `Category: ${state.selectedCategory}` });
    }
    if (state.selectedFinish !== "all") {
      const fLabel =
        el.finishFilter?.selectedOptions?.[0]?.textContent?.replace(/\s*\(\d+\)$/, "") || state.selectedFinish;
      chips.push({ key: "finish", label: `Finish: ${fLabel}` });
    }
    if (state.selectedPrice !== "all") {
      const pLabel = el.priceFilter?.selectedOptions?.[0]?.textContent || state.selectedPrice;
      chips.push({ key: "price", label: `Price: ${pLabel}` });
    }
    if (state.searchQuery.trim()) {
      chips.push({ key: "q", label: `Search: "${state.searchQuery.trim()}"` });
    }
    if (state.sortBy !== "featured" && !state.similarToId) {
      const sLabel = el.sortSelect?.selectedOptions?.[0]?.textContent?.replace(/^Sort:\s*/i, "") || state.sortBy;
      chips.push({ key: "sort", label: `Sort: ${sLabel}` });
    }

    if (chips.length === 0) {
      el.activeFiltersBar.hidden = true;
      el.activeFiltersBar.innerHTML = "";
      return;
    }

    el.activeFiltersBar.hidden = false;
    el.activeFiltersBar.innerHTML =
      chips
        .map(
          (c) => `
        <button type="button" class="active-filter-chip" data-remove-filter="${escapeHtml(c.key)}" aria-label="Remove ${escapeHtml(c.label)}">
          <span>${escapeHtml(c.label)}</span>
          <span aria-hidden="true">&times;</span>
        </button>
      `
        )
        .join("") +
      `<button type="button" class="active-filter-clear" data-remove-filter="all">Clear filters</button>`;
  }

  function applyFilters(resetPagination = true, urlMode = "push") {
    if (resetPagination) {
      state.visibleCount = PAGE_SIZE;
    }

    let list;
    if (state.similarToId) {
      const ref = state.productsById.get(state.similarToId);
      const simList = getSimilarProducts(ref);
      list = ref ? [ref, ...simList] : [];
      if (el.similarBanner && ref) {
        el.similarBanner.hidden = false;
        el.similarBannerImg.src = ref.image;
        el.similarBannerImg.alt = ref.name;
        el.similarBannerTitle.textContent = `Showing ${simList.length} designs visually similar to ${ref.model} (${ref.category})`;
      }
    } else {
      if (el.similarBanner) el.similarBanner.hidden = true;
      list = filterProductsForCriteria(
        state.selectedCategory,
        state.selectedFinish,
        state.selectedPrice,
        state.searchQuery
      );
    }

    if (!state.similarToId) {
      if (state.sortBy === "new-first") {
        list = [...list].sort((a, b) => Number(Boolean(b.isNew)) - Number(Boolean(a.isNew)) || a._order - b._order);
      } else if (state.sortBy === "price-asc") {
        list = [...list].sort((a, b) => {
          if (a.price === null && b.price === null) return a._order - b._order;
          if (a.price === null) return 1;
          if (b.price === null) return -1;
          return a.price - b.price;
        });
      } else if (state.sortBy === "price-desc") {
        list = [...list].sort((a, b) => {
          if (a.price === null && b.price === null) return a._order - b._order;
          if (a.price === null) return 1;
          if (b.price === null) return -1;
          return b.price - a.price;
        });
      } else if (state.sortBy === "model-asc") {
        list = [...list].sort((a, b) => a.model.localeCompare(b.model, undefined, { numeric: true }));
      }
    }

    state.filtered = list;
    syncActiveCategoryUI();
    renderActiveFilterChips();
    renderProducts();
    syncUrlFromState(urlMode);
  }

  function syncActiveCategoryUI() {
    el.collectionsGrid.querySelectorAll(".collection-card").forEach((btn) => {
      btn.classList.toggle("active", !state.similarToId && btn.dataset.category === state.selectedCategory);
    });
    let activePill = null;
    el.categoryPills.querySelectorAll(".pill-btn").forEach((btn) => {
      const active = !state.similarToId && btn.dataset.category === state.selectedCategory;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
      if (active) activePill = btn;
    });
    if (activePill && el.categoryPills) {
      activePill.scrollIntoView({ behavior: "smooth", inline: "nearest", block: "nearest" });
      setTimeout(updateCategoryRailFades, 220);
    }

    if (el.collectionsDropdownMenu) {
      el.collectionsDropdownMenu.querySelectorAll("[data-dropdown-cat]").forEach((btn) => {
        btn.classList.toggle("active", !state.similarToId && btn.dataset.dropdownCat === state.selectedCategory);
      });
    }
    if (el.mobileCollectionsSubmenu) {
      el.mobileCollectionsSubmenu.querySelectorAll("[data-mobile-cat]").forEach((btn) => {
        btn.classList.toggle("active", !state.similarToId && btn.dataset.mobileCat === state.selectedCategory);
      });
    }

    // Sync Filters popover chips, badge count, and live result count button
    if (el.categoryChipGroup) {
      el.categoryChipGroup.querySelectorAll("[data-cat-val]").forEach((btn) => {
        btn.classList.toggle("active", !state.similarToId && btn.dataset.catVal === state.selectedCategory);
      });
    }
    if (el.priceChipGroup) {
      el.priceChipGroup.querySelectorAll("[data-price-val]").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.priceVal === state.selectedPrice);
      });
    }
    if (el.finishChipGroup) {
      el.finishChipGroup.querySelectorAll("[data-finish-val]").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.finishVal === state.selectedFinish);
      });
    }
    const refineCount =
      (state.selectedCategory !== "All" ? 1 : 0) +
      (state.selectedFinish !== "all" ? 1 : 0) +
      (state.selectedPrice !== "all" ? 1 : 0);
    if (el.filtersActiveBadge) {
      el.filtersActiveBadge.textContent = String(refineCount);
      el.filtersActiveBadge.hidden = refineCount === 0;
    }
    if (el.filtersPopoverBtn) {
      el.filtersPopoverBtn.classList.toggle("has-active", refineCount > 0);
    }
    if (el.filtersPopoverDoneBtn) {
      const n = state.filtered.length;
      el.filtersPopoverDoneBtn.textContent = `Show ${n.toLocaleString("en-IN")} ${n === 1 ? "Fixture" : "Fixtures"}`;
    }

    const hasActiveFilters =
      Boolean(state.similarToId) ||
      state.selectedCategory !== "All" ||
      state.selectedFinish !== "all" ||
      state.selectedPrice !== "all" ||
      state.searchQuery.trim() !== "";
    el.resetFiltersBtn.classList.toggle("visible", hasActiveFilters);
  }

  /* ------------------------------------------------------------------------
     Product Card Rendering (Decluttered Image Badges + Aligned Footers)
     ------------------------------------------------------------------------ */
  function getUniqueCardVariants(variants) {
    const seen = new Set();
    const out = [];
    variants.forEach((v, idx) => {
      const label = (v.size || v.model.split("/").pop() || `Opt ${idx + 1}`).trim();
      const dedupeKey = `${label.toLowerCase()}::${v.price}`;
      if (!seen.has(dedupeKey)) {
        seen.add(dedupeKey);
        out.push({ variant: v, idx, label });
      }
    });
    return out;
  }

  function renderProductCard(p) {
    const vIdx = state.activeVariantIndex.get(p.id) || 0;
    const variants = p.variants || [];
    const activeV = variants[vIdx] || { model: p.model, size: "", price: p.price };
    const saved = isShortlisted(p.id, vIdx);
    const uniqueVariants = getUniqueCardVariants(variants);
    const hasMultiVariants = uniqueVariants.length > 1;
    const photoCount = Array.isArray(p.gallery) ? p.gallery.length : 1;
    const isRefCard = state.similarToId === p.id;

    // At most 1 compact pill on top-left of image to prevent any badge collision on mobile
    const topLeftBadge = isRefCard
      ? `<span class="new-tag">Selected</span>`
      : p.isNew
        ? `<span class="new-tag">New</span>`
        : "";

    const priceHtml =
      activeV.price !== null && activeV.price !== undefined
        ? `<span class="price-value">${formatINR(activeV.price)}</span>${
            hasMultiVariants ? `<span class="price-caption">${escapeHtml(activeV.size || activeV.model)}</span>` : ""
          }`
        : `<span class="price-request">Price on Request</span>`;

    const variantsHtml = hasMultiVariants
      ? `<div class="card-variants" data-product-id="${escapeHtml(p.id)}">
          ${uniqueVariants
            .slice(0, 4)
            .map(
              ({ idx, label }) =>
                `<button type="button" class="variant-chip ${idx === vIdx ? "active" : ""}" data-variant-idx="${idx}">${escapeHtml(label)}</button>`
            )
            .join("")}
          ${uniqueVariants.length > 4 ? `<button type="button" class="variant-chip" data-open-modal="${escapeHtml(p.id)}">+${uniqueVariants.length - 4}</button>` : ""}
        </div>`
      : "";

    const compared = isCompared(p.id);

    return `
      <article class="product-card ${isRefCard ? "is-similar-ref" : ""} ${compared ? "is-compared" : ""}" data-id="${escapeHtml(p.id)}">
        <div class="product-media" data-tone="${escapeHtml(p.tone || "ambient")}" data-open-modal="${escapeHtml(p.id)}">
          <div class="media-badges">
            <div class="badge-stack">${topLeftBadge}</div>
            <div class="media-action-btns">
              <button type="button" class="compare-icon-btn ${compared ? "compared" : ""}" data-toggle-compare="${escapeHtml(p.id)}" aria-pressed="${compared ? "true" : "false"}" aria-label="${compared ? "Remove from compare" : "Compare fixture"} ${escapeHtml(p.model)}" title="${compared ? "Selected for Compare" : "Compare Fixture (up to 3)"}">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <rect x="3" y="4" width="7" height="16" rx="1.5" />
                  <rect x="14" y="4" width="7" height="16" rx="1.5" />
                </svg>
              </button>
              <button type="button" class="similar-icon-btn" data-find-similar="${escapeHtml(p.id)}" aria-label="Find visually similar fixtures to ${escapeHtml(p.model)}" title="Find Similar Designs">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <rect x="3" y="3" width="7" height="7" rx="1" />
                  <rect x="14" y="3" width="7" height="7" rx="1" />
                  <rect x="3" y="14" width="7" height="7" rx="1" />
                  <rect x="14" y="14" width="7" height="7" rx="1" />
                </svg>
              </button>
              <button type="button" class="fav-btn ${saved ? "saved" : ""}" data-toggle-shortlist="${escapeHtml(p.id)}" aria-label="${saved ? "Remove from quote list" : "Add to quote list"}" title="${saved ? "Saved in Quote List" : "Add to Quote List"}">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="${saved ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
                </svg>
              </button>
            </div>
          </div>
          <img src="${escapeHtml(p.image)}" alt="${escapeHtml(p.name)} — DECOON Lights ${escapeHtml(p.category)}" loading="lazy" decoding="async" />
        </div>

        <div class="product-body">
          <div class="product-card-meta">
            <span class="product-card-cat">${escapeHtml(p.category)}</span>
            ${photoCount > 1 ? `<span class="product-card-views">${photoCount} Views</span>` : ""}
          </div>
          <h3 class="product-model" data-open-modal="${escapeHtml(p.id)}">${escapeHtml(p.model)}</h3>
          ${p.color ? `<div class="product-finish">${escapeHtml(p.color)}</div>` : ""}
          ${p.specs ? `<p class="product-specs">${escapeHtml(p.specs)}</p>` : ""}
          ${variantsHtml}

          <div class="product-footer">
            <div class="price-block">${priceHtml}</div>
            <div class="card-footer-actions">
              <button type="button" class="card-similar-btn" data-find-similar="${escapeHtml(p.id)}">Similar</button>
              <a href="${escapeHtml(buildWhatsAppUrl(p, activeV))}" target="_blank" rel="noopener noreferrer" class="card-enquire-btn">
                Enquire
              </a>
            </div>
          </div>
        </div>
      </article>
    `;
  }

  function renderProducts() {
    const total = state.filtered.length;
    const shown = Math.min(state.visibleCount, total);

    if (state.similarToId) {
      const ref = state.productsById.get(state.similarToId);
      el.resultsSummary.innerHTML = ref
        ? `Showing <strong>${ref.model}</strong> + <strong>${Math.max(0, total - 1)}</strong> visually similar fixtures`
        : `Showing <strong>${total}</strong> fixtures`;
    } else {
      const catLabel = state.selectedCategory === "All" ? "all collections" : state.selectedCategory;
      el.resultsSummary.innerHTML =
        total === 0
          ? "No fixtures matching your current filters."
          : `Showing <strong>${shown}</strong> of <strong>${total}</strong> fixtures in <strong>${escapeHtml(catLabel)}</strong>`;
    }

    if (total === 0) {
      el.productGrid.innerHTML = "";
      el.emptyState.hidden = false;
      el.loadMoreWrap.hidden = true;
      return;
    }

    el.emptyState.hidden = true;
    el.productGrid.innerHTML = state.filtered.slice(0, shown).map(renderProductCard).join("");

    if (shown < total) {
      el.loadMoreWrap.hidden = false;
      el.loadMoreInfo.textContent = `Viewed ${shown} of ${total} fixtures`;
      el.loadMoreBtn.textContent = `Load More (${Math.min(PAGE_SIZE, total - shown)} more)`;
    } else {
      el.loadMoreWrap.hidden = true;
    }
  }

  /* ------------------------------------------------------------------------
     Product Detail Modal (Prev/Next + Arrow Keys + Fullscreen Lightbox)
     ------------------------------------------------------------------------ */
  function renderModalSimilar(product) {
    if (!el.modalSimilarSection || !el.modalSimilarGrid) return;
    const similar = getSimilarProducts(product);
    if (similar.length === 0) {
      el.modalSimilarSection.hidden = true;
      el.modalSimilarGrid.innerHTML = "";
      return;
    }
    el.modalSimilarSection.hidden = false;
    el.modalSimilarGrid.innerHTML = similar
      .map(
        (sp) => `
      <button type="button" class="modal-similar-card" data-modal-switch="${escapeHtml(sp.id)}">
        <div class="modal-similar-thumb" data-tone="${escapeHtml(sp.tone || "ambient")}">
          <img src="${escapeHtml(sp.image)}" alt="${escapeHtml(sp.name)}" loading="lazy" />
        </div>
        <span class="modal-similar-model">${escapeHtml(sp.model)}</span>
        <span class="modal-similar-price">${escapeHtml(formatINR(sp.price))}</span>
      </button>
    `
      )
      .join("");
  }

  function updateModalNavControls() {
    if (!state.modalProduct || !el.modalPrevBtn || !el.modalNextBtn) return;
    const list = state.modalNavList;
    const idx = list.findIndex((p) => p.id === state.modalProduct.id);
    const hasNav = list.length > 1 && idx >= 0;
    el.modalPrevBtn.hidden = !hasNav;
    el.modalNextBtn.hidden = !hasNav;
    if (hasNav) {
      el.modalPrevBtn.disabled = idx <= 0;
      el.modalNextBtn.disabled = idx >= list.length - 1;
      if (el.modalNavCounter) el.modalNavCounter.textContent = `${idx + 1} / ${list.length}`;
    } else if (el.modalNavCounter) {
      el.modalNavCounter.textContent = "";
    }
  }

  function navigateModal(delta) {
    if (!state.modalProduct || state.modalNavList.length < 2) return;
    const idx = state.modalNavList.findIndex((p) => p.id === state.modalProduct.id);
    const nextIdx = idx + delta;
    if (nextIdx < 0 || nextIdx >= state.modalNavList.length) return;
    openModal(state.modalNavList[nextIdx].id, { updateUrl: true, urlMode: "replace", keepNavList: true });
  }

  function openModal(productId, options = {}) {
    const { updateUrl = true, urlMode = "push", source = "grid", keepNavList = false } = options;
    const product = state.productsById.get(productId) || state.products.find((p) => p.id === productId);
    if (!product) return;
    state.modalProduct = product;

    if (!keepNavList) {
      if (source === "arrivals" && state.newArrivalProducts.some((p) => p.id === product.id)) {
        state.modalNavList = state.newArrivalProducts;
      } else if (state.filtered.some((p) => p.id === product.id)) {
        state.modalNavList = state.filtered;
      } else {
        state.modalNavList = state.products;
      }
    }

    el.modalVisual.dataset.tone = product.tone || "ambient";
    el.modalStage.classList.remove("zoomed");
    el.modalMainImg.src = product.image;
    el.modalMainImg.alt = product.name;
    setLedMood("warm");

    const gallery = product.gallery && product.gallery.length > 1 ? product.gallery : [];
    if (gallery.length > 1) {
      el.modalThumbs.hidden = false;
      el.modalThumbs.innerHTML = gallery
        .map((src, idx) => {
          const label = getGalleryViewLabel(src, idx);
          return `
        <button type="button" class="modal-thumb-btn ${idx === 0 ? "active" : ""}" data-thumb-src="${escapeHtml(src)}" title="${escapeHtml(label)}">
          <img src="${escapeHtml(src)}" alt="${escapeHtml(product.name)} ${escapeHtml(label)}" />
          <span class="modal-thumb-label">${escapeHtml(label)}</span>
        </button>
      `;
        })
        .join("");
    } else {
      el.modalThumbs.hidden = true;
      el.modalThumbs.innerHTML = "";
    }

    el.modalCategory.textContent = `${product.category} • ${product.collection}`;
    updateModalVariantState();
    renderModalSimilar(product);
    updateModalNavControls();

    // Reset modal scroll cleanly when switching fixtures
    const dialog = el.modal.querySelector(".modal-dialog");
    if (dialog) dialog.scrollTop = 0;
    const details = el.modal.querySelector(".modal-details");
    if (details) details.scrollTop = 0;

    el.modal.classList.add("open");
    updateBodyScrollLock();
    el.modalCloseBtn.focus();
    if (updateUrl) syncUrlFromState(urlMode);
  }

  function updateModalVariantState() {
    const p = state.modalProduct;
    if (!p) return;

    const vIdx = state.activeVariantIndex.get(p.id) || 0;
    const variants = p.variants || [];
    const activeV = variants[vIdx] || { model: p.model, size: "", color: p.color, price: p.price };

    el.modalTitle.textContent = activeV.model || p.model;

    if (activeV.price !== null && activeV.price !== undefined) {
      el.modalPrice.textContent = formatINR(activeV.price);
      el.modalPrice.classList.remove("on-request");
      el.modalPriceNote.textContent = "Indicative Catalogue Price (INR)";
    } else {
      el.modalPrice.textContent = "Price on Request";
      el.modalPrice.classList.add("on-request");
      el.modalPriceNote.textContent = "Contact DECOON Lights for retail / OEM pricing";
    }

    if (variants.length > 1) {
      el.modalVariantsSection.hidden = false;
      el.modalVariantsList.innerHTML = variants
        .map(
          (v, idx) => `
        <button type="button" class="modal-variant-btn ${idx === vIdx ? "active" : ""}" data-modal-variant="${idx}">
          <span>${escapeHtml(v.size || v.model)}</span>
          <span class="modal-variant-price">${formatINR(v.price)}</span>
        </button>
      `
        )
        .join("");
    } else {
      el.modalVariantsSection.hidden = true;
      el.modalVariantsList.innerHTML = "";
    }

    const rows = [
      ["Model Code", activeV.model || p.model],
      ["Category", p.category],
      ["Collection", p.collection],
      p.color || activeV.color ? ["Body Finish", activeV.color || p.color] : null,
      activeV.size ? ["Option", activeV.size] : null,
      p.specs ? ["Specifications", p.specs] : null,
      ["Supply", "Retail, Wholesale & OEM"],
    ].filter(Boolean);

    el.modalSpecsList.innerHTML = rows
      .map(
        ([label, val]) => `
      <div class="spec-row">
        <dt class="spec-label">${escapeHtml(label)}</dt>
        <dd class="spec-value">${escapeHtml(val)}</dd>
      </div>
    `
      )
      .join("");

    el.modalWhatsappBtn.href = buildWhatsAppUrl(p, activeV);
    const saved = isShortlisted(p.id, vIdx);
    el.modalShortlistBtn.textContent = saved ? "Remove from Quote List" : "Add to Quote List";

    if (el.modalCompareBtn) {
      const compared = isCompared(p.id);
      el.modalCompareBtn.textContent = compared ? "✓ In Compare" : "Compare Fixture";
      el.modalCompareBtn.classList.toggle("is-active-gold", compared);
    }
  }

  function closeModal(options = {}) {
    const { updateUrl = true } = options;
    if (state.lightboxOpen) closeFullscreenLightbox();
    el.modal.classList.remove("open");
    state.modalProduct = null;
    updateBodyScrollLock();
    if (updateUrl) syncUrlFromState("push");
  }

  function openFullscreenLightbox() {
    if (!el.lightbox || !state.modalProduct) return;
    const activeV = getActiveVariant(state.modalProduct);
    el.lightboxImg.src = el.modalMainImg.src;
    el.lightboxImg.alt = el.modalMainImg.alt;
    el.lightboxStage.classList.remove("zoomed");
    setLedMood(state.ledMood);
    el.lightboxCaption.textContent = `${activeV.model || state.modalProduct.model} — ${state.modalProduct.category} (click image to zoom)`;
    el.lightbox.classList.add("open");
    state.lightboxOpen = true;
    updateBodyScrollLock();
    el.lightboxCloseBtn?.focus();
  }

  function closeFullscreenLightbox() {
    if (!el.lightbox) return;
    el.lightbox.classList.remove("open");
    el.lightboxStage?.classList.remove("zoomed");
    state.lightboxOpen = false;
    updateBodyScrollLock();
  }

  /* ------------------------------------------------------------------------
     Side-by-Side Fixture Compare (Up to 3 Products + Room/Close-Up Toggle)
     ------------------------------------------------------------------------ */
  function getComparedProducts() {
    return state.compareIds.map((id) => state.productsById.get(id)).filter(Boolean);
  }

  function toggleCompare(productId) {
    const product = state.productsById.get(productId);
    if (!product) return;
    const idx = state.compareIds.indexOf(productId);
    if (idx >= 0) {
      state.compareIds.splice(idx, 1);
      state.compareViewIndex.delete(productId);
      showToast(`Removed ${product.model} from Compare`);
    } else {
      if (state.compareIds.length >= MAX_COMPARE) {
        showToast(`You can compare up to ${MAX_COMPARE} fixtures — remove one first.`);
        return;
      }
      state.compareIds.push(productId);
      showToast(`Added ${product.model} to Compare (${state.compareIds.length}/${MAX_COMPARE})`);
    }
    saveCompareList();
    renderCompareTray();
    renderProducts();
    if (state.modalProduct && state.modalProduct.id === productId) {
      updateModalVariantState();
    }
    if (el.compareModal?.classList.contains("open")) {
      if (state.compareIds.length === 0) {
        closeCompareModal();
      } else {
        renderCompareModal();
      }
    }
  }

  function clearCompare() {
    if (state.compareIds.length === 0) return;
    state.compareIds = [];
    state.compareViewIndex.clear();
    saveCompareList();
    renderCompareTray();
    renderProducts();
    if (state.modalProduct) updateModalVariantState();
    if (el.compareModal?.classList.contains("open")) {
      closeCompareModal();
    }
    showToast("Comparison cleared");
  }

  function renderCompareTray() {
    if (!el.compareTray || !el.compareTraySlots) return;
    const products = getComparedProducts();
    const count = products.length;

    if (count === 0) {
      el.compareTray.hidden = true;
      document.body.classList.remove("has-compare-tray");
      return;
    }

    el.compareTray.hidden = false;
    document.body.classList.add("has-compare-tray");
    if (el.compareTrayCount) el.compareTrayCount.textContent = `${count}/${MAX_COMPARE}`;

    const slotsHtml = products
      .map(
        (p) => `
      <div class="compare-tray-chip" title="${escapeHtml(p.model)} — ${escapeHtml(p.category)}">
        <img class="compare-tray-thumb" src="${escapeHtml(p.image)}" alt="${escapeHtml(p.model)}" draggable="false" />
        <span class="compare-tray-chip-model">${escapeHtml(p.model)}</span>
        <button type="button" class="compare-tray-chip-remove" data-compare-remove="${escapeHtml(p.id)}" aria-label="Remove ${escapeHtml(p.model)} from compare">&times;</button>
      </div>
    `
      )
      .join("");

    const emptySlotsCount = Math.max(0, MAX_COMPARE - count);
    const emptyHtml = Array.from({ length: emptySlotsCount })
      .map(() => `<div class="compare-tray-empty-slot">+ Add fixture</div>`)
      .join("");

    el.compareTraySlots.innerHTML = slotsHtml + emptyHtml;

    if (el.compareTrayOpenBtn) {
      el.compareTrayOpenBtn.textContent = count < 2 ? `Compare (${count}/3)` : `Compare Now (${count})`;
    }
  }

  function buildCompareWhatsAppUrl(products) {
    const lines = [
      "Hello DECOON Lights, I am comparing these fixtures on your online catalogue and would like your expert advice on which fits my space best:",
      "",
    ];
    products.forEach((p, idx) => {
      const v = getActiveVariant(p);
      const variants = p.variants || [];
      const sizeList =
        variants.length > 1
          ? variants
              .map((item) => item.size || item.model)
              .filter(Boolean)
              .slice(0, 4)
              .join(" / ")
          : v.size || "";
      const priceText = v.price !== null && v.price !== undefined ? formatINR(v.price) : "Price on Request";
      lines.push(
        `${idx + 1}. ${v.model || p.model} — ${p.category}${sizeList ? ` (${sizeList})` : ""} — ${priceText}`
      );
    });
    lines.push("", "Could you suggest which option works best and share availability / best pricing?");
    return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join("\n"))}`;
  }

  function renderCompareModal() {
    if (!el.compareGrid) return;
    const products = getComparedProducts();
    if (products.length === 0) {
      el.compareGrid.innerHTML = "";
      return;
    }

    // Highlight lowest numeric price when 2+ compared fixtures have listed prices
    const numericPrices = products
      .map((p) => {
        const v = getActiveVariant(p);
        return typeof v.price === "number" && !Number.isNaN(v.price) ? v.price : null;
      })
      .filter((val) => val !== null);
    const minPrice = numericPrices.length >= 2 ? Math.min(...numericPrices) : null;
    const allPricesEqual = numericPrices.length >= 2 && numericPrices.every((val) => val === minPrice);

    const colsHtml = products
      .map((p) => {
        const vIdx = state.activeVariantIndex.get(p.id) || 0;
        const activeV = getActiveVariant(p);
        const variants = p.variants || [];
        const gallery = p.gallery && p.gallery.length > 0 ? p.gallery : [p.image];
        const savedViewIdx = state.compareViewIndex.get(p.id) || 0;
        const viewIdx = savedViewIdx >= 0 && savedViewIdx < gallery.length ? savedViewIdx : 0;
        const activeImgSrc = gallery[viewIdx] || p.image;
        const saved = isShortlisted(p.id, vIdx);

        const priceVal = activeV.price;
        const isBestValue =
          minPrice !== null && !allPricesEqual && typeof priceVal === "number" && priceVal === minPrice;

        let priceRangeText = "";
        if (variants.length > 1) {
          const vPrices = variants.map((v) => v.price).filter((x) => typeof x === "number" && !Number.isNaN(x));
          if (vPrices.length > 1) {
            const lo = Math.min(...vPrices);
            const hi = Math.max(...vPrices);
            if (lo !== hi) {
              priceRangeText = `Range: ${formatINR(lo)} – ${formatINR(hi)}`;
            }
          }
        }

        const sizeSummary =
          variants.length > 1
            ? variants
                .map((v) => v.size || v.model)
                .filter(Boolean)
                .join(", ")
            : activeV.size || "Standard Showroom Spec";

        const viewPillsHtml =
          gallery.length > 1
            ? `<div class="compare-view-pills" role="group" aria-label="Switch image view for ${escapeHtml(p.model)}">
                ${gallery
                  .slice(0, 3)
                  .map((src, idx) => {
                    const label = getGalleryViewLabel(src, idx);
                    return `<button type="button" class="compare-view-pill ${idx === viewIdx ? "active" : ""}" data-compare-view-id="${escapeHtml(p.id)}" data-compare-view-idx="${idx}">${escapeHtml(label)}</button>`;
                  })
                  .join("")}
              </div>`
            : "";

        return `
          <article class="compare-col" data-compare-col-id="${escapeHtml(p.id)}">
            <button type="button" class="compare-col-remove" data-compare-remove="${escapeHtml(p.id)}" aria-label="Remove ${escapeHtml(p.model)} from comparison" title="Remove from compare">&times;</button>

            <div class="compare-media" data-tone="${escapeHtml(p.tone || "ambient")}">
              <img src="${escapeHtml(activeImgSrc)}" alt="${escapeHtml(p.name)} — ${escapeHtml(getGalleryViewLabel(activeImgSrc, viewIdx))}" draggable="false" />
            </div>
            ${viewPillsHtml}

            <div class="compare-col-head">
              <span class="compare-col-cat">${escapeHtml(p.category)}</span>
              <h3 class="compare-col-title">
                <button type="button" class="compare-title-link" data-compare-open-detail="${escapeHtml(p.id)}">${escapeHtml(activeV.model || p.model)}</button>
              </h3>
              <div class="compare-col-price-row">
                <span class="compare-col-price ${priceVal === null || priceVal === undefined ? "on-request" : ""}">${formatINR(priceVal)}</span>
                ${isBestValue ? `<span class="compare-value-badge">Lowest Price</span>` : ""}
              </div>
              ${priceRangeText ? `<span class="compare-col-range">${escapeHtml(priceRangeText)}</span>` : ""}
            </div>

            <dl class="compare-specs">
              <div class="compare-spec-row">
                <dt>Collection</dt>
                <dd>${escapeHtml(p.collection || p.category)}</dd>
              </div>
              <div class="compare-spec-row">
                <dt>Size / Options</dt>
                <dd>${escapeHtml(sizeSummary)}</dd>
              </div>
              <div class="compare-spec-row">
                <dt>Body Finish</dt>
                <dd>${escapeHtml(activeV.color || p.color || "Luxury Showroom Finish")}</dd>
              </div>
              <div class="compare-spec-row">
                <dt>Specifications</dt>
                <dd>${escapeHtml(p.specs || "Architectural LED Fixture")}</dd>
              </div>
              <div class="compare-spec-row">
                <dt>Photos</dt>
                <dd>${gallery.length} ${gallery.length === 1 ? "View" : "Views"} (${gallery
                  .slice(0, 3)
                  .map((s, i) => getGalleryViewLabel(s, i))
                  .join(" · ")})</dd>
              </div>
            </dl>

            <div class="compare-col-actions">
              <button type="button" class="btn btn-outline-dark compare-quote-btn ${saved ? "is-active-gold" : ""}" data-compare-shortlist="${escapeHtml(p.id)}">
                ${saved ? "✓ In Quote List" : "Add to Quote List"}
              </button>
              <button type="button" class="btn btn-outline-dark" data-compare-open-detail="${escapeHtml(p.id)}">
                Full Details
              </button>
            </div>
          </article>
        `;
      })
      .join("");

    const addSlotHtml =
      products.length < MAX_COMPARE
        ? `<div class="compare-col compare-col--empty">
            <div class="compare-empty-inner">
              <span class="compare-empty-plus" aria-hidden="true">+</span>
              <h3>Add ${products.length === 1 ? "2nd" : "3rd"} Fixture</h3>
              <p>Select up to ${MAX_COMPARE} fixtures from the catalogue to compare room views, dimensions, and pricing side by side.</p>
              <button type="button" class="btn btn-outline-dark" data-compare-browse="true">Browse Catalogue</button>
            </div>
          </div>`
        : "";

    el.compareGrid.innerHTML = colsHtml + addSlotHtml;
    if (el.compareWhatsappBtn) {
      el.compareWhatsappBtn.href = buildCompareWhatsAppUrl(products);
    }
  }

  function openCompareModal() {
    if (!el.compareModal) return;
    const products = getComparedProducts();
    if (products.length === 0) {
      showToast("Select at least 2 fixtures to compare.");
      return;
    }
    if (products.length === 1) {
      showToast("Tip: Add 1 or 2 more fixtures to compare side by side.");
    }
    renderCompareModal();
    el.compareModal.classList.add("open");
    updateBodyScrollLock();
    el.compareModalCloseBtn?.focus();
  }

  function closeCompareModal() {
    if (!el.compareModal) return;
    el.compareModal.classList.remove("open");
    updateBodyScrollLock();
  }

  /* ------------------------------------------------------------------------
     Mobile Hamburger Navigation Drawer
     ------------------------------------------------------------------------ */
  function openMobileNav() {
    if (!el.mobileNavDrawer) return;
    el.mobileNavDrawer.classList.add("open");
    el.mobileMenuBtn?.setAttribute("aria-expanded", "true");
    updateBodyScrollLock();
  }

  function closeMobileNav() {
    if (!el.mobileNavDrawer) return;
    el.mobileNavDrawer.classList.remove("open");
    el.mobileMenuBtn?.setAttribute("aria-expanded", "false");
    updateBodyScrollLock();
  }

  /* ------------------------------------------------------------------------
     Quote Shortlist Drawer (Variant-Keyed + Quantity Steppers)
     ------------------------------------------------------------------------ */
  function toggleShortlist(productId, explicitVariantIdx) {
    const vIdx = explicitVariantIdx !== undefined ? explicitVariantIdx : state.activeVariantIndex.get(productId) || 0;
    const key = makeShortlistKey(productId, vIdx);
    const idx = state.shortlist.findIndex((i) => i.key === key);
    const product = state.productsById.get(productId);
    const variant = product ? (product.variants || [])[vIdx] : null;
    const label = variant?.model || product?.model || "Fixture";

    if (idx >= 0) {
      state.shortlist.splice(idx, 1);
      showToast(`Removed ${label} from Quote List`);
    } else {
      state.shortlist.push({ key, id: productId, variantIdx: vIdx, qty: 1 });
      showToast(`Added ${label} to Quote List`);
    }
    saveShortlist();
    renderProducts();
    if (state.modalProduct && state.modalProduct.id === productId) {
      updateModalVariantState();
    }
    if (el.drawer.classList.contains("open")) {
      renderDrawer();
    }
    if (el.compareModal?.classList.contains("open")) {
      renderCompareModal();
    }
  }

  function updateShortlistQty(key, delta) {
    const idx = state.shortlist.findIndex((i) => i.key === key);
    if (idx < 0) return;
    const nextQty = (Number(state.shortlist[idx].qty) || 1) + delta;
    const pid = state.shortlist[idx].id;
    if (nextQty <= 0) {
      state.shortlist.splice(idx, 1);
      showToast("Removed from Quote List");
    } else {
      state.shortlist[idx].qty = nextQty;
    }
    saveShortlist();
    renderDrawer();
    renderProducts();
    if (state.modalProduct && state.modalProduct.id === pid) {
      updateModalVariantState();
    }
  }

  function removeShortlistKey(key) {
    const idx = state.shortlist.findIndex((i) => i.key === key);
    if (idx < 0) return;
    const pid = state.shortlist[idx].id;
    state.shortlist.splice(idx, 1);
    saveShortlist();
    renderDrawer();
    renderProducts();
    if (state.modalProduct && state.modalProduct.id === pid) {
      updateModalVariantState();
    }
    showToast("Removed from Quote List");
  }

  function updateShortlistBadge() {
    const totalQty = getTotalShortlistQty();
    const lines = state.shortlist.length;
    el.shortlistBadge.textContent = String(totalQty);
    if (el.contactShortlistLabel) {
      el.contactShortlistLabel.textContent =
        lines > 0
          ? `Attach my Quote List items (${lines} ${lines === 1 ? "item" : "items"}, ${totalQty} pcs selected)`
          : "Attach my Quote List items (0 selected)";
    }
  }

  function openDrawer() {
    renderDrawer();
    el.drawer.classList.add("open");
    updateBodyScrollLock();
  }

  function closeDrawer() {
    el.drawer.classList.remove("open");
    updateBodyScrollLock();
  }

  function getShortlistEntries() {
    return state.shortlist
      .map((entry) => {
        const product = state.productsById.get(entry.id) || state.products.find((p) => p.id === entry.id);
        if (!product) return null;
        const v = (product.variants || [])[entry.variantIdx] || {
          model: product.model,
          size: "",
          price: product.price,
        };
        const qty = Math.max(1, Number(entry.qty) || 1);
        return { key: entry.key, product, variant: v, qty };
      })
      .filter(Boolean);
  }

  function renderDrawer() {
    const entries = getShortlistEntries();

    if (entries.length === 0) {
      el.drawerBody.innerHTML = `
        <div class="drawer-empty">
          <p class="drawer-empty-title">Your Quote List is empty</p>
          <p class="drawer-empty-sub">Tap the bookmark icon on any fixture to shortlist multiple lights and sizes, adjust quantities, and send a single WhatsApp enquiry.</p>
        </div>
      `;
      el.drawerCount.textContent = "0 items";
      el.drawerTotal.textContent = "₹0";
      el.drawerWhatsappBtn.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent("Hello DECOON Lights, I would like a quote from your 2026 catalogue.")}`;
      return;
    }

    let total = 0;
    let totalUnits = 0;
    let hasOnRequest = false;
    el.drawerBody.innerHTML = entries
      .map(({ key, product, variant, qty }) => {
        totalUnits += qty;
        let linePriceText = "Price on Request";
        if (variant.price !== null && variant.price !== undefined) {
          const lineTotal = variant.price * qty;
          total += lineTotal;
          linePriceText = qty > 1 ? `${formatINR(lineTotal)} (${qty} × ${formatINR(variant.price)})` : formatINR(variant.price);
        } else {
          hasOnRequest = true;
        }
        return `
          <div class="drawer-item" data-shortlist-key="${escapeHtml(key)}">
            <img class="drawer-thumb" data-tone="${escapeHtml(product.tone || "ambient")}" src="${escapeHtml(product.image)}" alt="${escapeHtml(product.name)}" />
            <div>
              <div class="drawer-item-title">${escapeHtml(variant.model || product.model)}</div>
              <div class="drawer-item-sub">${escapeHtml(product.category)}${variant.size ? " • " + escapeHtml(variant.size) : ""}</div>
              <div class="drawer-item-controls">
                <div class="qty-stepper" aria-label="Quantity for ${escapeHtml(variant.model || product.model)}">
                  <button type="button" class="qty-btn" data-qty-key="${escapeHtml(key)}" data-qty-delta="-1" aria-label="Decrease quantity">&minus;</button>
                  <span class="qty-value">${qty}</span>
                  <button type="button" class="qty-btn" data-qty-key="${escapeHtml(key)}" data-qty-delta="1" aria-label="Increase quantity">+</button>
                </div>
                <div class="drawer-item-price">${escapeHtml(linePriceText)}</div>
              </div>
            </div>
            <button type="button" class="drawer-remove" data-remove-key="${escapeHtml(key)}" aria-label="Remove">&times;</button>
          </div>
        `;
      })
      .join("");

    el.drawerCount.textContent = `${entries.length} ${entries.length === 1 ? "item" : "items"} (${totalUnits} pcs)`;
    el.drawerTotal.textContent = hasOnRequest ? `${formatINR(total)} + POR` : formatINR(total);

    const lines = [
      "Hello DECOON Lights,",
      `I would like to request a quote for ${entries.length} shortlisted lighting fixture(s) (${totalUnits} total pcs):`,
      "",
      ...entries.map(({ product, variant, qty }, i) => {
        const sz = variant.size && !(variant.model || "").includes(variant.size) ? ` (${variant.size})` : "";
        const priceInfo =
          variant.price !== null && variant.price !== undefined
            ? `Qty: ${qty} × ${formatINR(variant.price)} = ${formatINR(variant.price * qty)}`
            : `Qty: ${qty} — Price on Request`;
        return `${i + 1}. ${variant.model || product.model}${sz} — ${product.category} — ${priceInfo}`;
      }),
      "",
      `Estimated Total: ${hasOnRequest ? `${formatINR(total)} + Price on Request items` : formatINR(total)}`,
      "Please share availability and best wholesale/retail pricing.",
    ];
    el.drawerWhatsappBtn.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join("\n"))}`;
  }

  /* ------------------------------------------------------------------------
     Contact Form Validation (Consistent for WhatsApp & Email)
     ------------------------------------------------------------------------ */
  function setFieldError(inputEl, message) {
    if (!inputEl) return;
    const wrap = inputEl.closest(".form-field");
    if (!wrap) return;
    let errEl = wrap.querySelector(".field-error-msg");
    if (message) {
      wrap.classList.add("has-error");
      inputEl.setAttribute("aria-invalid", "true");
      if (!errEl) {
        errEl = document.createElement("span");
        errEl.className = "field-error-msg";
        wrap.appendChild(errEl);
      }
      errEl.textContent = message;
    } else {
      wrap.classList.remove("has-error");
      inputEl.removeAttribute("aria-invalid");
      if (errEl) errEl.remove();
    }
  }

  function buildContactEnquiryPayload() {
    const name = (el.contactName?.value || "").trim();
    const phone = (el.contactPhone?.value || "").trim();
    const email = (el.contactEmail?.value || "").trim();
    const type = el.contactType?.value || "General Enquiry";
    const category = el.contactCategory?.value || "Multiple / Full Catalogue";
    const message = (el.contactMessage?.value || "").trim();

    let firstInvalid = null;

    if (!name) {
      setFieldError(el.contactName, "Please enter your full name or company name.");
      firstInvalid = firstInvalid || el.contactName;
    } else {
      setFieldError(el.contactName, "");
    }

    if (!phone) {
      setFieldError(el.contactPhone, "Please enter your phone or WhatsApp number.");
      firstInvalid = firstInvalid || el.contactPhone;
    } else {
      setFieldError(el.contactPhone, "");
    }

    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setFieldError(el.contactEmail, "Please enter a valid email address.");
      firstInvalid = firstInvalid || el.contactEmail;
    } else {
      setFieldError(el.contactEmail, "");
    }

    if (firstInvalid) {
      showToast("Please complete the highlighted required fields");
      firstInvalid.focus();
      return null;
    }

    const lines = [
      "Hello DECOON Lights,",
      `New Website Enquiry (${type})`,
      "",
      `• Name / Company: ${name}`,
      `• Phone / WhatsApp: ${phone}`,
      email ? `• Email: ${email}` : null,
      `• Category: ${category}`,
      message ? `• Details: ${message}` : null,
    ].filter(Boolean);

    if (el.contactIncludeShortlist?.checked) {
      const entries = getShortlistEntries();
      if (entries.length > 0) {
        const totalUnits = entries.reduce((s, e) => s + e.qty, 0);
        lines.push("", `Shortlisted Fixtures (${entries.length} items, ${totalUnits} pcs):`);
        entries.forEach(({ product, variant, qty }, idx) => {
          const sz = variant.size && !(variant.model || "").includes(variant.size) ? ` (${variant.size})` : "";
          const priceStr =
            variant.price !== null && variant.price !== undefined
              ? `Qty: ${qty} × ${formatINR(variant.price)} = ${formatINR(variant.price * qty)}`
              : `Qty: ${qty} — Price on Request`;
          lines.push(`${idx + 1}. ${variant.model || product.model}${sz} — ${product.category} — ${priceStr}`);
        });
      }
    }

    return {
      subject: `DECOON Lights Enquiry: ${type} — ${name}`,
      body: lines.join("\n"),
    };
  }

  function resetAllFilters() {
    state.similarToId = null;
    state.selectedCategory = "All";
    state.selectedFinish = "all";
    state.selectedPrice = "all";
    state.sortBy = "featured";
    state.searchQuery = "";
    el.searchInput.value = "";
    el.searchClearBtn.classList.remove("visible");
    el.finishFilter.value = "all";
    el.priceFilter.value = "all";
    el.sortSelect.value = "featured";
    applyFilters(true, "push");
  }

  /* ------------------------------------------------------------------------
     Event Bindings & Scroll Behaviors
     ------------------------------------------------------------------------ */
  function bindEvents() {
    // Live search with auto-scroll to #catalogue when searching from another section
    let searchTimer = null;
    el.searchInput.addEventListener("input", () => {
      const val = el.searchInput.value;
      el.searchClearBtn.classList.toggle("visible", val.length > 0);
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        const hadQuery = Boolean(state.searchQuery.trim());
        const hasQuery = Boolean(val.trim());
        state.similarToId = null;
        state.searchQuery = val;
        applyFilters(true, hadQuery !== hasQuery ? "push" : "replace");

        if (hasQuery) {
          const catEl = document.getElementById("catalogue");
          if (catEl) {
            const rect = catEl.getBoundingClientRect();
            const isOutOfView = rect.top > window.innerHeight * 0.55 || rect.bottom < 160;
            if (isOutOfView) {
              catEl.scrollIntoView({ behavior: "smooth", block: "start" });
            }
          }
        }
      }, 150);
    });

    el.searchClearBtn.addEventListener("click", () => {
      el.searchInput.value = "";
      el.searchClearBtn.classList.remove("visible");
      state.searchQuery = "";
      applyFilters(true, "push");
      el.searchInput.focus();
    });

    // Desktop Header Collections dropdown
    let dropdownCloseTimer = null;
    function setCollectionsDropdownOpen(isOpen) {
      if (!el.collectionsDropdown) return;
      clearTimeout(dropdownCloseTimer);
      el.collectionsDropdown.classList.toggle("open", isOpen);
      el.collectionsDropdownBtn?.setAttribute("aria-expanded", String(isOpen));
    }

    if (el.collectionsDropdown) {
      el.collectionsDropdown.addEventListener("mouseenter", () => {
        clearTimeout(dropdownCloseTimer);
        setCollectionsDropdownOpen(true);
      });
      el.collectionsDropdown.addEventListener("mouseleave", () => {
        dropdownCloseTimer = setTimeout(() => setCollectionsDropdownOpen(false), 140);
      });
    }

    if (el.collectionsDropdownBtn && el.collectionsDropdown) {
      el.collectionsDropdownBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        const next = !el.collectionsDropdown.classList.contains("open");
        setCollectionsDropdownOpen(next);
      });
    }
    if (el.collectionsDropdownMenu) {
      el.collectionsDropdownMenu.addEventListener("click", (e) => {
        const catBtn = e.target.closest("[data-dropdown-cat]");
        if (catBtn) {
          selectCategorySmart(catBtn.dataset.dropdownCat, { scrollToCatalogue: true });
          setCollectionsDropdownOpen(false);
          return;
        }
        if (e.target.closest("#dropdownOverviewLink")) {
          setCollectionsDropdownOpen(false);
        }
      });
    }

    // Mobile hamburger menu drawer & Collections accordion
    if (el.mobileMenuBtn) {
      el.mobileMenuBtn.addEventListener("click", openMobileNav);
    }
    if (el.mobileNavCloseBtn) {
      el.mobileNavCloseBtn.addEventListener("click", closeMobileNav);
    }
    if (el.mobileCollectionsToggle && el.mobileCollectionsSubmenu) {
      el.mobileCollectionsToggle.addEventListener("click", (e) => {
        e.stopPropagation();
        const isOpen = el.mobileCollectionsSubmenu.classList.toggle("open");
        el.mobileCollectionsToggle.setAttribute("aria-expanded", String(isOpen));
      });
    }
    if (el.mobileCollectionsSubmenu) {
      el.mobileCollectionsSubmenu.addEventListener("click", (e) => {
        const catBtn = e.target.closest("[data-mobile-cat]");
        if (!catBtn) return;
        selectCategorySmart(catBtn.dataset.mobileCat, { scrollToCatalogue: true });
        closeMobileNav();
      });
    }
    if (el.mobileNavDrawer) {
      el.mobileNavDrawer.addEventListener("click", (e) => {
        if (e.target.closest(".mobile-accordion-trigger") || e.target.closest(".mobile-collections-submenu")) {
          return;
        }
        if (e.target === el.mobileNavDrawer || e.target.closest(".mobile-nav-link")) {
          closeMobileNav();
        }
      });
    }

    // New Arrivals Carousel controls, scroll tracking & card click
    if (el.arrivalsPrevBtn && el.arrivalsTrack) {
      el.arrivalsPrevBtn.addEventListener("click", () => {
        el.arrivalsTrack.scrollBy({ left: -el.arrivalsTrack.clientWidth * 0.78, behavior: "smooth" });
      });
    }
    if (el.arrivalsNextBtn && el.arrivalsTrack) {
      el.arrivalsNextBtn.addEventListener("click", () => {
        el.arrivalsTrack.scrollBy({ left: el.arrivalsTrack.clientWidth * 0.78, behavior: "smooth" });
      });
    }
    if (el.arrivalsTrack) {
      el.arrivalsTrack.addEventListener("scroll", updateArrivalsCarouselUI, { passive: true });
      el.arrivalsTrack.addEventListener("click", (e) => {
        const card = e.target.closest("[data-open-modal]");
        if (card) openModal(card.dataset.openModal, { source: "arrivals" });
      });
    }
    if (el.viewAllNewBtn) {
      el.viewAllNewBtn.addEventListener("click", () => {
        selectCategorySmart("New Arrivals", { scrollToCatalogue: true });
      });
    }

    // Category rail scroll fades
    if (el.categoryPills) {
      el.categoryPills.addEventListener("scroll", updateCategoryRailFades, { passive: true });
    }
    window.addEventListener(
      "resize",
      () => {
        updateCategoryRailFades();
        updateArrivalsCarouselUI();
      },
      { passive: true }
    );

    // Smart auto-hide sticky filter bar on scroll down + Floating Back-to-Top button
    let lastScrollY = window.scrollY;
    window.addEventListener(
      "scroll",
      () => {
        const y = window.scrollY;
        if (el.backToTopBtn) {
          el.backToTopBtn.classList.toggle("visible", y > 700);
        }
        if (el.filterBar && window.innerWidth > 900) {
          const catEl = document.getElementById("catalogue");
          const catTop = catEl ? catEl.offsetTop : 800;
          const scrollingDown = y > lastScrollY + 8;
          const scrollingUp = y < lastScrollY - 8;
          if (y < catTop + 180) {
            el.filterBar.classList.remove("is-hidden");
          } else if (scrollingDown && !el.filterBar.contains(document.activeElement)) {
            el.filterBar.classList.add("is-hidden");
          } else if (scrollingUp) {
            el.filterBar.classList.remove("is-hidden");
          }
        }
        lastScrollY = y;
      },
      { passive: true }
    );

    if (el.backToTopBtn) {
      el.backToTopBtn.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    // Collection tiles
    el.collectionsGrid.addEventListener("click", (e) => {
      const btn = e.target.closest(".collection-card");
      if (!btn) return;
      selectCategorySmart(btn.dataset.category, { scrollToCatalogue: true });
    });

    // Category pills
    el.categoryPills.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill-btn");
      if (!btn) return;
      selectCategorySmart(btn.dataset.category, { scrollToCatalogue: false });
    });

    // Footer categories
    el.footerCategories.addEventListener("click", (e) => {
      const link = e.target.closest("[data-footer-cat]");
      if (!link) return;
      e.preventDefault();
      selectCategorySmart(link.dataset.footerCat, { scrollToCatalogue: true });
    });

    // Removable Active Filter Chips
    if (el.activeFiltersBar) {
      el.activeFiltersBar.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-remove-filter]");
        if (!btn) return;
        const key = btn.dataset.removeFilter;
        if (key === "all") {
          resetAllFilters();
          return;
        }
        if (key === "category") state.selectedCategory = "All";
        if (key === "finish") {
          state.selectedFinish = "all";
          if (el.finishFilter) el.finishFilter.value = "all";
        }
        if (key === "price") {
          state.selectedPrice = "all";
          if (el.priceFilter) el.priceFilter.value = "all";
        }
        if (key === "q") {
          state.searchQuery = "";
          if (el.searchInput) el.searchInput.value = "";
          if (el.searchClearBtn) el.searchClearBtn.classList.remove("visible");
        }
        if (key === "sort") {
          state.sortBy = "featured";
          if (el.sortSelect) el.sortSelect.value = "featured";
        }
        applyFilters(true, "push");
      });
    }

    // Concise Filters popover & one-tap chip controls
    function setFiltersPopoverOpen(isOpen) {
      if (!el.filtersPopover) return;
      el.filtersPopover.hidden = !isOpen;
      el.filtersPopoverBtn?.setAttribute("aria-expanded", String(isOpen));
    }

    if (el.filtersPopoverBtn && el.filtersPopover) {
      el.filtersPopoverBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        setFiltersPopoverOpen(el.filtersPopover.hidden);
      });
    }
    el.filtersPopoverCloseBtn?.addEventListener("click", () => setFiltersPopoverOpen(false));
    el.filtersPopoverDoneBtn?.addEventListener("click", () => setFiltersPopoverOpen(false));
    el.filtersPopoverResetBtn?.addEventListener("click", () => {
      state.selectedCategory = "All";
      state.selectedFinish = "all";
      state.selectedPrice = "all";
      if (el.finishFilter) el.finishFilter.value = "all";
      if (el.priceFilter) el.priceFilter.value = "all";
      applyFilters(true, "push");
    });

    if (el.categoryChipGroup) {
      el.categoryChipGroup.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-cat-val]");
        if (!btn) return;
        selectCategorySmart(btn.dataset.catVal, { scrollToCatalogue: false });
      });
    }

    if (el.priceChipGroup) {
      el.priceChipGroup.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-price-val]");
        if (!btn) return;
        state.similarToId = null;
        state.selectedPrice = btn.dataset.priceVal;
        if (el.priceFilter) el.priceFilter.value = state.selectedPrice;
        applyFilters(true, "push");
      });
    }

    if (el.finishChipGroup) {
      el.finishChipGroup.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-finish-val]");
        if (!btn) return;
        state.similarToId = null;
        state.selectedFinish = btn.dataset.finishVal;
        if (el.finishFilter) el.finishFilter.value = state.selectedFinish;
        applyFilters(true, "push");
      });
    }

    // Close header Collections dropdown or Filters popover when clicking outside
    document.addEventListener("click", (e) => {
      if (el.collectionsDropdown?.classList.contains("open") && !e.target.closest("#collectionsDropdown")) {
        setCollectionsDropdownOpen(false);
      }
      if (el.filtersPopover && !el.filtersPopover.hidden && !e.target.closest("#filtersPopoverWrap")) {
        setFiltersPopoverOpen(false);
      }
    });

    // Dropdown filters (synced selects + Sort)
    el.finishFilter.addEventListener("change", () => {
      state.similarToId = null;
      state.selectedFinish = el.finishFilter.value;
      applyFilters(true, "push");
    });
    el.priceFilter.addEventListener("change", () => {
      state.similarToId = null;
      state.selectedPrice = el.priceFilter.value;
      applyFilters(true, "push");
    });
    el.sortSelect.addEventListener("change", () => {
      state.sortBy = el.sortSelect.value;
      applyFilters(true, "push");
    });

    // Grid density toggle
    if (el.density4Btn && el.density3Btn) {
      el.density4Btn.addEventListener("click", () => setGridDensity("4", "push"));
      el.density3Btn.addEventListener("click", () => setGridDensity("3", "push"));
    }

    if (el.similarBannerClearBtn) {
      el.similarBannerClearBtn.addEventListener("click", clearSimilarFilter);
    }

    if (el.shareFiltersBtn) {
      el.shareFiltersBtn.addEventListener("click", () => {
        copyShareLink(window.location.href, "Shareable filter link copied!");
      });
    }

    el.resetFiltersBtn.addEventListener("click", resetAllFilters);
    el.emptyResetBtn.addEventListener("click", resetAllFilters);

    el.loadMoreBtn.addEventListener("click", () => {
      state.visibleCount += PAGE_SIZE;
      renderProducts();
    });

    // Product grid delegation
    el.productGrid.addEventListener("click", (e) => {
      const compareBtn = e.target.closest("[data-toggle-compare]");
      if (compareBtn) {
        e.stopPropagation();
        toggleCompare(compareBtn.dataset.toggleCompare);
        return;
      }
      const favBtn = e.target.closest("[data-toggle-shortlist]");
      if (favBtn) {
        e.stopPropagation();
        toggleShortlist(favBtn.dataset.toggleShortlist);
        return;
      }
      const similarBtn = e.target.closest("[data-find-similar]");
      if (similarBtn) {
        e.stopPropagation();
        activateSimilarFilter(similarBtn.dataset.findSimilar);
        return;
      }
      const vChip = e.target.closest(".variant-chip[data-variant-idx]");
      if (vChip) {
        const container = vChip.closest(".card-variants");
        state.activeVariantIndex.set(container.dataset.productId, Number(vChip.dataset.variantIdx));
        renderProducts();
        return;
      }
      const openTrigger = e.target.closest("[data-open-modal]");
      if (openTrigger) openModal(openTrigger.dataset.openModal, { source: "grid" });
    });

    // Modal controls (including Prev/Next, 3-Colour LED Mood Preview & Fullscreen Lightbox)
    el.modalCloseBtn.addEventListener("click", () => closeModal());
    el.modal.addEventListener("click", (e) => {
      if (e.target === el.modal) closeModal();
    });
    if (el.modalPrevBtn) {
      el.modalPrevBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        navigateModal(-1);
      });
    }
    if (el.modalNextBtn) {
      el.modalNextBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        navigateModal(1);
      });
    }
    if (el.modalFullscreenBtn) {
      el.modalFullscreenBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        openFullscreenLightbox();
      });
    }
    el.modalStage.addEventListener("click", (e) => {
      if (e.target.closest("button") || e.target.closest(".modal-stage-controls")) return;
      openFullscreenLightbox();
    });
    [el.modalLedMoodBar, el.lightboxLedMoodBar].forEach((bar) => {
      if (!bar) return;
      bar.addEventListener("click", (e) => {
        const btn = e.target.closest(".led-mood-btn[data-led-mood]");
        if (!btn) return;
        e.stopPropagation();
        setLedMood(btn.dataset.ledMood);
      });
    });
    if (el.lightbox) {
      el.lightboxCloseBtn?.addEventListener("click", closeFullscreenLightbox);
      el.lightbox.addEventListener("click", (e) => {
        if (e.target === el.lightbox) closeFullscreenLightbox();
      });
      el.lightboxStage?.addEventListener("click", () => {
        el.lightboxStage.classList.toggle("zoomed");
      });
    }
    el.modalThumbs.addEventListener("click", (e) => {
      const btn = e.target.closest(".modal-thumb-btn");
      if (!btn) return;
      el.modalMainImg.src = btn.dataset.thumbSrc;
      el.modalStage.classList.remove("zoomed");
      el.modalThumbs.querySelectorAll(".modal-thumb-btn").forEach((b) => b.classList.toggle("active", b === btn));
    });
    el.modalVariantsList.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-modal-variant]");
      if (!btn || !state.modalProduct) return;
      state.activeVariantIndex.set(state.modalProduct.id, Number(btn.dataset.modalVariant));
      updateModalVariantState();
      renderProducts();
      syncUrlFromState("push");
    });
    el.modalShortlistBtn.addEventListener("click", () => {
      if (state.modalProduct) toggleShortlist(state.modalProduct.id);
    });
    if (el.modalCompareBtn) {
      el.modalCompareBtn.addEventListener("click", () => {
        if (state.modalProduct) toggleCompare(state.modalProduct.id);
      });
    }
    el.modalCopyBtn.addEventListener("click", async () => {
      if (!state.modalProduct) return;
      const v = getActiveVariant(state.modalProduct);
      const code = v.model || state.modalProduct.model;
      try {
        await navigator.clipboard.writeText(code);
        showToast(`Copied model code: ${code}`);
      } catch {
        showToast(`Model code: ${code}`);
      }
    });
    if (el.modalShareBtn) {
      el.modalShareBtn.addEventListener("click", () => {
        if (!state.modalProduct) return;
        const vIdx = state.activeVariantIndex.get(state.modalProduct.id) || 0;
        const shareUrl = buildProductShareUrl(state.modalProduct, vIdx);
        copyShareLink(shareUrl, `Product link copied for ${state.modalProduct.model}!`);
      });
    }
    if (el.modalSimilarGrid) {
      el.modalSimilarGrid.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-modal-switch]");
        if (btn) openModal(btn.dataset.modalSwitch, { keepNavList: true });
      });
    }
    if (el.modalViewAllSimilarBtn) {
      el.modalViewAllSimilarBtn.addEventListener("click", () => {
        if (!state.modalProduct) return;
        const pid = state.modalProduct.id;
        closeModal({ updateUrl: false });
        activateSimilarFilter(pid);
      });
    }

    // Side-by-Side Compare Tray & Modal Controls
    if (el.compareTraySlots) {
      el.compareTraySlots.addEventListener("click", (e) => {
        const rmBtn = e.target.closest("[data-compare-remove]");
        if (rmBtn) {
          e.stopPropagation();
          toggleCompare(rmBtn.dataset.compareRemove);
        }
      });
    }
    el.compareTrayClearBtn?.addEventListener("click", clearCompare);
    el.compareTrayOpenBtn?.addEventListener("click", openCompareModal);

    if (el.compareModal) {
      el.compareModalCloseBtn?.addEventListener("click", closeCompareModal);
      el.compareModal.addEventListener("click", (e) => {
        if (e.target === el.compareModal) closeCompareModal();
      });
      el.compareModalClearBtn?.addEventListener("click", clearCompare);
      el.compareModalAddMoreBtn?.addEventListener("click", closeCompareModal);
      el.compareGrid?.addEventListener("click", (e) => {
        const viewBtn = e.target.closest("[data-compare-view-id]");
        if (viewBtn) {
          const pid = viewBtn.dataset.compareViewId;
          const idx = Number(viewBtn.dataset.compareViewIdx) || 0;
          state.compareViewIndex.set(pid, idx);
          renderCompareModal();
          return;
        }
        const rmBtn = e.target.closest("[data-compare-remove]");
        if (rmBtn) {
          toggleCompare(rmBtn.dataset.compareRemove);
          return;
        }
        const slBtn = e.target.closest("[data-compare-shortlist]");
        if (slBtn) {
          toggleShortlist(slBtn.dataset.compareShortlist);
          return;
        }
        const detailBtn = e.target.closest("[data-compare-open-detail]");
        if (detailBtn) {
          const pid = detailBtn.dataset.compareOpenDetail;
          closeCompareModal();
          openModal(pid, { source: "grid" });
          return;
        }
        const browseBtn = e.target.closest("[data-compare-browse]");
        if (browseBtn) {
          closeCompareModal();
        }
      });
    }

    // Drawer controls (with quantity stepper & variant-keyed removal)
    el.shortlistToggleBtn.addEventListener("click", openDrawer);
    el.drawerCloseBtn.addEventListener("click", closeDrawer);
    el.drawer.addEventListener("click", (e) => {
      if (e.target === el.drawer) closeDrawer();
    });
    el.drawerBody.addEventListener("click", (e) => {
      const qtyBtn = e.target.closest("[data-qty-key]");
      if (qtyBtn) {
        updateShortlistQty(qtyBtn.dataset.qtyKey, Number(qtyBtn.dataset.qtyDelta));
        return;
      }
      const rm = e.target.closest("[data-remove-key]");
      if (rm) removeShortlistKey(rm.dataset.removeKey);
    });
    el.drawerClearBtn.addEventListener("click", () => {
      if (state.shortlist.length === 0) return;
      state.shortlist = [];
      saveShortlist();
      renderDrawer();
      renderProducts();
      if (state.modalProduct) updateModalVariantState();
      if (el.compareModal?.classList.contains("open")) renderCompareModal();
      showToast("Quote List cleared");
    });

    // Contact Us Enquiry Form (Consistent validation for both WhatsApp & Email)
    [el.contactName, el.contactPhone, el.contactEmail].forEach((inp) => {
      if (!inp) return;
      inp.addEventListener("input", () => setFieldError(inp, ""));
    });

    if (el.contactForm) {
      el.contactForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = buildContactEnquiryPayload();
        if (!payload) return;
        const waUrl = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(payload.body)}`;
        window.open(waUrl, "_blank", "noopener,noreferrer");
        showToast("Opening WhatsApp with your enquiry...");
      });
    }
    if (el.contactEmailSubmitBtn) {
      el.contactEmailSubmitBtn.addEventListener("click", () => {
        const payload = buildContactEnquiryPayload();
        if (!payload) return;
        const mailUrl = `mailto:info@decoonlights.com?subject=${encodeURIComponent(payload.subject)}&body=${encodeURIComponent(payload.body)}`;
        window.location.href = mailUrl;
        showToast("Opening your email client...");
      });
    }

    // Browser Back / Forward navigation sync
    window.addEventListener("popstate", () => {
      restoreStateFromUrl(false);
    });

    // Keyboard shortcuts: Escape + Left/Right modal navigation
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (state.lightboxOpen) {
          closeFullscreenLightbox();
        } else if (el.compareModal?.classList.contains("open")) {
          closeCompareModal();
        } else if (el.modal.classList.contains("open")) {
          closeModal();
        } else if (el.drawer.classList.contains("open")) {
          closeDrawer();
        } else if (el.mobileNavDrawer && el.mobileNavDrawer.classList.contains("open")) {
          closeMobileNav();
        } else if (el.filtersPopover && !el.filtersPopover.hidden) {
          setFiltersPopoverOpen(false);
        } else if (el.collectionsDropdown?.classList.contains("open")) {
          setCollectionsDropdownOpen(false);
        }
        return;
      }

      if (
        el.modal.classList.contains("open") &&
        !state.lightboxOpen &&
        !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName || "")
      ) {
        if (e.key === "ArrowLeft") {
          e.preventDefault();
          navigateModal(-1);
        } else if (e.key === "ArrowRight") {
          e.preventDefault();
          navigateModal(1);
        }
      }

      // Block casual Ctrl+S / Cmd+S page save shortcut
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
        e.preventDefault();
        showToast("Catalogue images are © DECOON Lights — use Share Link or WhatsApp to enquire.");
      }
    });

    // Image anti-save / anti-copy deterrents (desktop right-click, drag-save & mobile long-press)
    let lastProtectToastAt = 0;
    const PROTECTED_MEDIA_SELECTOR =
      "img, .product-media, .arrival-media, .collection-card, .modal-stage, .lightbox-stage, .modal-thumb-btn, .modal-similar-card, .drawer-thumb, .hero-media, .about-media-frame, .similar-banner-left, .compare-media, .compare-tray-thumb";

    document.addEventListener("contextmenu", (e) => {
      if (e.target.closest(PROTECTED_MEDIA_SELECTOR)) {
        e.preventDefault();
        const now = Date.now();
        if (now - lastProtectToastAt > 5000) {
          lastProtectToastAt = now;
          showToast("Images are © DECOON Lights — use Share Link or WhatsApp to enquire.");
        }
      }
    });

    document.addEventListener("dragstart", (e) => {
      if (e.target.closest(PROTECTED_MEDIA_SELECTOR)) {
        e.preventDefault();
      }
    });
  }

  /* ------------------------------------------------------------------------
     AI Space Advisor (ChatGPT / Claude / Gemini Prompt Launcher)
     ------------------------------------------------------------------------ */
  function initAiAdvisor() {
    const fabBtn = document.getElementById("aiAdvisorFabBtn");
    const modal = document.getElementById("aiAdvisorModal");
    const closeBtn = document.getElementById("aiAdvisorCloseBtn");
    const roomChips = Array.from(document.querySelectorAll("#aiRoomChips .ai-chip"));
    const notesInput = document.getElementById("aiSpaceNotes");
    const platformTabs = Array.from(document.querySelectorAll("#aiPlatformTabs .ai-tab"));
    const promptPreview = document.getElementById("aiPromptPreview");
    const copyBtn = document.getElementById("aiCopyPromptBtn");
    const openPrimaryBtn = document.getElementById("aiOpenPrimaryBtn");

    if (!fabBtn || !modal || !promptPreview || !openPrimaryBtn) return;

    const SKILL_URL = "https://rahuljava89.github.io/decoon-lights-catalogue/skills/decoon-lights-advisor/SKILL.md";
    const CATALOG_URL = "https://rahuljava89.github.io/decoon-lights-catalogue/data/gemini_catalog_index.md";
    const PLATFORMS = {
      chatgpt: { label: "ChatGPT", url: "https://chatgpt.com/", prefillParam: "q" },
      claude: { label: "Claude", url: "https://claude.ai/new", prefillParam: "q" },
      gemini: { label: "Gemini", url: "https://gemini.google.com/app", prefillParam: null },
    };

    let selectedPlatform = "chatgpt";
    const selectedRooms = new Set();

    function buildPrompt() {
      const platform = PLATFORMS[selectedPlatform];
      const rooms = Array.from(selectedRooms);
      const notes = (notesInput?.value || "").trim();

      const totalCount = state.products.length || 900;
      const lines = [
        "Act as the DECOON Lights Space Advisor using this official skill and catalogue:",
        `- Skill instructions: ${SKILL_URL}`,
        `- Live product catalogue (${totalCount} items): ${CATALOG_URL}`,
        "",
        "If you cannot open links, tell me so I can attach the downloaded `decoon-lights-catalogue-index.md` file. I will also upload a photo of my space.",
        "",
      ];

      if (rooms.length > 0 || notes) {
        lines.push("My space details:");
        if (rooms.length > 0) lines.push(`- Room / Area: ${rooms.join(", ")}`);
        if (notes) lines.push(`- Notes / Budget / Style: ${notes}`);
        lines.push("");
      }

      lines.push(
        "Please analyze my space photo and description, then recommend 4 to 6 real matching DECOON Lights fixtures strictly from the catalogue index.",
        "For each item include: exact Model & Name, Category & Finish, INR Price (or Price on Request), 1-line reason it fits, and the EXACT clickable `https://rahuljava89.github.io/decoon-lights-catalogue/?product=...` link copied verbatim from the catalogue.",
        "Do NOT invent product IDs, prices, or URLs. Also suggest 1–2 category browse links and end with WhatsApp enquiry: https://wa.me/919814441802 (+91 98144 41802)."
      );

      if (selectedPlatform === "gemini") {
        lines.push("", "(If you have my `decoon-lights-advisor` Skill enabled, follow it strictly.)");
      }

      return lines.join("\n");
    }

    function updateUi() {
      const prompt = buildPrompt();
      const platform = PLATFORMS[selectedPlatform];
      promptPreview.value = prompt;
      openPrimaryBtn.textContent = `Copy Prompt & Open ${platform.label} →`;

      if (platform.prefillParam) {
        const encoded = encodeURIComponent(prompt);
        // Keep query URL within safe browser limits; clipboard always holds the full prompt
        openPrimaryBtn.href =
          encoded.length <= 2400 ? `${platform.url}?${platform.prefillParam}=${encoded}` : platform.url;
      } else {
        openPrimaryBtn.href = platform.url;
      }
    }

    async function copyPrompt(silent = false) {
      const text = promptPreview.value;
      try {
        await navigator.clipboard.writeText(text);
        if (!silent) showToast("Prompt copied! Paste it with your space photo.");
        return true;
      } catch {
        promptPreview.focus();
        promptPreview.select();
        try {
          document.execCommand("copy");
          if (!silent) showToast("Prompt copied! Paste it with your space photo.");
          return true;
        } catch {
          if (!silent) showToast("Select and copy the prompt above.");
          return false;
        }
      }
    }

    function openAdvisorModal() {
      updateUi();
      modal.classList.add("open");
      document.body.style.overflow = "hidden";
    }

    function closeAdvisorModal() {
      modal.classList.remove("open");
      if (!isAnyOverlayOpen()) {
        document.body.style.overflow = "";
      }
    }

    fabBtn.addEventListener("click", openAdvisorModal);
    closeBtn?.addEventListener("click", closeAdvisorModal);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeAdvisorModal();
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modal.classList.contains("open")) {
        closeAdvisorModal();
      }
    });

    roomChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        const room = chip.dataset.room || "";
        if (selectedRooms.has(room)) {
          selectedRooms.delete(room);
          chip.classList.remove("active");
        } else {
          selectedRooms.add(room);
          chip.classList.add("active");
        }
        updateUi();
      });
    });

    notesInput?.addEventListener("input", updateUi);

    platformTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const ai = tab.dataset.ai;
        if (!ai || !PLATFORMS[ai]) return;
        selectedPlatform = ai;
        platformTabs.forEach((t) => {
          const isActive = t === tab;
          t.classList.toggle("active", isActive);
          t.setAttribute("aria-selected", String(isActive));
        });
        updateUi();
      });
    });

    copyBtn?.addEventListener("click", () => copyPrompt(false));
    openPrimaryBtn.addEventListener("click", () => {
      copyPrompt(true);
      showToast(`Prompt copied! Upload your space photo in ${PLATFORMS[selectedPlatform].label}.`);
    });

    updateUi();
  }

  document.addEventListener("DOMContentLoaded", () => {
    init();
    initAiAdvisor();
  });
})();
