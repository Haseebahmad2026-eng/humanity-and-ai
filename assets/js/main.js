/* The AI Pulse — main.js: mobile menu, client-side search, honest form handling.
   CONFIG: fill these in when you create the free accounts (see README).
   Empty = feature off; forms then explain that instead of faking success. */
const CONFIG = {
  newsletterEndpoint: "", // e.g. a free Formspree/Web3Forms endpoint
  contactEndpoint: "",    // e.g. a free Formspree/Web3Forms endpoint
  contactEmail: "asherhaseeb2026@gmail.com", // public editorial email (enables mailto fallback)
  gaMeasurementId: "",    // optional Google Analytics ID, e.g. "G-XXXXXXXXXX"
  adsensePublisherId: "ca-pub-1955707310300013", // owner AdSense publisher ID; ads serve after Google review/approval
};

// Mobile menu
document.querySelectorAll(".menu-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const nav = document.getElementById("main-nav");
    const open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", String(open));
  });
});

// Optional Google Analytics (off unless an ID is configured)
if (CONFIG.gaMeasurementId) {
  const s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(CONFIG.gaMeasurementId);
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  function gtag(){ dataLayer.push(arguments); }
  gtag("js", new Date());
  gtag("config", CONFIG.gaMeasurementId);
}

// Google AdSense: Auto ads run from the head script; reserved slots collapse
// gracefully until Google fills them (no empty boxes before approval).
if (CONFIG.adsensePublisherId) {
  document.querySelectorAll("ins.adsbygoogle").forEach(() => {
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
  });
}

// Honest form handling: never fake success without a configured endpoint.
async function handleForm(form, endpoint, successText) {
  const msg = form.querySelector(".form-msg");
  const honeypot = form.querySelector('input[name="website"]');
  if (honeypot && honeypot.value) return; // spam bot: silently ignore
  if (!endpoint) {
    if (CONFIG.contactEmail && form.id === "newsletter-form") {
      const data = new FormData(form);
      window.location.href = "mailto:" + CONFIG.contactEmail + "?subject=" + encodeURIComponent("Subscribe to The AI Pulse") + "&body=" + encodeURIComponent("Please subscribe " + (data.get("email") || "") + " to The AI Pulse newsletter.");
      if (msg) msg.textContent = "Opening your email app to confirm…";
    } else if (CONFIG.contactEmail && form.id === "contact-form") {
      const data = new FormData(form);
      const subject = encodeURIComponent(data.get("subject") || "The AI Pulse contact");
      const body = encodeURIComponent((data.get("name") || "") + "\n\n" + (data.get("message") || ""));
      window.location.href = "mailto:" + CONFIG.contactEmail + "?subject=" + subject + "&body=" + body;
      if (msg) msg.textContent = "Opening your email app…";
    } else if (msg) {
      msg.textContent = "Sorry — our inbox form is not receiving messages just yet, so nothing was sent. Please try again soon; we would genuinely like to hear from you.";
    }
    return;
  }
  try {
    const res = await fetch(endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
    if (msg) msg.textContent = res.ok ? successText : "Something went wrong. Please try again later.";
    if (res.ok) form.reset();
  } catch {
    if (msg) msg.textContent = "Network error. Please try again later.";
  }
}
const nf = document.getElementById("newsletter-form");
if (nf) nf.addEventListener("submit", (e) => { e.preventDefault(); handleForm(nf, CONFIG.newsletterEndpoint, "Thank you — please check your inbox to confirm your subscription."); });
const cf = document.getElementById("contact-form");
if (cf) cf.addEventListener("submit", (e) => { e.preventDefault(); handleForm(cf, CONFIG.contactEndpoint, "Thank you. Your message has been sent."); });

// Client-side search over the index embedded in search.html
const searchInput = document.getElementById("search-input");
if (searchInput) {
  // Article index: assets/data/articles.json (see README for format)
  fetch("assets/data/articles.json").then(r=>r.json()).then(data=>{ window.SEARCH_INDEX=data.articles; initSearch(); }).catch(()=>{ const r=document.getElementById("search-results"); if(r) r.innerHTML="<p>Search index could not be loaded. Browse <a href='articles.html'>all articles</a>.</p>"; });
}
function initSearch() {
  const results = document.getElementById("search-results");
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); // secure1
    const render = (items, q) => {
    results.innerHTML = items.length
      ? items.map((a) => `<article class="card"><a class="card-img-link" href="${esc(a.url)}" aria-label="Read: ${esc(a.title)}"><img decoding="async" src="${esc(a.image)}" alt="" loading="lazy" width="640" height="320"></a><div class="pad"><span class="badge">${esc(a.category)}</span><h3><a href="${esc(a.url)}">${esc(a.title)}</a></h3><p>${esc(a.summary)}</p><p class="meta">${esc(a.readingTime)} min read</p><p><a class="read-link" href="${esc(a.url)}">Read article →</a></p></div></article>`).join("")
      : `<p>No results for “${q.replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}”. Try another keyword, or browse <a href="categories.html">all categories</a>.</p>`;
  };
  const run = () => {
    const q = searchInput.value.trim().toLowerCase();
    if (!q) { render(window.SEARCH_INDEX, ""); return; }
    render(window.SEARCH_INDEX.filter((a) => (a.title + " " + a.summary + " " + a.category + " " + a.tags.join(" ")).toLowerCase().includes(q)), q);
  };
  searchInput.addEventListener("input", run);
  const params = new URLSearchParams(location.search);
  if (params.get("q")) searchInput.value = params.get("q");
  run();
}

