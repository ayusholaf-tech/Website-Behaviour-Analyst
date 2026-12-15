const fmtInt = (n) => Number(n).toLocaleString("en-US");
const fmtDec = (n, d = 2) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const fmtUsd = (n) => "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function setupNavbar() {
  const toggle = document.getElementById("nav-toggle");
  const links = document.getElementById("nav-links");
  if (!toggle || !links) return;
  toggle.addEventListener("click", () => {
    const open = links.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  links.querySelectorAll("a").forEach((a) => {
    a.addEventListener("click", () => {
      links.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    });
  });
}

function setupTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const group = btn.dataset.tabGroup;
      const target = btn.dataset.target;
      document.querySelectorAll(`.tab-btn[data-tab-group="${group}"]`).forEach((b) =>
        b.setAttribute("aria-selected", String(b === btn))
      );
      document.querySelectorAll(`.tab-panel[data-panel-group="${group}"]`).forEach((p) =>
        p.classList.toggle("active", p.id === target)
      );
    });
  });
}

function setupChartModal() {
  const modal = document.getElementById("chart-modal");
  const modalImg = document.getElementById("modal-img");
  const modalTitle = document.getElementById("modal-title");
  const closeBtn = document.getElementById("modal-close");
  if (!modal) return;

  document.querySelectorAll(".chart-card img").forEach((img) => {
    img.addEventListener("click", () => {
      modalImg.src = img.src;
      modalImg.alt = img.alt;
      modalTitle.textContent = img.alt;
      modal.showModal();
    });
  });
  closeBtn.addEventListener("click", () => modal.close());
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.close();
  });
}

function renderBars(containerId, items, fmtFn = fmtInt) {
  const el = document.getElementById(containerId);
  if (!el || !items.length) return;
  const maxVal = Math.max(...items.map((x) => Math.abs(x.value)), 1);
  el.innerHTML = items.map((item) => {
    const pct = Math.max(2, (Math.abs(item.value) / maxVal) * 100);
    return `
      <div class="bar-row">
        <div class="bar-label" title="${esc(item.label)}">${esc(item.label)}</div>
        <div class="bar-track"><div class="bar-fill ${item.color || ""}" style="width:${pct.toFixed(1)}%"></div></div>
        <div class="bar-val">${esc(fmtFn(item.value))}${item.suffix ? " " + esc(item.suffix) : ""}</div>
      </div>`;
  }).join("");
}

function renderTable(tableId, headers, rows) {
  const tbl = document.getElementById(tableId);
  if (!tbl) return;
  const thead = "<thead><tr>" + headers.map((h) => `<th class="${h.num ? "num" : ""}">${esc(h.label)}</th>`).join("") + "</tr></thead>";
  const tbody = "<tbody>" + rows.map((r) => "<tr>" + headers.map((h, i) => `<td class="${h.num ? "num" : ""}">${esc(r[i])}</td>`).join("") + "</tr>").join("") + "</tbody>";
  tbl.innerHTML = thead + tbody;
}

