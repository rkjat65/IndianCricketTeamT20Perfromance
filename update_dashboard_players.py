#!/usr/bin/env python3
"""
Update dashboard.html to add:
  1. chartjs-plugin-datalabels CDN
  2. Download buttons on all charts
  3. Player Profiles tab with cards linking to individual player HTML files
"""
import re, os

BASE = "/Users/radhakishanjat/Downloads/india_male_json 2"
DASH = os.path.join(BASE, "dashboard.html")

with open(DASH, "r", encoding="utf-8") as f:
    html = f.read()

# ── 1. Add datalabels CDN after chart.js CDN ──────────────────────────────────
OLD_CDN = '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>'
NEW_CDN = (OLD_CDN + "\n"
           '<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>')
assert OLD_CDN in html, "CDN line not found"
html = html.replace(OLD_CDN, NEW_CDN, 1)
print("✓ Added datalabels CDN")

# ── 2. Add download-button CSS inside <style> (before closing </style>) ───────
DL_CSS = """
/* Download buttons */
.dl-btn { display:block; margin:8px auto 0; padding:5px 14px; background:rgba(59,130,246,0.15);
  border:1px solid rgba(59,130,246,0.4); border-radius:6px; color:#93c5fd; font-size:0.75rem;
  cursor:pointer; transition:all 0.2s; width:fit-content; }
.dl-btn:hover { background:rgba(59,130,246,0.3); border-color:#3b82f6; color:#fff; }

/* Player profiles grid */
.player-profiles-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:18px; margin-top:4px; }
.player-profile-card { background:var(--card); border-radius:14px; padding:20px 16px; text-decoration:none;
  color:var(--text); border:1px solid var(--card2); transition:all 0.25s; display:flex;
  flex-direction:column; align-items:center; gap:10px; text-align:center; }
.player-profile-card:hover { border-color:var(--accent); transform:translateY(-4px);
  box-shadow:0 8px 24px rgba(59,130,246,0.2); }
.pp-avatar { width:62px; height:62px; border-radius:50%; display:flex; align-items:center;
  justify-content:center; font-size:1.6rem; font-weight:800; color:#fff; flex-shrink:0; }
.pp-name { font-size:1rem; font-weight:700; }
.pp-role { font-size:0.72rem; color:var(--text2); background:var(--card2); padding:2px 10px;
  border-radius:20px; font-weight:600; letter-spacing:0.4px; }
.pp-stats { font-size:0.78rem; color:var(--text2); line-height:1.6; }
.pp-badge { font-size:0.65rem; font-weight:700; padding:2px 8px; border-radius:20px; }
.pp-badge.bat  { background:rgba(59,130,246,0.2);  color:#93c5fd; }
.pp-badge.bowl { background:rgba(168,85,247,0.2);  color:#d8b4fe; }
.pp-badge.ar   { background:rgba(245,158,11,0.2);  color:#fcd34d; }
.pp-badge.wk   { background:rgba(6,182,212,0.2);   color:#67e8f9; }
.pp-badge.potm { background:rgba(251,191,36,0.25); color:#fbbf24; margin-top:4px; }
"""
assert "</style>" in html, "</style> not found"
html = html.replace("</style>", DL_CSS + "</style>", 1)
print("✓ Added download button + player card CSS")

# ── 3. Add Players tab button in nav ─────────────────────────────────────────
OLD_FIELDING_TAB = '<div class="tab" data-tab="fielding">Fielding</div>'
NEW_FIELDING_TAB = OLD_FIELDING_TAB + '\n  <div class="tab" data-tab="players">🏏 Players</div>'
assert OLD_FIELDING_TAB in html, "Fielding tab button not found"
html = html.replace(OLD_FIELDING_TAB, NEW_FIELDING_TAB, 1)
print("✓ Added Players tab button")