// Category filtering (articles.html)
const chips = document.querySelectorAll(".chip[data-filter]");
if (chips.length) {
  chips.forEach((chip) => chip.addEventListener("click", () => {
    chips.forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    const f = chip.dataset.filter;
    document.querySelectorAll("[data-category]").forEach((el) => {
      el.style.display = (f === "all" || el.dataset.category === f) ? "" : "none";
    });
  }));
}

// Research library filter (research.html)
const researchInput = document.getElementById("research-search-input");
if (researchInput) {
  const cards = [...document.querySelectorAll("#research-grid .research-card")];
  const empty = document.getElementById("research-empty");
  researchInput.addEventListener("input", () => {
    const q = researchInput.value.trim().toLowerCase(); let shown = 0;
    cards.forEach((c) => { const hit = !q || c.dataset.search.includes(q); c.style.display = hit ? "" : "none"; if (hit) shown++; });
    if (empty) empty.hidden = shown > 0;
  });
}

// ---- Top-notch polish: menu a11y, chip state, counts, progress, scrollspy ----
(function () {
  const btn = document.querySelector(".menu-btn");
  const nav = document.getElementById("main-nav");
  if (btn && nav) {
    const sync = () => btn.setAttribute("aria-label", nav.classList.contains("open") ? "Close menu" : "Open menu");
    btn.addEventListener("click", sync);
    nav.addEventListener("click", (e) => { if (e.target.closest("a")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); sync(); } });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); sync(); btn.focus(); } });
  }
  // Filter chips: aria-pressed + live count
  const chips = document.querySelectorAll(".chip[data-filter]");
  if (chips.length) {
    const count = document.createElement("p");
    count.className = "result-count"; count.setAttribute("aria-live", "polite");
    const grid = document.querySelector("[data-category]")?.closest(".grid,section,main");
    chips[0].closest(".chips")?.after(count);
    const update = () => {
      const shown = [...document.querySelectorAll("[data-category]")].filter((el) => el.style.display !== "none").length;
      count.textContent = shown + (shown === 1 ? " article" : " articles");
    };
    chips.forEach((chip) => chip.addEventListener("click", () => {
      chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
      update();
    }));
    update();
  }
  // Reading progress + back to top (long pages)
  if (document.querySelector(".prose,.research-layout")) {
    const bar = document.createElement("div");
    bar.className = "read-progress"; bar.setAttribute("aria-hidden", "true");
    document.body.appendChild(bar);
    const top = document.createElement("button");
    top.className = "to-top"; top.type = "button"; top.textContent = "↑";
    top.setAttribute("aria-label", "Back to top");
    top.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
    document.body.appendChild(top);
    let ticking = false;
    const onScroll = () => {
      if (ticking) return; ticking = true;
      requestAnimationFrame(() => {
        const max = document.documentElement.scrollHeight - innerHeight;
        bar.style.width = (max > 0 ? (scrollY / max) * 100 : 0) + "%";
        top.classList.toggle("show", scrollY > 700);
        ticking = false;
      });
    };
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }
  // TOC scrollspy
  const tocLinks = [...document.querySelectorAll(".toc a[href^='#']")];
  if (tocLinks.length && "IntersectionObserver" in window) {
    const byId = new Map(tocLinks.map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        tocLinks.forEach((a) => a.classList.remove("active"));
        byId.get(en.target.id)?.classList.add("active");
      });
    }, { rootMargin: "-25% 0px -65% 0px" });
    byId.forEach((a, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }
})();

// USA magazine dateline in the topbar (reader's local date, en-US)
(function () {
  const bar = document.querySelector(".topbar-in");
  if (!bar || bar.querySelector(".topbar-date")) return;
  const d = document.createElement("span");
  d.className = "topbar-date";
  d.textContent = new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  bar.prepend(d);
})();

document.querySelectorAll("form[data-prevent-submit]").forEach((f) => f.addEventListener("submit", (e) => e.preventDefault()));

// smooth reveal (tasteful, reduced-motion respected)
(function(){if(matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver" in window))return;
const els=document.querySelectorAll(".card,.section-head,.top-story-grid,.hero-grid,.researcher-card,.trust-strip");
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}}),{rootMargin:"0px 0px -8% 0px",threshold:.08});
els.forEach(el=>{el.classList.add("reveal");io.observe(el)});})();

// Professional menu bar: frosted header deepens/shrinks on scroll,
// mobile glass menu closes on outside tap.
(function () {
  const header = document.querySelector("header.site");
  if (header) {
    let ticking = false;
    const onScroll = () => {
      if (ticking) return; ticking = true;
      requestAnimationFrame(() => {
        header.classList.toggle("scrolled", scrollY > 24);
        ticking = false;
      });
    };
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }
  const btn = document.querySelector(".menu-btn");
  const nav = document.getElementById("main-nav");
  if (btn && nav) {
    document.addEventListener("click", (e) => {
      if (nav.classList.contains("open") && !e.target.closest("header.site")) {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
        btn.setAttribute("aria-label", "Open menu");
      }
    });
  }
})();
