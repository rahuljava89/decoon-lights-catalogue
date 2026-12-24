/* ==========================================================================
   DECOON Lights — Static Product Catalogue Application Logic
   Zero-dependency vanilla JavaScript with New Arrivals showcase & fast filters
   ========================================================================== */

(function () {
  "use strict";

  const PAGE_SIZE = 36;
  const WHATSAPP_NUMBER = "919814441802";
  const STORAGE_KEY = "decoon_lights_shortlist_v1";

  const state = {
    brand: null,
    categories: [],
    products: [],
    productsById: new Map(),
    filtered: [],
    selectedCategory: "All",
    selectedFinish: "all",
    selectedPrice: "all",
    sortBy: "featured",
    searchQuery: "",
    similarToId: null,
    visibleCount: PAGE_SIZE,
    activeVariantIndex: new Map(),
    shortlist: loadShortlist(),
    modalProduct: null,
  };

  const el = {
    searchInput: document.getElementById("searchInput"),
    searchClearBtn: document.getElementById("searchClearBtn"),
    shortlistToggleBtn: document.getElementById("shortlistToggleBtn"),
    shortlistBadge: document.getElementById("shortlistBadge"),
    metricTotal: document.getElementById("metricTotal"),
    metricCategories: document.getElementById("metricCategories"),
    metricNew: document.getElementById("metricNew"),
    aboutDesignCount: document.getElementById("aboutDesignCount"),
    arrivalsTrack: document.getElementById("arrivalsTrack"),
    arrivalsPrevBtn: document.getElementById("arrivalsPrevBtn"),
    arrivalsNextBtn: document.getElementById("arrivalsNextBtn"),
    viewAllNewBtn: document.getElementById("viewAllNewBtn"),
    collectionsGrid: document.getElementById("collectionsGrid"),
    categoryPills: document.getElementById("categoryPills"),
    finishFilter: document.getElementById("finishFilter"),
    priceFilter: document.getElementById("priceFilter"),
    sortSelect: document.getElementById("sortSelect"),
    density4Btn: document.getElementById("density4Btn"),
    density3Btn: document.getElementById("density3Btn"),
    similarBanner: document.getElementById("similarBanner"),
    similarBannerImg: document.getElementById("similarBannerImg"),
    similarBannerTitle: document.getElementById("similarBannerTitle"),
    similarBannerClearBtn: document.getElementById("similarBannerClearBtn"),
    resultsSummary: document.getElementById("resultsSummary"),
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
    modalCopyBtn: document.getElementById("modalCopyBtn"),
    modalSimilarSection: document.getElementById("modalSimilarSection"),
    modalSimilarGrid: document.getElementById("modalSimilarGrid"),
    modalViewAllSimilarBtn: document.getElementById("modalViewAllSimilarBtn"),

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

    toast: document.getElementById("toast"),
  };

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

  function loadShortlist() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = JSON.parse(raw || "[]");
      return Array.isArray(parsed) ? parsed : [];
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

  function isShortlisted(productId) {
    return state.shortlist.some((item) => item.id === productId);
  }

  function getActiveVariant(product) {
    const idx = state.activeVariantIndex.get(product.id) || 0;
    const variants = product.variants || [];
    return variants[idx] || { model: product.model, size: "", color: product.color, price: product.price };
  }

  function buildWhatsAppUrl(product, variant) {
    const v = variant || getActiveVariant(product);
    const modelStr = v.model || product.model;
    const sizeStr = v.size && !modelStr.includes(v.size) ? ` (${v.size})` : "";
    const priceStr = v.price !== null && v.price !== undefined ? formatINR(v.price) : "Price on Request";
    const msg = [
      "Hello DECOON Lights,",
      "I would like to enquire about:",
      `• Model: ${modelStr}${sizeStr}`,
      `• Category: ${product.category}`,
      product.color ? `• Finish: ${product.color}` : null,
      `• Listed Price: ${priceStr}`,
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

      const newItems = state.products.filter((p) => p.isNew);
      const roomViewCount = state.products.filter((p) => p.hasRoomView).length;
      el.metricTotal.textContent = state.products.length.toLocaleString("en-IN");
      el.metricCategories.textContent = String(state.categories.length);
      if (el.metricNew) el.metricNew.textContent = String(newItems.length);
      if (el.aboutDesignCount) el.aboutDesignCount.textContent = `${state.products.length.toLocaleString("en-IN")}+`;

      populateFinishFilter();
      renderNewArrivals(newItems);
      renderCollections();
      renderCategoryPills(newItems.length, roomViewCount);
      renderFooterCategories();
      updateShortlistBadge();

      const params = new URLSearchParams(window.location.search);
      const urlCat = params.get("category");
      if (urlCat && state.categories.some((c) => c.name.toLowerCase() === urlCat.toLowerCase())) {
        state.selectedCategory = state.categories.find((c) => c.name.toLowerCase() === urlCat.toLowerCase()).name;
      }
      const urlQuery = params.get("q");
      if (urlQuery) {
        state.searchQuery = urlQuery;
        if (el.searchInput) el.searchInput.value = urlQuery;
        if (el.searchClearBtn) el.searchClearBtn.classList.add("visible");
      }

      applyFilters();
      bindEvents();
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
  }

  function renderNewArrivals(newItems) {
    if (!el.arrivalsTrack || newItems.length === 0) return;
    el.arrivalsTrack.innerHTML = newItems
      .map((p) => {
        const priceLabel = p.price !== null && p.price !== undefined ? formatINR(p.price) : "Price on Request";
        return `
          <article class="arrival-card" data-open-modal="${escapeHtml(p.id)}">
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

  function renderFooterCategories() {
    el.footerCategories.innerHTML = state.categories
      .map(
        (cat) =>
          `<li><a href="#catalogue" data-footer-cat="${escapeHtml(cat.name)}">${escapeHtml(cat.name)} (${cat.count})</a></li>`
      )
      .join("");
  }

  function getSimilarProducts(product) {
    if (!product) return [];
    if (Array.isArray(product.similar) && product.similar.length > 0) {
      return product.similar.map((id) => state.productsById.get(id)).filter(Boolean);
    }
    return state.products
      .filter((p) => p.id !== product.id && p.category === product.category)
      .slice(0, 6);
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
    applyFilters(true);
    const catEl = document.getElementById("catalogue");
    if (catEl) catEl.scrollIntoView({ behavior: "smooth", block: "start" });
    showToast(`Showing fixtures visually similar to ${ref.model}`);
  }

  function clearSimilarFilter() {
    if (!state.similarToId) return;
    state.similarToId = null;
    applyFilters(true);
  }

  function applyFilters(resetPagination = true) {
    if (resetPagination) {
      state.visibleCount = PAGE_SIZE;
    }

    const q = state.searchQuery.trim().toLowerCase();
    const tokens = q ? q.split(/\s+/).filter(Boolean) : [];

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
      list = state.products.filter((p) => {
        if (state.selectedCategory === "New Arrivals") {
          if (!p.isNew) return false;
        } else if (state.selectedCategory === "Room Views") {
          if (!p.hasRoomView) return false;
        } else if (state.selectedCategory !== "All" && p.category !== state.selectedCategory) {
          return false;
        }
        if (state.selectedFinish !== "all") {
          if (!(p.color || "").toLowerCase().includes(state.selectedFinish)) {
            return false;
          }
        }
        if (state.selectedPrice !== "all") {
          if (state.selectedPrice === "request") {
            if (p.price !== null) return false;
          } else {
            if (p.price === null) return false;
            const [lo, hi] = state.selectedPrice.split("-").map(Number);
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
    renderProducts();
  }

  function syncActiveCategoryUI() {
    el.collectionsGrid.querySelectorAll(".collection-card").forEach((btn) => {
      btn.classList.toggle("active", !state.similarToId && btn.dataset.category === state.selectedCategory);
    });
    el.categoryPills.querySelectorAll(".pill-btn").forEach((btn) => {
      const active = !state.similarToId && btn.dataset.category === state.selectedCategory;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
    });

    const hasActiveFilters =
      Boolean(state.similarToId) ||
      state.selectedCategory !== "All" ||
      state.selectedFinish !== "all" ||
      state.selectedPrice !== "all" ||
      state.searchQuery.trim() !== "";
    el.resetFiltersBtn.classList.toggle("visible", hasActiveFilters);
  }

  function renderProductCard(p) {
    const vIdx = state.activeVariantIndex.get(p.id) || 0;
    const variants = p.variants || [];
    const activeV = variants[vIdx] || { model: p.model, size: "", price: p.price };
    const saved = isShortlisted(p.id);
    const hasMultiVariants = variants.length > 1;
    const photoCount = Array.isArray(p.gallery) ? p.gallery.length : 1;
    const isRefCard = state.similarToId === p.id;

    const priceHtml =
      activeV.price !== null && activeV.price !== undefined
        ? `<span class="price-value">${formatINR(activeV.price)}</span>${
            hasMultiVariants ? `<span class="price-caption">${escapeHtml(activeV.size || activeV.model)}</span>` : ""
          }`
        : `<span class="price-request">Price on Request</span>`;

    const variantsHtml = hasMultiVariants
      ? `<div class="card-variants" data-product-id="${escapeHtml(p.id)}">
          ${variants
            .slice(0, 4)
            .map((v, i) => {
              const label = v.size || v.model.split("/").pop() || `Opt ${i + 1}`;
              return `<button type="button" class="variant-chip ${i === vIdx ? "active" : ""}" data-variant-idx="${i}">${escapeHtml(label)}</button>`;
            })
            .join("")}
          ${variants.length > 4 ? `<span class="variant-chip">+${variants.length - 4}</span>` : ""}
        </div>`
      : "";

    return `
      <article class="product-card ${isRefCard ? "is-similar-ref" : ""}" data-id="${escapeHtml(p.id)}">
        <div class="product-media" data-tone="${escapeHtml(p.tone || "ambient")}" data-open-modal="${escapeHtml(p.id)}">
          <div class="media-badges">
            <div class="badge-stack">
              <span class="cat-tag">${escapeHtml(isRefCard ? "Selected" : p.category)}</span>
              ${p.isNew ? `<span class="new-tag">New</span>` : ""}
              ${photoCount > 1 ? `<span class="photos-tag">${photoCount} Views</span>` : ""}
            </div>
            <div class="media-action-btns">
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
          <span class="quick-view-hint">Quick View</span>
        </div>

        <div class="product-body">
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

  function openModal(productId) {
    const product = state.productsById.get(productId) || state.products.find((p) => p.id === productId);
    if (!product) return;
    state.modalProduct = product;

    el.modalVisual.dataset.tone = product.tone || "ambient";
    el.modalStage.classList.remove("zoomed");
    el.modalMainImg.src = product.image;
    el.modalMainImg.alt = product.name;

    const gallery = product.gallery && product.gallery.length > 1 ? product.gallery : [];
    if (gallery.length > 1) {
      el.modalThumbs.hidden = false;
      el.modalThumbs.innerHTML = gallery
        .map((src, idx) => {
          const isStaged = src.includes("ai_staged_") || src.includes("xl_ai_");
          const isDetail = src.includes("ai_detail_");
          const label = isStaged ? "Room View" : isDetail ? "Close-Up" : idx === 0 ? "Primary" : "Studio View";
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

    el.modal.classList.add("open");
    document.body.style.overflow = "hidden";
    el.modalCloseBtn.focus();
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
    const saved = isShortlisted(p.id);
    el.modalShortlistBtn.textContent = saved ? "Remove from Quote List" : "Add to Quote List";
  }

  function closeModal() {
    el.modal.classList.remove("open");
    document.body.style.overflow = "";
    state.modalProduct = null;
  }

  function toggleShortlist(productId) {
    const idx = state.shortlist.findIndex((i) => i.id === productId);
    if (idx >= 0) {
      state.shortlist.splice(idx, 1);
      showToast("Removed from Quote List");
    } else {
      const vIdx = state.activeVariantIndex.get(productId) || 0;
      state.shortlist.push({ id: productId, variantIdx: vIdx });
      showToast("Added to Quote List");
    }
    saveShortlist();
    renderProducts();
    if (state.modalProduct && state.modalProduct.id === productId) {
      updateModalVariantState();
    }
    if (el.drawer.classList.contains("open")) {
      renderDrawer();
    }
  }

  function updateShortlistBadge() {
    el.shortlistBadge.textContent = String(state.shortlist.length);
    if (el.contactShortlistLabel) {
      const n = state.shortlist.length;
      el.contactShortlistLabel.textContent =
        n > 0
          ? `Attach my Quote List items (${n} ${n === 1 ? "fixture" : "fixtures"} selected)`
          : "Attach my Quote List items (0 selected)";
    }
  }

  function openDrawer() {
    renderDrawer();
    el.drawer.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeDrawer() {
    el.drawer.classList.remove("open");
    document.body.style.overflow = "";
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
        return { product, variant: v };
      })
      .filter(Boolean);
  }

  function renderDrawer() {
    const entries = getShortlistEntries();

    if (entries.length === 0) {
      el.drawerBody.innerHTML = `
        <div class="drawer-empty">
          <p class="drawer-empty-title">Your Quote List is empty</p>
          <p class="drawer-empty-sub">Tap the bookmark icon on any fixture to shortlist multiple lights and send a single WhatsApp enquiry.</p>
        </div>
      `;
      el.drawerCount.textContent = "0 items";
      el.drawerTotal.textContent = "₹0";
      el.drawerWhatsappBtn.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent("Hello DECOON Lights, I would like a quote from your 2026 catalogue.")}`;
      return;
    }

    let total = 0;
    let hasOnRequest = false;
    el.drawerBody.innerHTML = entries
      .map(({ product, variant }) => {
        if (variant.price !== null && variant.price !== undefined) {
          total += variant.price;
        } else {
          hasOnRequest = true;
        }
        return `
          <div class="drawer-item">
            <img class="drawer-thumb" data-tone="${escapeHtml(product.tone || "ambient")}" src="${escapeHtml(product.image)}" alt="${escapeHtml(product.name)}" />
            <div>
              <div class="drawer-item-title">${escapeHtml(variant.model || product.model)}</div>
              <div class="drawer-item-sub">${escapeHtml(product.category)}${variant.size ? " • " + escapeHtml(variant.size) : ""}</div>
              <div class="drawer-item-price">${formatINR(variant.price)}</div>
            </div>
            <button type="button" class="drawer-remove" data-remove-id="${escapeHtml(product.id)}" aria-label="Remove">&times;</button>
          </div>
        `;
      })
      .join("");

    el.drawerCount.textContent = `${entries.length} ${entries.length === 1 ? "item" : "items"}`;
    el.drawerTotal.textContent = hasOnRequest ? `${formatINR(total)} + POR` : formatINR(total);

    const lines = [
      "Hello DECOON Lights,",
      `I would like to request a quote for ${entries.length} shortlisted lighting fixture(s):`,
      "",
      ...entries.map(({ product, variant }, i) => {
        const sz = variant.size && !(variant.model || "").includes(variant.size) ? ` (${variant.size})` : "";
        return `${i + 1}. ${variant.model || product.model}${sz} — ${product.category} — ${formatINR(variant.price)}`;
      }),
      "",
      "Please share availability and best wholesale/retail pricing.",
    ];
    el.drawerWhatsappBtn.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join("\n"))}`;
  }

  function buildContactEnquiryPayload() {
    const name = (el.contactName?.value || "").trim();
    const phone = (el.contactPhone?.value || "").trim();
    const email = (el.contactEmail?.value || "").trim();
    const type = el.contactType?.value || "General Enquiry";
    const category = el.contactCategory?.value || "Multiple / Full Catalogue";
    const message = (el.contactMessage?.value || "").trim();

    if (!name || !phone) {
      showToast("Please enter your name and phone / WhatsApp number");
      if (!name) el.contactName?.focus();
      else el.contactPhone?.focus();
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
        lines.push("", `Shortlisted Fixtures (${entries.length}):`);
        entries.forEach(({ product, variant }, idx) => {
          const sz = variant.size && !(variant.model || "").includes(variant.size) ? ` (${variant.size})` : "";
          lines.push(`${idx + 1}. ${variant.model || product.model}${sz} — ${product.category} — ${formatINR(variant.price)}`);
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
    applyFilters(true);
  }

  function bindEvents() {
    let searchTimer = null;
    el.searchInput.addEventListener("input", () => {
      const val = el.searchInput.value;
      el.searchClearBtn.classList.toggle("visible", val.length > 0);
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.similarToId = null;
        state.searchQuery = val;
        applyFilters(true);
      }, 150);
    });

    el.searchClearBtn.addEventListener("click", () => {
      el.searchInput.value = "";
      el.searchClearBtn.classList.remove("visible");
      state.searchQuery = "";
      applyFilters(true);
      el.searchInput.focus();
    });

    // New Arrivals Carousel controls & card click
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
      el.arrivalsTrack.addEventListener("click", (e) => {
        const card = e.target.closest("[data-open-modal]");
        if (card) openModal(card.dataset.openModal);
      });
    }
    if (el.viewAllNewBtn) {
      el.viewAllNewBtn.addEventListener("click", () => {
        state.similarToId = null;
        state.selectedCategory = "New Arrivals";
        applyFilters(true);
        document.getElementById("catalogue").scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    // Collection tiles
    el.collectionsGrid.addEventListener("click", (e) => {
      const btn = e.target.closest(".collection-card");
      if (!btn) return;
      state.similarToId = null;
      state.selectedCategory = btn.dataset.category;
      applyFilters(true);
      document.getElementById("catalogue").scrollIntoView({ behavior: "smooth", block: "start" });
    });

    // Category pills
    el.categoryPills.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill-btn");
      if (!btn) return;
      state.similarToId = null;
      state.selectedCategory = btn.dataset.category;
      applyFilters(true);
    });

    // Footer categories
    el.footerCategories.addEventListener("click", (e) => {
      const link = e.target.closest("[data-footer-cat]");
      if (!link) return;
      state.similarToId = null;
      state.selectedCategory = link.dataset.footerCat;
      applyFilters(true);
    });

    // Dropdown filters
    el.finishFilter.addEventListener("change", () => {
      state.similarToId = null;
      state.selectedFinish = el.finishFilter.value;
      applyFilters(true);
    });
    el.priceFilter.addEventListener("change", () => {
      state.similarToId = null;
      state.selectedPrice = el.priceFilter.value;
      applyFilters(true);
    });
    el.sortSelect.addEventListener("change", () => {
      state.sortBy = el.sortSelect.value;
      applyFilters(true);
    });

    // Grid density toggle
    if (el.density4Btn && el.density3Btn) {
      el.density4Btn.addEventListener("click", () => {
        el.productGrid.classList.remove("editorial-3");
        el.density4Btn.classList.add("active");
        el.density3Btn.classList.remove("active");
      });
      el.density3Btn.addEventListener("click", () => {
        el.productGrid.classList.add("editorial-3");
        el.density3Btn.classList.add("active");
        el.density4Btn.classList.remove("active");
      });
    }

    if (el.similarBannerClearBtn) {
      el.similarBannerClearBtn.addEventListener("click", clearSimilarFilter);
    }

    el.resetFiltersBtn.addEventListener("click", resetAllFilters);
    el.emptyResetBtn.addEventListener("click", resetAllFilters);

    el.loadMoreBtn.addEventListener("click", () => {
      state.visibleCount += PAGE_SIZE;
      renderProducts();
    });

    // Product grid delegation
    el.productGrid.addEventListener("click", (e) => {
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
      if (openTrigger) openModal(openTrigger.dataset.openModal);
    });

    // Modal controls
    el.modalCloseBtn.addEventListener("click", closeModal);
    el.modal.addEventListener("click", (e) => {
      if (e.target === el.modal) closeModal();
    });
    el.modalStage.addEventListener("click", () => {
      el.modalStage.classList.toggle("zoomed");
    });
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
    });
    el.modalShortlistBtn.addEventListener("click", () => {
      if (state.modalProduct) toggleShortlist(state.modalProduct.id);
    });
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
    if (el.modalSimilarGrid) {
      el.modalSimilarGrid.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-modal-switch]");
        if (btn) openModal(btn.dataset.modalSwitch);
      });
    }
    if (el.modalViewAllSimilarBtn) {
      el.modalViewAllSimilarBtn.addEventListener("click", () => {
        if (!state.modalProduct) return;
        const pid = state.modalProduct.id;
        closeModal();
        activateSimilarFilter(pid);
      });
    }

    // Drawer controls
    el.shortlistToggleBtn.addEventListener("click", openDrawer);
    el.drawerCloseBtn.addEventListener("click", closeDrawer);
    el.drawer.addEventListener("click", (e) => {
      if (e.target === el.drawer) closeDrawer();
    });
    el.drawerBody.addEventListener("click", (e) => {
      const rm = e.target.closest("[data-remove-id]");
      if (rm) toggleShortlist(rm.dataset.removeId);
    });
    el.drawerClearBtn.addEventListener("click", () => {
      if (state.shortlist.length === 0) return;
      state.shortlist = [];
      saveShortlist();
      renderDrawer();
      renderProducts();
      showToast("Quote List cleared");
    });

    // Contact Us Enquiry Form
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

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (el.modal.classList.contains("open")) closeModal();
        if (el.drawer.classList.contains("open")) closeDrawer();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
