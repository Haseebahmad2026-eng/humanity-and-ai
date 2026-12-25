/* HUMANITY & AI — main.js: mobile menu, client-side search, honest form handling.
   CONFIG: fill these in when you create the free accounts (see README).
   Empty = feature off; forms then explain that instead of faking success. */
const CONFIG = {
  newsletterEndpoint: "", // e.g. a free Formspree/Web3Forms endpoint
  contactEndpoint: "",    // e.g. a free Formspree/Web3Forms endpoint
  contactEmail: "",       // optional public editorial email (enables mailto fallback)
  gaMeasurementId: "",    // optional Google Analytics ID, e.g. "G-XXXXXXXXXX"
  adsensePublisherId: "", // only after AdSense approval (approval is not guaranteed)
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

// AdSense-compatible slots: stay hidden until a publisher ID is set after approval.
if (CONFIG.adsensePublisherId) {
  document.querySelectorAll(".ad-slot").forEach((el) => el.classList.add("enabled"));
}

// Honest form handling: never fake success without a configured endpoint.
async function handleForm(form, endpoint, successText) {
  const msg = form.querySelector(".form-msg");
  const honeypot = form.querySelector('input[name="website"]');
  if (honeypot && honeypot.value) return; // spam bot: silently ignore
  if (!endpoint) {
    if (CONFIG.contactEmail && form.id === "contact-form") {
      const data = new FormData(form);
      const subject = encodeURIComponent(data.get("subject") || "HUMANITY & AI contact");
      const body = encodeURIComponent((data.get("name") || "") + "\n\n" + (data.get("message") || ""));
      window.location.href = "mailto:" + CONFIG.contactEmail + "?subject=" + subject + "&body=" + body;
      if (msg) msg.textContent = "Opening your email app…";
    } else if (msg) {
      msg.textContent = "This form is not connected yet. The site owner can connect a free form endpoint in assets/js/main.js (see README). Your message has NOT been sent.";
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
  const render = (items, q) => {
    results.innerHTML = items.length
      ? items.map((a) => `<article class="card"><a class="card-img-link" href="${a.url}" aria-label="Read article"><img src="${a.image}" alt="" loading="lazy" width="640" height="320"></a><div class="pad"><span class="badge">${a.category}</span><h3><a href="${a.url}">${a.title}</a></h3><p>${a.summary}</p><p class="meta">${a.readingTime} min read</p><p><a class="read-link" href="${a.url}">Read article →</a></p></div></article>`).join("")
      : `<p>No results for “${q}”. Try another keyword, or browse <a href="categories.html">all categories</a>.</p>`;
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
