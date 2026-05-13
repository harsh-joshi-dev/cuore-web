(function () {
  const menu = window.CUORE_MENU;
  if (!menu) return;

  const STR = {
    en: {
      skip: "Skip to menu",
      tagline: menu.restaurant.tagline,
      heroTitle: "Digital menu",
      heroLead:
        "Vegetarian cuisine as a language of possibility — Gujarat to the globe, plated at Cuore.",
      priceNote:
        "Printed-menu prices were not available in export — update figures in data/menu.js when ready.",
      scanQr: "Scan at your table",
      qrHelp: "Same menu in your browser — no app install.",
      bookTable: "Book a table",
      call: "Call",
      whatsApp: "WhatsApp",
      lang: "Language",
      currencyAdj: "Price display",
      cart: "Cart",
      add: "Add",
      gst: "GST extra · indicative",
      portion: "Portion",
      video: "Clip",
      photo: "Photo",
      noVideo: "No clip",
      emptyCart: "Your cart is empty. Tap Add on any dish.",
      specialNotes: "Special notes",
      placeOrder: "Submit order",
      total: "Total (INR)",
      close: "Close",
      removeLine: "Remove",
      decrease: "Less",
      increase: "More",
      feedbackTitle: "How was it?",
      feedbackSub: "A quick rating helps our kitchen and floor team.",
      skipFeedback: "Skip",
      sendFeedback: "Send",
      footerCopy: "Jain on request · R.O. water · ~20 min prep for à la carte.",
      starters: "Explore menu",
      addedToCart: "Added to cart",
      thanksFeedback: "Thank you — we appreciate it.",
      optionalComment: "Optional comment",
      watchPrep: "Watch prep clip",
      hideVideo: "Hide video",
      prevPhoto: "Previous photo",
      nextPhoto: "Next photo",
    },
    gu: {
      skip: "મેનુ પર જાઓ",
      tagline: menu.restaurant.tagline,
      heroTitle: "ડિજિટલ મેનુ",
      heroLead:
        "શાકાહારી રસોઈ — અનંત શક્યતાઓ; ગુજરાતથી વિશ્વ સુધી, ક્યોરે પર.",
      priceNote:
        "છપાયેલી કિંમતો અહીં મૂકી શકાઈ નથી — data/menu.js માં અપડેટ કરો.",
      scanQr: "ટેબલ પર સ્કેન કરો",
      qrHelp: "બ્રાઉઝરમાં જ મેનુ — એપ નહીં.",
      bookTable: "ટેબલ બુક કરો",
      call: "કૉલ",
      whatsApp: "વોટ્સએપ",
      lang: "ભાષા",
      currencyAdj: "કિંમત દર્શાવો",
      cart: "કાર્ટ",
      add: "ઉમેરો",
      gst: "GST અલગ · સૂચક",
      portion: "પોર્શન",
      video: "ક્લિપ",
      photo: "ફોટો",
      noVideo: "ક્લિપ નહીં",
      emptyCart: "કાર્ટ ખાલી. કોઈ પણ વાનગી પર ઉમેરો દબાવો.",
      specialNotes: "ખાસ નોંધ",
      placeOrder: "ઓર્ડર મોકલો",
      total: "કુલ (INR)",
      close: "બંધ",
      removeLine: "કાઢી નાખો",
      decrease: "ઓછું",
      increase: "વધુ",
      feedbackTitle: "કેવું લાગ્યું?",
      feedbackSub: "રેટિંગથી અમે સુધારો કરીએ છીએ.",
      skipFeedback: "છોડો",
      sendFeedback: "મોકલો",
      footerCopy: "જૈન વિનંતીએ · R.O. પાણી · લગભગ ૨૦ મિનિટ તૈયારી.",
      starters: "મેનુ જુઓ",
      addedToCart: "કાર્ટમાં ઉમેર્યું",
      thanksFeedback: "આભાર — અમને મહત્વનું છે.",
      optionalComment: "ટિપ્પણી (વૈકલ્પિક)",
      watchPrep: "વિડિઓ જુઓ",
      hideVideo: "વિડિઓ બંધ",
      prevPhoto: "પાછલો ફોટો",
      nextPhoto: "આગલો ફોટો",
    },
  };

  const state = {
    lang: localStorage.getItem("cuore_lang") || "en",
    mult: parseFloat(localStorage.getItem("cuore_price_mult") || "1", 10) || 1,
    cart: JSON.parse(localStorage.getItem("cuore_cart") || "{}"),
    scrollSpy: null,
  };

  const feedbackState = { rating: 0 };

  function t(key) {
    return STR[state.lang][key] || STR.en[key] || key;
  }

  function formatInr(n) {
    const v = Math.round(n * state.mult);
    return new Intl.NumberFormat(state.lang === "gu" ? "gu-IN" : "en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 0,
    }).format(v);
  }

  function track(event, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ event, ...payload });
    if (typeof window.gtag === "function") {
      window.gtag("event", event, payload || {});
    }
  }

  function toast(message) {
    const host = document.getElementById("toast-host");
    if (!host) return;
    const el = document.createElement("div");
    el.className = "toast";
    el.setAttribute("role", "status");
    el.textContent = message;
    host.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      el.style.transition = "opacity 0.25s ease, transform 0.25s ease";
      setTimeout(() => el.remove(), 280);
    }, 2600);
  }

  function setHeaderHeight() {
    const header = document.querySelector(".site-header");
    if (!header) return;
    const h = Math.round(header.getBoundingClientRect().height);
    document.documentElement.style.setProperty("--header-h", `${h}px`);
  }

  const UNSPLASH_MASTER = [
    "1547592166-23ac45744acd",
    "1512621776951-a57141f2eefd",
    "1565299624946-b28f40a0ae38",
    "1585937421612-70a008356fbe",
    "1504674900247-0877df9cc836",
    "1540189549336-e6e99c3679fe",
    "1546069901-ba9599a7e63c",
    "1504754524776-8f4f37790ca0",
    "1517248135467-4c7edcad34c4",
  ];

  const CAT_ORDER = [
    "soups",
    "indian-small-plates",
    "global-tapas",
    "salads-chaats",
    "between-bread",
    "fries-dosa",
    "pizza",
    "dimsum-sushi",
    "pasta-risotto",
    "asian",
    "indian-mains-north",
    "indian-mains-west",
    "accompaniments",
    "southern",
    "downtown",
    "desserts",
    "gelato",
    "beverages",
  ];

  const PREFIX_CAT = [
    ["soup-", "soups"],
    ["isp-", "indian-small-plates"],
    ["gt-", "global-tapas"],
    ["sc-", "salads-chaats"],
    ["bb-", "between-bread"],
    ["fd-", "fries-dosa"],
    ["pz-", "pizza"],
    ["ds-", "dimsum-sushi"],
    ["pr-", "pasta-risotto"],
    ["as-", "asian"],
    ["in-", "indian-mains-north"],
    ["iw-", "indian-mains-west"],
    ["ac-", "accompaniments"],
    ["so-", "southern"],
    ["dt-", "downtown"],
    ["de-", "desserts"],
    ["ge-", "gelato"],
    ["be-", "beverages"],
  ];

  function inferCategoryFromItemId(itemId) {
    for (const [p, c] of PREFIX_CAT) {
      if (itemId.startsWith(p)) return c;
    }
    return "global-tapas";
  }

  function hashString(s) {
    let h = 0;
    for (let i = 0; i < s.length; i++) h = (Math.imul(31, h) + s.charCodeAt(i)) | 0;
    return Math.abs(h);
  }

  function unsplashUrl(slug) {
    return `https://images.unsplash.com/photo-${slug}?w=900&h=700&fit=crop&auto=format&q=82`;
  }

  function themedImagesFallback(catId, itemId) {
    const h = hashString(itemId);
    let rot = CAT_ORDER.indexOf(catId);
    if (rot < 0) rot = 0;
    const m = UNSPLASH_MASTER;
    const n = m.length;
    const pool = m.slice(rot % n).concat(m.slice(0, rot % n));
    const start = (h + rot * 7) % n;
    const step = 2;
    return [0, 1, 2, 3].map((i) => unsplashUrl(pool[(start + i * step) % n]));
  }

  const DEFAULT_VIDEO =
    "https://assets.mixkit.co/videos/36545/36545-720.mp4";

  function getItemImages(item, catId) {
    const cid = catId || inferCategoryFromItemId(item.id);
    const imgs = item.images;
    if (Array.isArray(imgs) && imgs.length > 0) {
      const ok = imgs.every((u) => typeof u === "string" && !u.includes("picsum.photos"));
      if (ok) return imgs;
    }
    return themedImagesFallback(cid, item.id);
  }

  function getItemVideoUrl(item) {
    if (item.videoUrl && !String(item.videoUrl).includes("picsum")) return item.videoUrl;
    return DEFAULT_VIDEO;
  }

  function saveCart() {
    localStorage.setItem("cuore_cart", JSON.stringify(state.cart));
  }

  function cartCount() {
    return Object.values(state.cart).reduce((s, line) => s + line.qty, 0);
  }

  function cartTotal() {
    return Object.values(state.cart).reduce((s, line) => s + line.price * line.qty, 0);
  }

  function renderHeader() {
    const h = document.querySelector(".site-header");
    const wa = menu.restaurant.whatsapp;
    const waBtn = wa
      ? `<a class="btn btn-ghost" href="${wa}" target="_blank" rel="noopener noreferrer" data-track="whatsapp_click" aria-label="${t("whatsApp")}">${t("whatsApp")}</a>`
      : "";
    h.innerHTML = `
      <div class="header-inner">
        <div class="brand">
          <strong>${menu.restaurant.name}</strong>
          <span>${t("tagline")}</span>
        </div>
        <div class="header-actions">
          <button type="button" class="btn btn-ghost" data-lang-toggle aria-label="${t("lang")}">
            ${state.lang === "en" ? "ગુજરાતી" : "English"}
          </button>
          <a class="btn btn-ghost" href="${menu.restaurant.reserveUrl}" rel="noopener" data-track="reserve_click">${t("bookTable")}</a>
          <a class="btn btn-primary" href="tel:" data-tel-link data-track="call_click">${t("call")}</a>
          ${waBtn}
          <button type="button" class="btn btn-ghost btn-cart" data-cart-toggle aria-expanded="false" aria-controls="cart-drawer">
            <svg class="cart-icon" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>
            <span class="visually-hidden">${t("cart")}</span>
            <span class="cart-count" data-cart-count hidden>0</span>
          </button>
        </div>
      </div>`;
    const telHref = menu.restaurant.phone.replace(/[\s-]/g, "");
    const telA = h.querySelector("[data-tel-link]");
    if (telA) telA.setAttribute("href", `tel:${telHref}`);

    h.querySelector("[data-lang-toggle]").addEventListener("click", () => {
      state.lang = state.lang === "en" ? "gu" : "en";
      localStorage.setItem("cuore_lang", state.lang);
      document.documentElement.lang = state.lang;
      document.body.setAttribute("lang", state.lang);
      track("language_toggle", { lang: state.lang });
      renderAll();
    });
    h.querySelector("[data-cart-toggle]").addEventListener("click", () => toggleDrawer(true));
    h.querySelector('[data-track="reserve_click"]')?.addEventListener("click", () => track("cta_reserve", {}));
    h.querySelector('[data-track="call_click"]')?.addEventListener("click", () => track("cta_call", {}));
    h.querySelector('[data-track="whatsapp_click"]')?.addEventListener("click", () => track("cta_whatsapp", {}));
    setHeaderHeight();
  }

  function renderHero() {
    const pageUrl = encodeURIComponent(window.location.href.split("#")[0]);
    const qrSrc = `https://api.qrserver.com/v1/create-qr-code/?size=280x280&data=${pageUrl}`;
    const hero = document.querySelector(".hero");
    hero.innerHTML = `
      <div class="hero-copy">
        <h1>${t("heroTitle")}</h1>
        <p class="lead">${t("heroLead")}</p>
        <div class="hero-cta">
          <a class="btn btn-primary" href="#${menu.categories[0]?.id || "soups"}">${t("starters")}</a>
          <a class="btn btn-ghost" href="${menu.restaurant.reserveUrl}" rel="noopener">${t("bookTable")}</a>
        </div>
        <p class="hero-note" role="note">${t("priceNote")}</p>
      </div>
      <aside class="qr-panel" aria-labelledby="qr-heading">
        <span class="qr-badge">QR</span>
        <h2 id="qr-heading">${t("scanQr")}</h2>
        <p>${t("qrHelp")}</p>
        <div class="qr-wrap">
          <img src="${qrSrc}" width="280" height="280" alt="QR code to open this menu" loading="eager" decoding="async" />
        </div>
        <p style="font-size:0.8rem;color:var(--muted)">${menu.restaurant.city}</p>
      </aside>`;
  }

  function renderToolbar() {
    const tb = document.querySelector(".toolbar");
    tb.innerHTML = `
      <div class="toolbar-card">
        <label>
          ${t("currencyAdj")}
          <input type="range" min="0.85" max="1.15" step="0.01" value="${state.mult}" data-price-mult aria-valuemin="0.85" aria-valuemax="1.15" />
          <span data-mult-label>${(state.mult * 100).toFixed(0)}%</span>
        </label>
      </div>`;
    const input = tb.querySelector("[data-price-mult]");
    const label = tb.querySelector("[data-mult-label]");
    input.addEventListener("input", () => {
      state.mult = parseFloat(input.value);
      label.textContent = `${(state.mult * 100).toFixed(0)}%`;
      localStorage.setItem("cuore_price_mult", String(state.mult));
      document.querySelectorAll("[data-price]").forEach((el) => {
        const base = parseFloat(el.dataset.price, 10);
        el.textContent = formatInr(base);
      });
      updateCartTotal();
      syncCartLinePrices();
    });
  }

  function syncCartLinePrices() {
    document.querySelectorAll(".cart-line-price").forEach((el) => {
      const id = el.getAttribute("data-line-price");
      const line = state.cart[id];
      if (line) el.textContent = formatInr(line.price * line.qty);
    });
  }

  function renderCatNav() {
    const nav = document.querySelector(".cat-nav");
    nav.innerHTML = menu.categories
      .map((c) => {
        const name = state.lang === "gu" ? c.nameGu : c.nameEn;
        return `<a href="#${c.id}">${name}</a>`;
      })
      .join("");
  }

  function spiceLabel(spice) {
    if (!spice) return "";
    const labels = {
      en: { mild: "Mild", medium: "Medium", spicy: "Spicy" },
      gu: { mild: "હળવું", medium: "મધ્યમ", spicy: "તીખું" },
    };
    const L = labels[state.lang] || labels.en;
    return L[spice] || spice;
  }

  function bindDishGalleries(root) {
    root.querySelectorAll("[data-gallery]").forEach((gallery) => {
      const track = gallery.querySelector(".dish-gallery-track");
      if (!track) return;
      const dots = [...gallery.querySelectorAll("[data-gallery-dot]")];

      function slideW() {
        return track.clientWidth || 1;
      }

      function syncDots() {
        const idx = Math.min(
          dots.length - 1,
          Math.max(0, Math.round(track.scrollLeft / slideW()))
        );
        dots.forEach((d, i) => d.classList.toggle("is-active", i === idx));
      }

      gallery.querySelector("[data-gallery-prev]")?.addEventListener("click", () => {
        track.scrollBy({ left: -slideW(), behavior: "smooth" });
      });
      gallery.querySelector("[data-gallery-next]")?.addEventListener("click", () => {
        track.scrollBy({ left: slideW(), behavior: "smooth" });
      });
      dots.forEach((d) => {
        d.addEventListener("click", () => {
          const i = parseInt(d.getAttribute("data-gallery-dot"), 10);
          track.scrollTo({ left: i * slideW(), behavior: "smooth" });
        });
      });
      track.addEventListener("scroll", () => requestAnimationFrame(syncDots), { passive: true });
    });

    root.querySelectorAll("[data-video-reveal]").forEach((btn) => {
      const card = btn.closest(".dish-card");
      const panel = card?.querySelector("[data-video-panel]");
      const video = panel?.querySelector("video");
      if (!panel || !video) return;
      btn.addEventListener("click", () => {
        const willOpen = panel.hasAttribute("hidden");
        root.querySelectorAll("[data-video-panel]:not([hidden])").forEach((p) => {
          if (p === panel) return;
          p.setAttribute("hidden", "");
          const v = p.querySelector("video");
          if (v) {
            v.pause();
            try {
              v.currentTime = 0;
            } catch (_) {}
          }
          const b = p.closest(".dish-card")?.querySelector("[data-video-reveal]");
          if (b) b.textContent = t("watchPrep");
        });
        if (willOpen) {
          panel.removeAttribute("hidden");
          btn.textContent = t("hideVideo");
          video.play().catch(() => {});
          track("dish_video_play", { id: card.dataset.dishId });
        } else {
          panel.setAttribute("hidden", "");
          btn.textContent = t("watchPrep");
          video.pause();
          try {
            video.currentTime = 0;
          } catch (_) {}
        }
      });
    });
  }

  function renderMenu() {
    const main = document.querySelector("#menu-sections");
    main.innerHTML = menu.categories
      .map((cat) => {
        const title = state.lang === "gu" ? cat.nameGu : cat.nameEn;
        const cards = cat.items
          .map((item) => {
            const name = state.lang === "gu" ? item.nameGu : item.nameEn;
            const desc = state.lang === "gu" ? item.descGu : item.descEn;
            const portion = state.lang === "gu" ? item.portionGu : item.portionEn;
            const imgs = getItemImages(item, cat.id);
            const poster = imgs[0];
            const vSrc = getItemVideoUrl(item);
            const tags = (item.tags || [])
              .map((x) => `<span class="tag">${x}</span>`)
              .join("");
            const spice = item.spice
              ? `<span class="spice-pill">${spiceLabel(item.spice)}</span>`
              : "";
            const slides = imgs
              .map(
                (src, i) => `
              <div class="dish-gallery-slide">
                <img src="${src}" alt="" loading="${i === 0 ? "eager" : "lazy"}" decoding="async" width="900" height="700" />
              </div>`
              )
              .join("");
            const dotBtns = imgs
              .map(
                (_, i) =>
                  `<button type="button" class="gallery-dot${i === 0 ? " is-active" : ""}" data-gallery-dot="${i}" aria-label="${
                    state.lang === "gu" ? `ફોટો ${i + 1}` : `Photo ${i + 1}`
                  }"></button>`
              )
              .join("");
            return `
            <article class="dish-card" data-dish-id="${item.id}" data-category="${cat.id}">
              <div class="dish-visual">
                ${spice}
                <div class="dish-gallery" data-gallery>
                  <div class="dish-gallery-track">${slides}</div>
                  <button type="button" class="gallery-nav gallery-prev" data-gallery-prev aria-label="${t("prevPhoto")}">‹</button>
                  <button type="button" class="gallery-nav gallery-next" data-gallery-next aria-label="${t("nextPhoto")}">›</button>
                  <div class="gallery-dots" role="tablist" aria-label="Photos">${dotBtns}</div>
                </div>
                <div class="dish-video-panel" data-video-panel hidden>
                  <video controls playsinline preload="none" poster="${poster}">
                    <source src="${vSrc}" type="video/mp4" />
                  </video>
                </div>
                <button type="button" class="video-toggle" data-video-reveal>${t("watchPrep")}</button>
              </div>
              <div class="dish-body">
                <h3 class="dish-title">${name}</h3>
                <div class="dish-meta">${t("portion")}: ${portion}</div>
                <p class="dish-desc">${desc}</p>
                <div class="dish-tags">${tags}</div>
                <div class="dish-footer">
                  <div>
                    <span class="price" data-price="${item.price}">${formatInr(item.price)}</span>
                    <span class="price-note">${t("gst")}</span>
                  </div>
                  <button type="button" class="btn btn-primary btn-sm" data-add="${item.id}">${t("add")}</button>
                </div>
              </div>
            </article>`;
          })
          .join("");
        return `
        <section class="menu-section" id="${cat.id}" aria-labelledby="title-${cat.id}">
          <h2 id="title-${cat.id}">${title}</h2>
          <p class="sub">${menu.restaurant.city} · ${menu.restaurant.name}</p>
          <div class="dish-grid">${cards}</div>
        </section>`;
      })
      .join("");

    main.querySelectorAll("[data-add]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-add");
        addToCart(id);
      });
    });

    bindDishGalleries(main);

    if ("IntersectionObserver" in window) {
      const seen = new Set();
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((e) => {
            if (!e.isIntersecting) return;
            const id = e.target.dataset.dishId;
            if (seen.has(id)) return;
            seen.add(id);
            track("dish_view", { dish_id: id, category: e.target.dataset.category });
          });
        },
        { threshold: 0.35 }
      );
      main.querySelectorAll(".dish-card").forEach((el) => io.observe(el));
    }
  }

  function initScrollSpy() {
    if (state.scrollSpy) {
      state.scrollSpy.disconnect();
      state.scrollSpy = null;
    }
    const nav = document.querySelector(".cat-nav");
    if (!nav || !("IntersectionObserver" in window)) return;
    const links = [...nav.querySelectorAll("a")];
    const sections = menu.categories.map((c) => document.getElementById(c.id)).filter(Boolean);
    if (!sections.length) return;

    state.scrollSpy = new IntersectionObserver(
      (entries) => {
        entries.forEach((en) => {
          if (!en.isIntersecting) return;
          const id = en.target.id;
          links.forEach((l) => l.classList.toggle("is-active", l.getAttribute("href") === `#${id}`));
        });
      },
      { root: null, rootMargin: "-12% 0px -55% 0px", threshold: [0, 0.1, 0.25] }
    );
    sections.forEach((s) => state.scrollSpy.observe(s));
  }

  function findItem(id) {
    for (const c of menu.categories) {
      const it = c.items.find((i) => i.id === id);
      if (it) return { item: it, cat: c };
    }
    return null;
  }

  function addToCart(id) {
    const found = findItem(id);
    if (!found) return;
    const { item } = found;
    if (!state.cart[id]) {
      state.cart[id] = {
        qty: 0,
        price: item.price,
        notes: "",
        nameEn: item.nameEn,
        nameGu: item.nameGu,
      };
    }
    state.cart[id].qty += 1;
    state.cart[id].price = item.price;
    saveCart();
    track("add_to_cart", { dish_id: id, value: item.price });
    updateCartBadge();
    toast(t("addedToCart"));
    toggleDrawer(true);
  }

  function setCartQty(id, qty) {
    if (!state.cart[id]) return;
    if (qty <= 0) {
      delete state.cart[id];
    } else {
      state.cart[id].qty = qty;
    }
    saveCart();
    updateCartBadge();
    renderDrawer();
  }

  function updateCartBadge() {
    const n = cartCount();
    const badge = document.querySelector("[data-cart-count]");
    if (!badge) return;
    badge.textContent = String(n);
    badge.hidden = n === 0;
  }

  function updateCartTotal() {
    const el = document.querySelector("[data-cart-total]");
    if (el) el.textContent = formatInr(cartTotal());
  }

  function updatePlaceOrderState() {
    const btn = document.querySelector("[data-place-order]");
    if (!btn) return;
    const empty = cartCount() === 0;
    btn.disabled = empty;
    btn.setAttribute("aria-disabled", empty ? "true" : "false");
  }

  function renderDrawer() {
    const drawer = document.querySelector("[data-drawer]");
    const body = drawer.querySelector("[data-drawer-body]");
    const ids = Object.keys(state.cart);
    if (ids.length === 0) {
      body.innerHTML = `<p style="color:var(--muted);line-height:1.6">${t("emptyCart")}</p>`;
    } else {
      body.innerHTML = ids
        .map((id) => {
          const line = state.cart[id];
          const name = state.lang === "gu" ? line.nameGu : line.nameEn;
          return `
          <div class="cart-line" data-line="${id}">
            <div class="cart-line-top">
              <strong>${name}</strong>
              <span class="cart-line-price" data-line-price="${id}">${formatInr(line.price * line.qty)}</span>
            </div>
            <div class="cart-qty-row">
              <button type="button" class="btn btn-ghost btn-sm" data-qty-dec="${id}" aria-label="${t("decrease")}">−</button>
              <span class="qty">${line.qty}</span>
              <button type="button" class="btn btn-ghost btn-sm" data-qty-inc="${id}" aria-label="${t("increase")}">+</button>
              <button type="button" class="btn btn-ghost btn-sm" data-qty-remove="${id}" style="margin-left:auto">${t("removeLine")}</button>
            </div>
            <label class="visually-hidden" for="notes-${id}">${t("specialNotes")}</label>
            <textarea id="notes-${id}" placeholder="${t("specialNotes")}" data-notes="${id}">${line.notes || ""}</textarea>
          </div>`;
        })
        .join("");

      body.querySelectorAll("[data-notes]").forEach((ta) => {
        const save = () => {
          const id = ta.getAttribute("data-notes");
          if (state.cart[id]) state.cart[id].notes = ta.value;
          saveCart();
        };
        ta.addEventListener("change", save);
        ta.addEventListener("input", save);
      });
      body.querySelectorAll("[data-qty-dec]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.getAttribute("data-qty-dec");
          if (!state.cart[id]) return;
          setCartQty(id, state.cart[id].qty - 1);
        });
      });
      body.querySelectorAll("[data-qty-inc]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.getAttribute("data-qty-inc");
          if (!state.cart[id]) return;
          setCartQty(id, state.cart[id].qty + 1);
        });
      });
      body.querySelectorAll("[data-qty-remove]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.getAttribute("data-qty-remove");
          setCartQty(id, 0);
        });
      });
    }
    drawer.querySelector("[data-drawer-title]").textContent = t("cart");
    drawer.querySelector("[data-place-order]").textContent = t("placeOrder");
    drawer.querySelector("[data-drawer-close]").textContent = t("close");
    const totalLbl = drawer.querySelector("[data-total-label]");
    if (totalLbl) totalLbl.textContent = t("total");
    updateCartTotal();
    updatePlaceOrderState();
  }

  function toggleDrawer(open) {
    const backdrop = document.querySelector("[data-drawer-backdrop]");
    const drawer = document.querySelector("[data-drawer]");
    backdrop.classList.toggle("is-open", open);
    drawer.classList.toggle("is-open", open);
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    document.body.classList.toggle("drawer-open", open);
    document.querySelector("[data-cart-toggle]")?.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) renderDrawer();
    else updatePlaceOrderState();
  }

  function renderCtaFooter() {
    document.querySelector("[data-cta-title]").textContent = t("bookTable");
    document.querySelector("[data-cta-text]").textContent = menu.restaurant.tagline;
    document.querySelector("[data-footer-note]").textContent = t("footerCopy");
    const tel = menu.restaurant.phone.replace(/[\s-]/g, "");
    document.querySelector("[data-cta-reserve]")?.setAttribute("href", menu.restaurant.reserveUrl);
    document.querySelector("[data-cta-call]")?.setAttribute("href", `tel:${tel}`);
  }

  function wireDrawerEvents() {
    document.querySelector("[data-drawer-backdrop]").addEventListener("click", () => toggleDrawer(false));
    document.querySelector("[data-drawer-close]").addEventListener("click", () => toggleDrawer(false));
    document.querySelector("[data-place-order]").addEventListener("click", () => {
      if (cartCount() === 0) return;
      track("place_order", { items: cartCount(), value: cartTotal() });
      toggleDrawer(false);
      openFeedback();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      toggleDrawer(false);
      closeFeedback();
    });
  }

  function resetFeedbackUi() {
    feedbackState.rating = 0;
    const backdrop = document.querySelector("[data-modal-backdrop]");
    if (!backdrop) return;
    backdrop.querySelectorAll("[data-star]").forEach((b) => b.classList.remove("is-on"));
    const ta = backdrop.querySelector("[data-feedback-text]");
    if (ta) ta.value = "";
  }

  function openFeedback() {
    resetFeedbackUi();
    const backdrop = document.querySelector("[data-modal-backdrop]");
    const modal = backdrop.querySelector(".modal");
    backdrop.classList.add("is-open");
    document.body.classList.add("modal-open");
    modal.querySelector("h3").textContent = t("feedbackTitle");
    modal.querySelector("[data-feedback-sub]").textContent = t("feedbackSub");
    modal.querySelector("[data-skip-feedback]").textContent = t("skipFeedback");
    modal.querySelector("[data-send-feedback]").textContent = t("sendFeedback");
    modal.querySelector("[data-feedback-text]").setAttribute("placeholder", t("optionalComment"));
  }

  function closeFeedback() {
    document.querySelector("[data-modal-backdrop]").classList.remove("is-open");
    document.body.classList.remove("modal-open");
    resetFeedbackUi();
  }

  function wireFeedback() {
    const backdrop = document.querySelector("[data-modal-backdrop]");
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeFeedback();
    });
    const stars = backdrop.querySelectorAll("[data-star]");
    stars.forEach((btn, i) => {
      btn.addEventListener("click", () => {
        feedbackState.rating = i + 1;
        stars.forEach((b, j) => b.classList.toggle("is-on", j < feedbackState.rating));
      });
    });
    backdrop.querySelector("[data-skip-feedback]").addEventListener("click", closeFeedback);
    backdrop.querySelector("[data-send-feedback]").addEventListener("click", () => {
      const comment = backdrop.querySelector("[data-feedback-text]").value;
      track("feedback", { rating: feedbackState.rating, comment_len: comment.length });
      toast(t("thanksFeedback"));
      closeFeedback();
    });
  }

  function renderAll() {
    document.querySelector(".skip-link").textContent = t("skip");
    renderHeader();
    renderHero();
    renderToolbar();
    renderCatNav();
    renderMenu();
    renderCtaFooter();
    renderDrawer();
    updateCartBadge();
    updatePlaceOrderState();
    requestAnimationFrame(() => {
      setHeaderHeight();
      initScrollSpy();
    });
  }

  document.documentElement.lang = state.lang;
  document.body.setAttribute("lang", state.lang);

  window.addEventListener("resize", () => {
    setHeaderHeight();
  });

  renderAll();
  wireDrawerEvents();
  wireFeedback();
})();