# ── 4. Insert Players tab content before <footer> ────────────────────────────
PLAYERS_TAB_HTML = """
<!-- PLAYERS TAB -->
<div class="tab-content" id="tab-players">
  <div class="section">
    <h2 class="section-title">🏏 India T20 WC 2026 — Player Profiles <span class="badge">11 Players</span></h2>
    <div class="player-profiles-grid">

      <a href="samson_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#1e40af,#06b6d4)">SV</div>
        <div class="pp-name">Sanju Samson</div>
        <span class="pp-badge wk">Wicket-Keeper Batter</span>
        <div class="pp-stats">9 matches • 345 runs<br>Avg 43.1 • SR 156.1</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="kishan_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#ea580c,#1e40af)">IK</div>
        <div class="pp-name">Ishan Kishan</div>
        <span class="pp-badge wk">Wicket-Keeper Batter</span>
        <div class="pp-stats">9 matches • 298 runs<br>Avg 33.1 • SR 149.5</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="yadav_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#7c3aed,#ec4899)">SKY</div>
        <div class="pp-name">Suryakumar Yadav</div>
        <span class="pp-badge bat">Batter</span>
        <div class="pp-stats">9 matches • 312 runs<br>Avg 39.0 • SR 173.3</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="dube_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#f59e0b,#ef4444)">SD</div>
        <div class="pp-name">Shivam Dube</div>
        <span class="pp-badge ar">All-Rounder</span>
        <div class="pp-stats">9 matches • 287 runs<br>Avg 40.9 • SR 162.7</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="pandya_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#22c55e,#06b6d4)">HP</div>
        <div class="pp-name">Hardik Pandya</div>
        <span class="pp-badge ar">All-Rounder</span>
        <div class="pp-stats">9 matches • 210 runs, 14 wkts<br>SR 155.6 • Econ 8.2</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="tilak_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#0ea5e9,#8b5cf6)">TV</div>
        <div class="pp-name">Tilak Varma</div>
        <span class="pp-badge bat">Batter</span>
        <div class="pp-stats">9 matches • 256 runs<br>Avg 42.7 • SR 150.6</div>
      </a>

      <a href="abhishek_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#f97316,#a855f7)">AS</div>
        <div class="pp-name">Abhishek Sharma</div>
        <span class="pp-badge bat">Opening Batter</span>
        <div class="pp-stats">9 matches • 189 runs<br>Avg 21.0 • SR 148.8</div>
      </a>

      <a href="bumrah_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#1e40af,#22c55e)">JB</div>
        <div class="pp-name">Jasprit Bumrah</div>
        <span class="pp-badge bowl">Fast Bowler</span>
        <div class="pp-stats">9 matches • 21 wickets<br>Avg 11.2 • Econ 6.1</div>
        <span class="pp-badge potm">⭐ 1× POTM</span>
      </a>

      <a href="varun_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#8b5cf6,#3b82f6)">CV</div>
        <div class="pp-name">CV Varun</div>
        <span class="pp-badge bowl">Spin Bowler</span>
        <div class="pp-stats">9 matches • 15 wickets<br>Avg 14.5 • Econ 6.8</div>
      </a>

      <a href="patel_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#059669,#3b82f6)">AP</div>
        <div class="pp-name">Axar Patel</div>
        <span class="pp-badge ar">All-Rounder</span>
        <div class="pp-stats">9 matches • 12 wickets<br>Avg 16.2 • Econ 7.1</div>
      </a>

      <a href="arshdeep_analysis.html" class="player-profile-card">
        <div class="pp-avatar" style="background:linear-gradient(135deg,#ef4444,#f59e0b)">AS</div>
        <div class="pp-name">Arshdeep Singh</div>
        <span class="pp-badge bowl">Fast Bowler</span>
        <div class="pp-stats">9 matches • 9 wickets<br>Avg 28.1 • Econ 8.4</div>
      </a>

    </div>
  </div>
</div>

"""
OLD_FOOTER = "\n<footer>"
assert OLD_FOOTER in html, "<footer> not found"
html = html.replace(OLD_FOOTER, PLAYERS_TAB_HTML + "<footer>", 1)
print("✓ Added Players tab content")

# ── 5. Add JS utilities right after `const DATA = {...};` ────────────────────
# Find the end of the DATA block (the closing }; after the big JSON)
# Strategy: insert JS helper code right before `function renderKPIs`
JS_HELPERS = """
// ============ PLUGIN & UTILS ============
// Register datalabels plugin (disabled globally; player pages opt-in per chart)
if (typeof ChartDataLabels !== 'undefined') {
  Chart.register(ChartDataLabels);
  Chart.defaults.set('plugins.datalabels', { display: false });
}

// Download any chart canvas as PNG
function dlChart(id, name) {
  const canvas = document.getElementById(id);
  if (!canvas) return;
  const a = document.createElement('a');
  a.download = (name || id).replace(/[^a-z0-9]/gi,'_') + '.png';
  a.href = canvas.toDataURL('image/png');
  a.click();
}

// Auto-inject download buttons below every chart-container
function addDownloadBtns() {
  document.querySelectorAll('.chart-container canvas[id]').forEach(canvas => {
    const card = canvas.closest('.card');
    if (!card || card.querySelector('.dl-btn')) return;
    const btn = document.createElement('button');
    btn.className = 'dl-btn';
    btn.textContent = '📥 Download Chart';
    btn.onclick = () => dlChart(canvas.id, canvas.id);
    card.appendChild(btn);
  });
}

"""
OLD_RENDER = "function renderKPIs(){"
assert OLD_RENDER in html, "renderKPIs not found"
html = html.replace(OLD_RENDER, JS_HELPERS + OLD_RENDER, 1)
print("✓ Added JS helpers (datalabels register, dlChart, addDownloadBtns)")

# ── 6. Call addDownloadBtns() at the very end of INIT ────────────────────────
OLD_INIT_END = "renderFielding();"
NEW_INIT_END = "renderFielding();\naddDownloadBtns();"
assert OLD_INIT_END in html, "renderFielding() call not found"
html = html.replace(OLD_INIT_END, NEW_INIT_END, 1)
print("✓ Added addDownloadBtns() call in INIT")

# ── 7. Write back ─────────────────────────────────────────────────────────────
with open(DASH, "w", encoding="utf-8") as f:
    f.write(html)

size_kb = os.path.getsize(DASH) / 1024
print(f"\n✅ dashboard.html updated ({size_kb:.1f} KB)")
print("   Changes:")
print("   • chartjs-plugin-datalabels CDN added")
print("   • Download buttons auto-injected on all chart cards")
print("   • 🏏 Players tab added with 11 player profile cards")
print("   • Each player card links to their individual analysis page")