async function loadData() {
  const resp = await fetch("assets/data/site_data.json");
  const data = await resp.json();
  const ta = data.track_a;
  const tb = data.track_b;

  // Power BI Page 1 Preview
  renderBars("pbi-ta-sources", ta.traffic_source_summary.map((r) => ({
    label: r.traffic_source,
    value: r.visits,
    suffix: `(${fmtDec(r.traffic_share_pct, 1)}%)`,
  })));
  renderBars("pbi-ta-flags", [
    { label: "Returning Visitors", value: ta.visitor_type_summary[0].visits, color: "teal", suffix: "(85.90%)" },
    { label: "New Visitors", value: ta.visitor_type_summary[1].visits, color: "", suffix: "(14.10%)" },
    { label: "Conversion Rate = 1.0", value: ta.flags_summary.is_conversion_rate_one, color: "teal", suffix: "(88.65%)" },
    { label: "Time Review Flag", value: ta.flags_summary.is_time_inconsistent, color: "amber", suffix: "(64.75%)" },
    { label: "Zero Page Views", value: ta.flags_summary.is_zero_page_views, color: "navy", suffix: "(0.70%)" },
  ]);

  // Power BI Page 2 Preview
  renderBars("pbi-tb-brands", tb.top_brands.slice(0, 8).map((b) => ({
    label: b.brand,
    value: b.valid_purchase_revenue,
    color: "teal",
    suffix: `(${fmtInt(b.purchases)} buys)`,
  })), fmtUsd);

  const pbOrder = ["< 0 (Negative - Investigate)", "0.00 (Zero)", "0.01 - 5.00", "5.01 - 15.00", "15.01 - 50.00", "> 50.00"];
  const pbMap = new Map(pbOrder.map((k) => [k, 0]));
  data.price_bands.forEach((r) => {
    pbMap.set(r.price_band, (pbMap.get(r.price_band) || 0) + Number(r.event_count));
  });
  renderBars("pbi-tb-prices", pbOrder.map((k) => ({
    label: k,
    value: pbMap.get(k) || 0,
    color: k.startsWith("< 0") ? "amber" : (k.startsWith("0.00") ? "navy" : ""),
  })));

  // Power BI Page 3 Preview
  renderBars("pbi-tb-weekdays", tb.weekday_summary.map((w) => ({
    label: w.day_of_week,
    value: w.total_events,
    color: w.day_of_week === "Thursday" ? "teal" : "",
  })));
  renderBars("pbi-tb-funnel", [
    { label: "Cart / View Ratio", value: tb.overall_event_ratios_pct.cart_to_view, color: "" },
    { label: "Purchase / Cart Ratio", value: tb.overall_event_ratios_pct.purchase_to_cart, color: "navy" },
    { label: "Purchase / View Ratio", value: tb.overall_event_ratios_pct.purchase_to_view, color: "amber" },
    { label: "True Session Conversion", value: tb.user_and_session_metrics.session_conversion_rate_pct, color: "teal" },
  ], (v) => fmtDec(v, 2) + "%");

  // Results Tables
  renderTable("res-ta-table", [
    { label: "Channel" }, { label: "Visits", num: true }, { label: "Share %", num: true },
    { label: "Avg Views", num: true }, { label: "Bounce", num: true }, { label: "Avg CR", num: true }
  ], ta.traffic_source_summary.map((r) => [
    r.traffic_source, fmtInt(r.visits), fmtDec(r.traffic_share_pct) + "%",
    fmtDec(r.avg_page_views), fmtDec(r.avg_bounce_rate, 4), fmtDec(r.avg_conversion_rate, 4)
  ]));

  renderTable("res-tb-monthly", [
    { label: "Month" }, { label: "Events", num: true }, { label: "Users", num: true },
    { label: "Valid Sessions", num: true }, { label: "Purchases", num: true }, { label: "Valid Revenue", num: true }
  ], tb.monthly_summary.map((m) => [
    m.event_month, fmtInt(m.total_events), fmtInt(m.unique_users),
    fmtInt(m.unique_valid_sessions), fmtInt(m.purchase), fmtUsd(m.valid_purchase_revenue)
  ]));

  renderTable("res-tb-products", [
    { label: "Product ID" }, { label: "Modal Brand" }, { label: "Views", num: true },
    { label: "Purchases", num: true }, { label: "Valid Revenue", num: true }, { label: "Metadata Conflict" }
  ], tb.top_products.map((p) => [
    p.product_id, p.brand, fmtInt(p.views), fmtInt(p.purchases), fmtUsd(p.revenue), p.conflict ? "Yes (Flagged)" : "No"
  ]));
}

setupNavbar();
setupTabs();
setupChartModal();
loadData().catch((err) => console.error("Failed to load site_data.json:", err));
