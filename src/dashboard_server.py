"""
Local Web Dashboard Server for Website Traffic and User Behaviour Analysis.

Reads ONLY the validated Power BI CSVs (dashboard/powerbi_data/), Phase 4 JSON
(reports/phase4_eda_results.json), and EDA PNG charts (dashboard/eda_charts/),
and serves an interactive 3-page dashboard over HTTP on localhost.
"""

import argparse
import csv
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse


BASE_DIR = Path(__file__).resolve().parent.parent
PBI_DIR = BASE_DIR / "dashboard" / "powerbi_data"
CHARTS_DIR = BASE_DIR / "dashboard" / "eda_charts"
PHASE4_JSON = BASE_DIR / "reports" / "phase4_eda_results.json"


def read_csv_records(filename: str) -> list[dict]:
    """Read a CSV file from dashboard/powerbi_data/ into a list of dicts."""
    path = PBI_DIR / filename
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build_dashboard_payload() -> dict:
    """Load validated CSVs and Phase 4 summary metrics into one JSON payload."""
    phase4 = json.loads(PHASE4_JSON.read_text(encoding="utf-8"))

    charts = sorted(p.name for p in CHARTS_DIR.glob("*.png"))

    return {
        "project": {
            "title": "Website Traffic and User Behaviour Analysis",
            "tracks": [
                "Track A: Website Traffic Analysis (2,000 rows)",
                "Track B: E-Commerce Clickstream (20,692,840 raw -> 19,583,742 cleaned events)",
            ],
        },
        "charts": charts,
        "phase4_highlights": {
            "track_a_rows": phase4["track_a"]["row_count"],
            "track_b_events": phase4["track_b"]["total_events"],
            "track_b_users_and_sessions": phase4["track_b"]["user_and_session_metrics"],
            "peak_highlights": phase4["track_b"]["peak_highlights"],
        },
        "tables": {
            "website_traffic": read_csv_records("pbi_website_traffic.csv"),
            "calendar_month": read_csv_records("pbi_dim_calendar_month.csv"),
            "daily_events": read_csv_records("pbi_ecom_daily_events.csv"),
            "hourly_patterns": read_csv_records("pbi_ecom_hourly_patterns.csv"),
            "brands": read_csv_records("pbi_ecom_brands.csv"),
            "categories": read_csv_records("pbi_ecom_categories.csv"),
            "category_codes": read_csv_records("pbi_ecom_category_codes.csv"),
            "top_products": read_csv_records("pbi_ecom_top_products.csv"),
            "price_distribution": read_csv_records("pbi_ecom_price_distribution.csv"),
            "user_session_monthly": read_csv_records("pbi_ecom_user_session_monthly.csv"),
            "user_session_overall": read_csv_records("pbi_ecom_user_session_overall.csv"),
        },
    }


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Website Traffic &amp; User Behaviour Analysis Dashboard</title>
  <style>
    :root {
      --navy: #1B365D;
      --blue: #2B7BBA;
      --teal: #1B9E77;
      --amber: #D95F02;
      --slate: #6C757D;
      --bg: #F8F9FA;
      --card: #FFFFFF;
      --border: #E2E8F0;
      --text: #1E293B;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }
    header {
      background: var(--navy);
      color: #fff;
      padding: 16px 24px 0;
      border-bottom: 3px solid var(--blue);
    }
    .header-top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px 16px;
      margin-bottom: 12px;
    }
    h1 {
      margin: 0;
      font-size: 1.3rem;
      font-weight: 700;
    }
    .subtitle {
      font-size: 0.85rem;
      color: #CBD5E1;
    }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .tab-btn {
      appearance: none;
      border: none;
      background: rgba(255,255,255,0.12);
      color: #E2E8F0;
      padding: 10px 16px;
      border-radius: 6px 6px 0 0;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .tab-btn:hover { background: rgba(255,255,255,0.22); }
    .tab-btn[aria-selected="true"] {
      background: var(--bg);
      color: var(--navy);
    }
    main {
      max-width: 1400px;
      margin: 0 auto;
      padding: 18px 24px 36px;
    }
    .panel { display: none; }
    .panel.active { display: block; }
    .banner {
      background: #EFF6FF;
      border: 1px solid #BFDBFE;
      border-left: 4px solid var(--blue);
      border-radius: 6px;
      padding: 10px 14px;
      font-size: 0.88rem;
      margin-bottom: 16px;
      color: #1E3A8A;
    }
    .slicers {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 12px 14px;
      margin-bottom: 16px;
      align-items: end;
    }
    .slicer-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 170px;
    }
    .slicer-group label {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--slate);
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
    .slicer-group select {
      padding: 6px 10px;
      border: 1px solid #CBD5E1;
      border-radius: 4px;
      font-size: 0.9rem;
      background: #fff;
      color: var(--text);
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 14px 16px;
      border-top: 3px solid var(--navy);
    }
    .kpi-card.teal { border-top-color: var(--teal); }
    .kpi-card.blue { border-top-color: var(--blue); }
    .kpi-card.amber { border-top-color: var(--amber); }
    .kpi-label {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--slate);
      text-transform: uppercase;
    }
    .kpi-value {
      font-size: 1.55rem;
      font-weight: 700;
      color: var(--navy);
      margin-top: 4px;
    }
    .kpi-note {
      font-size: 0.78rem;
      color: var(--slate);
      margin-top: 2px;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(430px, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 16px;
    }
    .card h2 {
      margin: 0 0 10px;
      font-size: 1rem;
      font-weight: 700;
      color: var(--navy);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .badge {
      font-size: 0.72rem;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      background: #F1F5F9;
      color: var(--slate);
    }
    .bar-row {
      display: grid;
      grid-template-columns: minmax(120px, 175px) 1fr auto;
      gap: 10px;
      align-items: center;
      margin: 7px 0;
      font-size: 0.85rem;
    }
    .bar-label {
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      font-weight: 500;
    }
    .bar-track {
      height: 14px;
      background: #F1F5F9;
      border-radius: 4px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      background: var(--blue);
      border-radius: 4px;
    }
    .bar-fill.teal { background: var(--teal); }
    .bar-fill.amber { background: var(--amber); }
    .bar-fill.slate { background: var(--slate); }
    .bar-fill.navy { background: var(--navy); }
    .bar-val {
      font-variant-numeric: tabular-nums;
      font-weight: 600;
      color: var(--text);
      white-space: nowrap;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.84rem;
    }
    th, td {
      padding: 7px 8px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th {
      font-weight: 700;
      color: var(--navy);
      background: #F8FAFC;
      font-size: 0.78rem;
      text-transform: uppercase;
    }
    td.num, th.num {
      text-align: right;
      font-variant-numeric: tabular-nums;
    }
    .table-wrap { overflow-x: auto; }
    .charts-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
      gap: 16px;
    }
    .chart-img {
      width: 100%;
      height: auto;
      border-radius: 4px;
      border: 1px solid var(--border);
      display: block;
    }
    .hourly-bars {
      display: grid;
      grid-template-columns: repeat(24, minmax(8px, 1fr));
      gap: 4px;
      align-items: end;
      height: 170px;
      padding: 12px 4px 4px;
      border-bottom: 1px solid var(--border);
    }
    .hour-col {
      display: flex;
      flex-direction: column;
      align-items: center;
      height: 100%;
      justify-content: flex-end;
      gap: 4px;
    }
    .hour-bar {
      width: 100%;
      background: var(--blue);
      border-radius: 3px 3px 0 0;
      min-height: 2px;
    }
    .hour-lbl {
      font-size: 0.68rem;
      color: var(--slate);
    }
    .status-msg {
      padding: 32px;
      text-align: center;
      color: var(--slate);
    }
  </style>
</head>
<body>
  <header>
    <div class="header-top">
      <div>
        <h1>Website Traffic &amp; User Behaviour Analysis</h1>
        <div class="subtitle">Local Interactive Dashboard &middot; Python + Oracle SQL + Power BI Star Schema (11 CSVs, 7,085 Aggregated Rows)</div>
      </div>
      <div class="subtitle" id="load-status">Loading verified datasets...</div>
    </div>
    <div class="tabs" role="tablist" aria-label="Dashboard Pages">
      <button class="tab-btn" role="tab" aria-selected="true" aria-controls="page-1" id="tab-1">Page 1: Website Traffic Analysis</button>
      <button class="tab-btn" role="tab" aria-selected="false" aria-controls="page-2" id="tab-2">Page 2: E-commerce Analysis</button>
      <button class="tab-btn" role="tab" aria-selected="false" aria-controls="page-3" id="tab-3">Page 3: User and Session Behaviour</button>
      <button class="tab-btn" role="tab" aria-selected="false" aria-controls="page-4" id="tab-4">EDA Charts Gallery (9 PNGs)</button>
    </div>
  </header>

  <main>
    <section id="page-1" class="panel active" role="tabpanel" aria-labelledby="tab-1">
      <div class="banner">
        <strong>Track A (website_wata_cleaned.csv &mdash; 2,000 rows):</strong> Strictly isolated from Track B (no common key). Includes review flag <code>is_time_inconsistent</code> where <code>time_on_page &gt; session_duration</code> without assuming an error.
      </div>
      <div class="slicers">
        <div class="slicer-group">
          <label for="ta-source">Traffic Source</label>
          <select id="ta-source"><option value="ALL">All Sources</option></select>
        </div>
        <div class="slicer-group">
          <label for="ta-visitor">Visitor Type</label>
          <select id="ta-visitor"><option value="ALL">All Visitors</option></select>
        </div>
        <div class="slicer-group">
          <label for="ta-cr">Conversion Group</label>
          <select id="ta-cr"><option value="ALL">All Records</option></select>
        </div>
        <div class="slicer-group">
          <label for="ta-timeflag">Time Review Flag</label>
          <select id="ta-timeflag"><option value="ALL">All Statuses</option></select>
        </div>
      </div>
      <div class="kpi-grid" id="ta-kpis"></div>
      <div class="grid-2">
        <div class="card"><h2>Traffic Sources <span class="badge">Visits &amp; Avg Conversion</span></h2><div id="ta-sources-chart"></div></div>
        <div class="card"><h2>New vs. Returning Visitors <span class="badge">Visitor Segment</span></h2><div id="ta-visitors-chart"></div></div>
        <div class="card"><h2>Session Duration Buckets <span class="badge">Unit-Neutral Ranges</span></h2><div id="ta-duration-chart"></div></div>
        <div class="card"><h2>Data Quality &amp; Review Flags <span class="badge">Audit Indicators</span></h2><div id="ta-flags-chart"></div></div>
      </div>
      <div class="card">
        <h2>Previous Visits Breakdown <span class="badge">Engagement by Prior Visits</span></h2>
        <div class="table-wrap"><table id="ta-prev-table"></table></div>
      </div>
    </section>

    <section id="page-2" class="panel" role="tabpanel" aria-labelledby="tab-2">
      <div class="banner">
        <strong>Track B (2019-Oct to 2020-Feb &mdash; 19,583,742 cleaned events):</strong> Filtered via <code>pbi_dim_calendar_month</code>. Negative prices (<code>124</code> rows; <code>119</code> purchases = <code>-$3,674.64</code>) are kept transparent and separate from valid revenue.
      </div>
      <div class="slicers">
        <div class="slicer-group">
          <label for="tb2-month">Month (Star Schema Dimension)</label>
          <select id="tb2-month"><option value="ALL">All 5 Months (Oct 2019 - Feb 2020)</option></select>
        </div>
        <div class="slicer-group">
          <label for="tb2-brand-status">Brand Status (Brands Visual)</label>
          <select id="tb2-brand-status"><option value="ALL">All Brand Statuses</option></select>
        </div>
        <div class="slicer-group">
          <label for="tb2-price-flag">Price Flag (Price Visual)</label>
          <select id="tb2-price-flag"><option value="ALL">All Price Flags</option></select>
        </div>
      </div>
      <div class="kpi-grid" id="tb2-kpis"></div>
      <div class="grid-2">
        <div class="card"><h2>Event Distribution <span class="badge">view / cart / remove / purchase</span></h2><div id="tb2-events-chart"></div></div>
        <div class="card"><h2>Monthly Trends <span class="badge">Events &amp; Valid Purchase Revenue</span></h2><div class="table-wrap"><table id="tb2-monthly-table"></table></div></div>
        <div class="card"><h2>Top 10 Most Purchased Products <span class="badge">Modal Brand &amp; Conflict Audit</span></h2><div class="table-wrap"><table id="tb2-products-table"></table></div></div>
        <div class="card"><h2>Top Named Brands &amp; Unknown Share <span class="badge">Valid Purchase Revenue</span></h2><div id="tb2-brands-chart"></div></div>
        <div class="card"><h2>Top Categories (by category_id) <span class="badge">98.25% unknown category_code</span></h2><div id="tb2-categories-chart"></div></div>
        <div class="card"><h2>Price Band Distribution <span class="badge">Valid, Zero &amp; Negative</span></h2><div id="tb2-price-chart"></div></div>
      </div>
    </section>

    <section id="page-3" class="panel" role="tabpanel" aria-labelledby="tab-3">
      <div class="banner">
        <strong>Exact Deduplicated User &amp; Session Metrics (SQLite):</strong> True session conversion (<code>3.43%</code> = <code>155,617 / 4,535,941</code> valid sessions) is separated from aggregate event ratios (<code>purchase/view = 13.32%</code>). Multi-month partial slicing is disabled for distinct counts to prevent double-counting.
      </div>
      <div class="slicers">
        <div class="slicer-group">
          <label for="tb3-month">Month Scope</label>
          <select id="tb3-month"><option value="ALL">All 5 Months (Exact 5-Month Deduplicated)</option></select>
        </div>
        <div class="slicer-group">
          <label for="tb3-event">Event Type (Hourly &amp; Weekday)</label>
          <select id="tb3-event"><option value="ALL">All Event Types</option></select>
        </div>
      </div>
      <div class="kpi-grid" id="tb3-kpis"></div>
      <div class="grid-2">
        <div class="card"><h2>Hourly Activity Pattern (00&ndash;23 UTC) <span class="badge">Peak: 19:00 UTC</span></h2><div id="tb3-hourly-chart"></div></div>
        <div class="card"><h2>Weekday Activity Pattern <span class="badge">Peak: Thursday</span></h2><div id="tb3-weekday-chart"></div></div>
      </div>
      <div class="grid-2">
        <div class="card"><h2>Event Funnel Ratios vs. Session Conversion <span class="badge">Metric Separation</span></h2><div id="tb3-funnel-chart"></div></div>
        <div class="card"><h2>Monthly User &amp; Session Activity Summary <span class="badge">pbi_ecom_user_session_monthly</span></h2><div class="table-wrap"><table id="tb3-monthly-table"></table></div></div>
      </div>
    </section>

    <section id="page-4" class="panel" role="tabpanel" aria-labelledby="tab-4">
      <div class="banner">
        <strong>Phase 4 Publication Charts:</strong> Static PNG charts generated dynamically by <code>src/phase4_analysis.py</code> inside <code>dashboard/eda_charts/</code>.
      </div>
      <div class="charts-grid" id="eda-gallery"></div>
    </section>
  </main>

  <script>
    const fmtInt = (n) => Number(n).toLocaleString("en-US");
    const fmtDec = (n, d = 2) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
    const fmtUsd = (n) => "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

    let DATA = null;

    function setupTabs() {
      const btns = document.querySelectorAll(".tab-btn");
      btns.forEach((btn) => {
        btn.addEventListener("click", () => {
          btns.forEach((b) => b.setAttribute("aria-selected", "false"));
          document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
          btn.setAttribute("aria-selected", "true");
          document.getElementById(btn.getAttribute("aria-controls")).classList.add("active");
        });
      });
    }

    function populateSelect(id, values) {
      const sel = document.getElementById(id);
      values.forEach((v) => {
        const opt = document.createElement("option");
        opt.value = typeof v === "object" ? v.value : v;
        opt.textContent = typeof v === "object" ? v.label : v;
        sel.appendChild(opt);
      });
    }

    function renderBars(containerId, items, colorClass = "", fmtFn = fmtInt) {
      const el = document.getElementById(containerId);
      if (!items.length) {
        el.innerHTML = '<div class="status-msg">No matching rows.</div>';
        return;
      }
      const maxVal = Math.max(...items.map((x) => Math.abs(x.value)), 1);
      el.innerHTML = items.map((item) => {
        const pct = Math.max(1, (Math.abs(item.value) / maxVal) * 100);
        const cls = item.color || colorClass;
        return `
          <div class="bar-row" title="${esc(item.title || item.label)}">
            <div class="bar-label">${esc(item.label)}</div>
            <div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct.toFixed(1)}%"></div></div>
            <div class="bar-val">${esc(fmtFn(item.value))}${item.suffix ? " " + esc(item.suffix) : ""}</div>
          </div>`;
      }).join("");
    }

    function renderTable(tableId, headers, rows) {
      const tbl = document.getElementById(tableId);
      const thead = "<thead><tr>" + headers.map((h) => `<th class="${h.num ? "num" : ""}">${esc(h.label)}</th>`).join("") + "</tr></thead>";
      const tbody = "<tbody>" + rows.map((r) => "<tr>" + headers.map((h, i) => `<td class="${h.num ? "num" : ""}">${esc(r[i])}</td>`).join("") + "</tr>").join("") + "</tbody>";
      tbl.innerHTML = thead + tbody;
    }

    function renderTrackA() {
      const src = document.getElementById("ta-source").value;
      const vis = document.getElementById("ta-visitor").value;
      const crg = document.getElementById("ta-cr").value;
      const tf = document.getElementById("ta-timeflag").value;

      const rows = DATA.tables.website_traffic.filter((r) =>
        (src === "ALL" || r.traffic_source === src) &&
        (vis === "ALL" || r.visitor_type === vis) &&
        (crg === "ALL" || r.conversion_rate_group === crg) &&
        (tf === "ALL" || r.time_review_flag_status === tf)
      );

      const n = rows.length;
      const sum = (fn) => rows.reduce((a, r) => a + fn(r), 0);
      const totalPV = sum((r) => Number(r.page_views));
      const avgDur = n ? sum((r) => Number(r.session_duration)) / n : 0;
      const avgBR = n ? sum((r) => Number(r.bounce_rate)) / n : 0;
      const avgTOP = n ? sum((r) => Number(r.time_on_page)) / n : 0;
      const avgCR = n ? sum((r) => Number(r.conversion_rate)) / n : 0;

      document.getElementById("ta-kpis").innerHTML = [
        { label: "Total Visits", val: fmtInt(n), note: "Filtered records", cls: "" },
        { label: "Total Page Views", val: fmtInt(totalPV), note: `Avg ${fmtDec(n ? totalPV / n : 0)} / visit`, cls: "blue" },
        { label: "Avg Session Duration", val: fmtDec(avgDur, 4), note: "Units unverified", cls: "blue" },
        { label: "Avg Bounce Rate", val: fmtDec(avgBR * 100, 2) + "%", note: fmtDec(avgBR, 4), cls: "amber" },
        { label: "Avg Time on Page", val: fmtDec(avgTOP, 4), note: "Units unverified", cls: "blue" },
        { label: "Avg Conversion Rate", val: fmtDec(avgCR * 100, 2) + "%", note: fmtDec(avgCR, 4), cls: "teal" },
      ].map((k) => `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-note">${k.note}</div></div>`).join("");

      const byKey = (key) => {
        const m = new Map();
        rows.forEach((r) => {
          const k = r[key];
          if (!m.has(k)) m.set(k, { cnt: 0, cr: 0 });
          const obj = m.get(k);
          obj.cnt += 1;
          obj.cr += Number(r.conversion_rate);
        });
        return m;
      };

      const srcMap = [...byKey("traffic_source").entries()].sort((a, b) => b[1].cnt - a[1].cnt);
      renderBars("ta-sources-chart", srcMap.map(([k, v]) => ({
        label: k,
        value: v.cnt,
        suffix: `(${fmtDec(n ? (v.cnt / n) * 100 : 0, 1)}% | CR ${fmtDec(v.cr / v.cnt, 3)})`,
      })), "blue");

      const visMap = [...byKey("visitor_type").entries()].sort((a, b) => b[1].cnt - a[1].cnt);
      renderBars("ta-visitors-chart", visMap.map(([k, v]) => ({
        label: k,
        value: v.cnt,
        color: k === "Returning" ? "teal" : "blue",
        suffix: `(${fmtDec(n ? (v.cnt / n) * 100 : 0, 1)}% | CR ${fmtDec(v.cr / v.cnt, 4)})`,
      })));

      const durOrder = ["0.00 - 1.00", "1.01 - 3.00", "3.01 - 6.00", "6.01 - 25.00"];
      const durMap = byKey("duration_bucket");
      renderBars("ta-duration-chart", durOrder.filter((k) => durMap.has(k)).map((k) => ({
        label: k,
        value: durMap.get(k).cnt,
        color: "navy",
        suffix: `(${fmtDec(n ? (durMap.get(k).cnt / n) * 100 : 0, 1)}%)`,
      })));

      const crOne = sum((r) => Number(r.is_conversion_rate_one));
      const timeFlag = sum((r) => Number(r.is_time_inconsistent));
      const zeroPV = sum((r) => Number(r.is_zero_page_views));
      renderBars("ta-flags-chart", [
        { label: "Conversion Rate = 1.0", value: crOne, color: "teal", suffix: `(${fmtDec(n ? (crOne / n) * 100 : 0, 2)}%)` },
        { label: "Time Review Flag", value: timeFlag, color: "amber", suffix: `(${fmtDec(n ? (timeFlag / n) * 100 : 0, 2)}%)` },
        { label: "Zero Page Views", value: zeroPV, color: "slate", suffix: `(${fmtDec(n ? (zeroPV / n) * 100 : 0, 2)}%)` },
      ]);

      const prevMap = new Map();
      rows.forEach((r) => {
        const k = Number(r.previous_visits);
        if (!prevMap.has(k)) prevMap.set(k, { cnt: 0, pv: 0, dur: 0, br: 0, cr: 0 });
        const o = prevMap.get(k);
        o.cnt += 1;
        o.pv += Number(r.page_views);
        o.dur += Number(r.session_duration);
        o.br += Number(r.bounce_rate);
        o.cr += Number(r.conversion_rate);
      });
      const prevRows = [...prevMap.entries()].sort((a, b) => a[0] - b[0]).map(([k, v]) => [
        k, fmtInt(v.cnt), fmtDec(v.pv / v.cnt, 2), fmtDec(v.dur / v.cnt, 3), fmtDec(v.br / v.cnt, 4), fmtDec(v.cr / v.cnt, 4)
      ]);
      renderTable("ta-prev-table", [
        { label: "Previous Visits", num: true },
        { label: "Visits", num: true },
        { label: "Avg Page Views", num: true },
        { label: "Avg Session Duration", num: true },
        { label: "Avg Bounce Rate", num: true },
        { label: "Avg Conversion Rate", num: true },
      ], prevRows);
    }

    function renderTrackBPage2() {
      const mFilter = document.getElementById("tb2-month").value;
      const bStatusFilter = document.getElementById("tb2-brand-status").value;
      const pFlagFilter = document.getElementById("tb2-price-flag").value;
      const byMonth = (r) => mFilter === "ALL" || r.event_month === mFilter;

      const daily = DATA.tables.daily_events.filter(byMonth);
      const totalEvents = daily.reduce((a, r) => a + Number(r.event_count), 0);
      const etTotals = { view: 0, cart: 0, remove_from_cart: 0, purchase: 0 };
      let validRev = 0, negRows = 0, negSum = 0;

      daily.forEach((r) => {
        const cnt = Number(r.event_count);
        const ps = Number(r.price_sum);
        etTotals[r.event_type] = (etTotals[r.event_type] || 0) + cnt;
        if (r.event_type === "purchase" && r.price_flag === "valid") validRev += ps;
        if (r.event_type === "purchase" && r.price_flag === "negative") { negRows += cnt; negSum += ps; }
      });

      const pvRatio = etTotals.view ? (etTotals.purchase / etTotals.view) * 100 : 0;
      document.getElementById("tb2-kpis").innerHTML = [
        { label: "Total Events", val: fmtInt(totalEvents), note: mFilter === "ALL" ? "5-month cleaned total" : mFilter, cls: "" },
        { label: "Purchase Events", val: fmtInt(etTotals.purchase), note: `${fmtDec(totalEvents ? (etTotals.purchase / totalEvents) * 100 : 0, 2)}% of events`, cls: "teal" },
        { label: "Valid Purchase Revenue", val: fmtUsd(validRev), note: "price_flag = valid", cls: "teal" },
        { label: "Purchase / View Ratio", val: fmtDec(pvRatio, 2) + "%", note: "Event ratio (not session CR)", cls: "blue" },
        { label: "Negative-Price Purchases", val: fmtInt(negRows), note: `${fmtUsd(negSum)} (investigate)`, cls: "amber" },
      ].map((k) => `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-note">${k.note}</div></div>`).join("");

      const etItems = [
        { label: "view", value: etTotals.view, color: "blue" },
        { label: "cart", value: etTotals.cart, color: "navy" },
        { label: "remove_from_cart", value: etTotals.remove_from_cart, color: "amber" },
        { label: "purchase", value: etTotals.purchase, color: "teal" },
      ].map((x) => ({ ...x, suffix: `(${fmtDec(totalEvents ? (x.value / totalEvents) * 100 : 0, 2)}%)` }));
      renderBars("tb2-events-chart", etItems);

      const mRows = DATA.tables.user_session_monthly.filter(byMonth).map((r) => [
        r.event_month, fmtInt(r.total_events), fmtInt(r.view), fmtInt(r.cart), fmtInt(r.purchase), fmtUsd(r.valid_purchase_revenue)
      ]);
      renderTable("tb2-monthly-table", [
        { label: "Month" }, { label: "Total Events", num: true }, { label: "Views", num: true },
        { label: "Carts", num: true }, { label: "Purchases", num: true }, { label: "Valid Revenue", num: true }
      ], mRows);

      const prodMap = new Map();
      DATA.tables.top_products.filter(byMonth).forEach((r) => {
        if (r.is_top_25_purchased !== "1") return;
        const pid = r.product_id;
        if (!prodMap.has(pid)) prodMap.set(pid, { pid, brand: r.brand, views: 0, purchases: 0, rev: 0, conflict: r.metadata_conflict_flag === "1" });
        const o = prodMap.get(pid);
        o.views += Number(r.view_events);
        o.purchases += Number(r.purchase_events);
        o.rev += Number(r.valid_purchase_revenue);
      });
      const topProds = [...prodMap.values()].sort((a, b) => b.purchases - a.purchases).slice(0, 10).map((p) => [
        p.pid, p.brand, fmtInt(p.views), fmtInt(p.purchases), fmtUsd(p.rev), p.conflict ? "Yes" : "No"
      ]);
      renderTable("tb2-products-table", [
        { label: "Product ID" }, { label: "Brand" }, { label: "Views", num: true },
        { label: "Purchases", num: true }, { label: "Valid Revenue", num: true }, { label: "Conflict?" }
      ], topProds);

      const brandMap = new Map();
      DATA.tables.brands.filter((r) => byMonth(r) && (bStatusFilter === "ALL" || r.brand_status === bStatusFilter)).forEach((r) => {
        const b = r.brand;
        if (!brandMap.has(b)) brandMap.set(b, { rev: 0, ev: 0, status: r.brand_status });
        const o = brandMap.get(b);
        o.rev += Number(r.valid_purchase_revenue);
        o.ev += Number(r.total_events);
      });
      const brandItems = [...brandMap.entries()]
        .filter(([b]) => b !== "Other Named Brands")
        .sort((a, b) => b[1].rev - a[1].rev)
        .slice(0, 11)
        .map(([b, v]) => ({
          label: b,
          value: v.rev,
          color: b === "unknown" ? "slate" : "teal",
          suffix: `(${fmtInt(v.ev)} events)`,
        }));
      renderBars("tb2-brands-chart", brandItems, "", fmtUsd);

      const catMap = new Map();
      DATA.tables.categories.filter(byMonth).forEach((r) => {
        const c = r.category_id;
        if (!catMap.has(c)) catMap.set(c, { rev: 0, ev: 0 });
        const o = catMap.get(c);
        o.rev += Number(r.valid_purchase_revenue);
        o.ev += Number(r.total_events);
      });
      const catItems = [...catMap.entries()]
        .filter(([c]) => c !== "Other Categories")
        .sort((a, b) => b[1].rev - a[1].rev)
        .slice(0, 10)
        .map(([c, v]) => ({ label: c, value: v.rev, color: "navy", suffix: `(${fmtInt(v.ev)} events)` }));
      renderBars("tb2-categories-chart", catItems, "", fmtUsd);

      const pbMap = new Map();
      DATA.tables.price_distribution.filter((r) => byMonth(r) && (pFlagFilter === "ALL" || r.price_flag === pFlagFilter)).forEach((r) => {
        const k = r.price_band;
        if (!pbMap.has(k)) pbMap.set(k, { order: Number(r.band_sort_order), cnt: 0, flag: r.price_flag });
        pbMap.get(k).cnt += Number(r.event_count);
      });
      const pbItems = [...pbMap.entries()].sort((a, b) => a[1].order - b[1].order).map(([k, v]) => ({
        label: k,
        value: v.cnt,
        color: v.flag === "negative" ? "amber" : (v.flag === "zero" ? "slate" : "blue"),
      }));
      renderBars("tb2-price-chart", pbItems);
    }

    function renderTrackBPage3() {
      const mFilter = document.getElementById("tb3-month").value;
      const eFilter = document.getElementById("tb3-event").value;
      const byMonth = (r) => mFilter === "ALL" || r.event_month === mFilter;

      const overall = DATA.tables.user_session_overall[0];
      const mRow = mFilter === "ALL" ? null : DATA.tables.user_session_monthly.find((r) => r.event_month === mFilter);

      const usersVal = mRow ? fmtInt(mRow.unique_users) : fmtInt(overall.total_unique_users);
      const sessVal = mRow ? fmtInt(mRow.unique_valid_sessions) : fmtInt(overall.total_valid_sessions);
      const convVal = mRow ? "5-Mo Only (" + fmtDec(overall.session_conversion_rate_pct, 2) + "%)" : fmtDec(overall.session_conversion_rate_pct, 2) + "%";
      const buyingVal = mRow ? "5-Mo Only (" + fmtInt(overall.buying_users) + ")" : fmtInt(overall.buying_users);
      const avgEv = mRow ? fmtDec(Number(mRow.total_events) / Number(mRow.unique_users), 2) : fmtDec(overall.avg_events_per_user, 2);
      const avgSess = mRow ? fmtDec(Number(mRow.unique_valid_sessions) / Number(mRow.unique_users), 2) : fmtDec(overall.avg_valid_sessions_per_user, 2);

      document.getElementById("tb3-kpis").innerHTML = [
        { label: "Unique Users (Exact)", val: usersVal, note: mRow ? `Exact for ${mFilter}` : "5-month SQLite deduplicated", cls: "" },
        { label: "Valid Sessions (Exact)", val: sessVal, note: `Excludes ${fmtInt(overall.unknown_session_events)} unknown_session`, cls: "blue" },
        { label: "True Session Conversion", val: convVal, note: `${fmtInt(overall.sessions_with_purchase)} buying sessions`, cls: "teal" },
        { label: "Buying Users", val: buyingVal, note: `${fmtDec(overall.buying_user_pct, 2)}% of 5-month users`, cls: "teal" },
        { label: "Avg Events / User", val: avgEv, note: `Avg ${avgSess} valid sessions / user`, cls: "amber" },
      ].map((k) => `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-note">${k.note}</div></div>`).join("");

      const hrCounts = Array(24).fill(0);
      DATA.tables.hourly_patterns.filter((r) => byMonth(r) && (eFilter === "ALL" || r.event_type === eFilter)).forEach((r) => {
        hrCounts[Number(r.event_hour)] += Number(r.event_count);
      });
      const maxHr = Math.max(...hrCounts, 1);
      document.getElementById("tb3-hourly-chart").innerHTML = '<div class="hourly-bars">' + hrCounts.map((c, h) => {
        const pct = Math.max(2, (c / maxHr) * 100);
        return `<div class="hour-col" title="${String(h).padStart(2, "0")}:00 UTC -> ${fmtInt(c)} events"><div class="hour-bar" style="height:${pct.toFixed(1)}%"></div><div class="hour-lbl">${h}</div></div>`;
      }).join("") + "</div>";

      const wdMap = new Map();
      DATA.tables.daily_events.filter((r) => byMonth(r) && (eFilter === "ALL" || r.event_type === eFilter)).forEach((r) => {
        const d = r.day_of_week;
        if (!wdMap.has(d)) wdMap.set(d, { order: Number(r.weekday_num), cnt: 0 });
        wdMap.get(d).cnt += Number(r.event_count);
      });
      const wdItems = [...wdMap.entries()].sort((a, b) => a[1].order - b[1].order).map(([d, v]) => ({
        label: d, value: v.cnt, color: d === "Thursday" ? "teal" : "blue"
      }));
      renderBars("tb3-weekday-chart", wdItems);

      const srcRow = mRow || {
        view: DATA.tables.user_session_monthly.reduce((a, r) => a + Number(r.view), 0),
        cart: DATA.tables.user_session_monthly.reduce((a, r) => a + Number(r.cart), 0),
        purchase: DATA.tables.user_session_monthly.reduce((a, r) => a + Number(r.purchase), 0),
      };
      const c2v = (Number(srcRow.cart) / Number(srcRow.view)) * 100;
      const p2c = (Number(srcRow.purchase) / Number(srcRow.cart)) * 100;
      const p2v = (Number(srcRow.purchase) / Number(srcRow.view)) * 100;
      renderBars("tb3-funnel-chart", [
        { label: "Event Ratio: Cart / View", value: c2v, color: "blue" },
        { label: "Event Ratio: Purchase / Cart", value: p2c, color: "navy" },
        { label: "Event Ratio: Purchase / View", value: p2v, color: "slate" },
        { label: "True Session Conversion (5-Mo)", value: Number(overall.session_conversion_rate_pct), color: "teal" },
      ], "", (v) => fmtDec(v, 2) + "%");

      const mTableRows = DATA.tables.user_session_monthly.filter(byMonth).map((r) => [
        r.event_month, fmtInt(r.total_events), fmtInt(r.unique_users), fmtInt(r.unique_valid_sessions),
        fmtDec(r.cart_to_view_event_ratio_pct, 2) + "%", fmtDec(r.purchase_to_view_event_ratio_pct, 2) + "%", fmtUsd(r.valid_purchase_revenue)
      ]);
      renderTable("tb3-monthly-table", [
        { label: "Month" }, { label: "Events", num: true }, { label: "Unique Users", num: true },
        { label: "Valid Sessions", num: true }, { label: "Cart/View", num: true }, { label: "Purch/View", num: true }, { label: "Valid Rev", num: true }
      ], mTableRows);
    }

    function renderGallery() {
      document.getElementById("eda-gallery").innerHTML = DATA.charts.map((fname) => `
        <div class="card">
          <h2>${esc(fname)} <span class="badge">PNG</span></h2>
          <img class="chart-img" src="/charts/${encodeURIComponent(fname)}" alt="${esc(fname)}" loading="lazy" />
        </div>
      `).join("");
    }

    async function init() {
      setupTabs();
      const resp = await fetch("/api/data");
      DATA = await resp.json();
      document.getElementById("load-status").textContent =
        `Verified: ${fmtInt(DATA.phase4_highlights.track_a_rows)} Track A rows | ${fmtInt(DATA.phase4_highlights.track_b_events)} Track B events`;

      const uniq = (arr, k) => [...new Set(arr.map((x) => x[k]))].sort();
      populateSelect("ta-source", uniq(DATA.tables.website_traffic, "traffic_source"));
      populateSelect("ta-visitor", uniq(DATA.tables.website_traffic, "visitor_type"));
      populateSelect("ta-cr", uniq(DATA.tables.website_traffic, "conversion_rate_group"));
      populateSelect("ta-timeflag", uniq(DATA.tables.website_traffic, "time_review_flag_status"));

      const months = DATA.tables.calendar_month
        .slice()
        .sort((a, b) => Number(a.month_sort_order) - Number(b.month_sort_order))
        .map((m) => ({ value: m.event_month, label: `${m.month_label} (${m.event_month})` }));
      populateSelect("tb2-month", months);
      populateSelect("tb3-month", months);
      populateSelect("tb2-brand-status", uniq(DATA.tables.brands, "brand_status"));
      populateSelect("tb2-price-flag", uniq(DATA.tables.price_distribution, "price_flag"));
      populateSelect("tb3-event", ["view", "cart", "remove_from_cart", "purchase"]);

      ["ta-source", "ta-visitor", "ta-cr", "ta-timeflag"].forEach((id) =>
        document.getElementById(id).addEventListener("change", renderTrackA)
      );
      ["tb2-month", "tb2-brand-status", "tb2-price-flag"].forEach((id) =>
        document.getElementById(id).addEventListener("change", renderTrackBPage2)
      );
      ["tb3-month", "tb3-event"].forEach((id) =>
        document.getElementById(id).addEventListener("change", renderTrackBPage3)
      );

      renderTrackA();
      renderTrackBPage2();
      renderTrackBPage3();
      renderGallery();
    }

    init().catch((err) => {
      document.getElementById("load-status").textContent = "Error loading dashboard data";
      console.error(err);
    });
  </script>
</body>
</html>
"""


def make_handler(payload_bytes: bytes):
    """Build an HTTP request handler serving the cached JSON payload and PNG charts."""

    class DashboardHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            path = unquote(parsed.path)

            if path == "/" or path == "/index.html":
                body = HTML_PAGE.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if path == "/api/data":
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload_bytes)))
                self.end_headers()
                self.wfile.write(payload_bytes)
                return

            if path == "/health":
                body = b'{"status":"ok"}'
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if path.startswith("/charts/"):
                rel_name = Path(path[len("/charts/"):]).name
                chart_path = (CHARTS_DIR / rel_name).resolve()
                if chart_path.parent == CHARTS_DIR.resolve() and chart_path.is_file() and chart_path.suffix.lower() == ".png":
                    data = chart_path.read_bytes()
                    ctype, _ = mimetypes.guess_type(str(chart_path))
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", ctype or "image/png")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return

            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

        def log_message(self, format, *args):
            # Keep stdout concise
            pass

    return DashboardHandler


def main():
    parser = argparse.ArgumentParser(description="Local Web Dashboard Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8050, help="Port number (default: 8050)")
    args = parser.parse_args()

    payload = build_dashboard_payload()
    payload_bytes = json.dumps(payload).encode("utf-8")
    server = ThreadingHTTPServer((args.host, args.port), make_handler(payload_bytes))
    url = f"http://{args.host}:{server.server_port}/"
    print(f"Dashboard server running at {url}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dashboard server.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
