#!/usr/bin/env python3
"""Generate individual player HTML analysis pages for India T20 World Cup 2026."""

import os

BASE_DIR = "/Users/radhakishanjat/Downloads/india_male_json 2"

CSS = """
:root {
  --bg: #0f172a; --card: #1e293b; --card2: #334155;
  --text: #e2e8f0; --text2: #94a3b8; --accent: #3b82f6;
  --green: #22c55e; --red: #ef4444; --orange: #f59e0b;
  --purple: #a855f7; --cyan: #06b6d4; --pink: #ec4899;
  --india-blue: #1e40af; --india-orange: #ea580c;
  --gold: #fbbf24;
}
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family: 'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }
.container { max-width:1400px; margin:0 auto; padding:20px; }
.header { text-align:center; padding:30px 0 24px; border-bottom:2px solid var(--india-blue); margin-bottom:30px; }
.player-hero { display:flex; align-items:center; justify-content:center; gap:20px; flex-wrap:wrap; }
.player-avatar { width:72px; height:72px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:2rem; font-weight:800; color:#fff; flex-shrink:0; }
.player-info h1 { font-size:2.4rem; font-weight:800; background:linear-gradient(135deg,#ff9933,#fff,#138808); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; text-align:left; }
.player-info .subtitle { color:var(--text2); font-size:0.95rem; display:flex; gap:12px; flex-wrap:wrap; margin-top:4px; }
.badge-role { background:var(--india-orange); color:#fff; font-size:0.72rem; padding:2px 10px; border-radius:20px; font-weight:600; letter-spacing:0.5px; }
.badge-potm { background:var(--gold); color:#000; font-size:0.72rem; padding:2px 10px; border-radius:20px; font-weight:700; letter-spacing:0.5px; }
.kpi-row { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:14px; margin-bottom:28px; }
.kpi { background:var(--card); border-radius:12px; padding:18px 14px; text-align:center; border-left:4px solid var(--accent); transition:transform 0.2s; }
.kpi:hover { transform:translateY(-2px); }
.kpi .value { font-size:2rem; font-weight:700; color:var(--accent); font-variant-numeric:tabular-nums; }
.kpi .label { font-size:0.72rem; color:var(--text2); text-transform:uppercase; letter-spacing:1px; margin-top:4px; }
.kpi.green { border-left-color:var(--green); } .kpi.green .value { color:var(--green); }
.kpi.orange { border-left-color:var(--orange); } .kpi.orange .value { color:var(--orange); }
.kpi.purple { border-left-color:var(--purple); } .kpi.purple .value { color:var(--purple); }
.kpi.cyan { border-left-color:var(--cyan); } .kpi.cyan .value { color:var(--cyan); }
.kpi.pink { border-left-color:var(--pink); } .kpi.pink .value { color:var(--pink); }
.kpi.red { border-left-color:var(--red); } .kpi.red .value { color:var(--red); }
.kpi.gold { border-left-color:var(--gold); } .kpi.gold .value { color:var(--gold); }
.section { margin-bottom:34px; }
.section-title { font-size:1.2rem; font-weight:700; margin-bottom:15px; padding-bottom:8px; border-bottom:1px solid var(--card2); display:flex; align-items:center; gap:10px; }
.section-title .badge { background:var(--accent); color:#fff; font-size:0.68rem; padding:2px 8px; border-radius:20px; }
.section-title .badge.orange { background:var(--india-orange); }
.section-title .badge.green { background:var(--green); color:#000; }
.section-title .badge.purple { background:var(--purple); }
.grid-2 { display:grid; grid-template-columns:1fr 1fr; gap:20px; }
.grid-3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:20px; }
@media(max-width:1000px) { .grid-3 { grid-template-columns:1fr 1fr; } }
@media(max-width:650px) { .grid-2,.grid-3 { grid-template-columns:1fr; } }
.card { background:var(--card); border-radius:12px; padding:20px; }
.card h3 { font-size:0.92rem; color:var(--text2); margin-bottom:14px; text-transform:uppercase; letter-spacing:0.5px; font-weight:600; }
.chart-container { position:relative; height:280px; }
.chart-container.tall { height:340px; }
table { width:100%; border-collapse:collapse; font-size:0.82rem; }
th { background:var(--card2); color:var(--text2); padding:9px 8px; text-align:left; font-weight:600; text-transform:uppercase; font-size:0.68rem; letter-spacing:0.5px; }
td { padding:8px 8px; border-bottom:1px solid rgba(255,255,255,0.05); }
tr:last-child td { border-bottom:none; }
tr:hover td { background:rgba(59,130,246,0.07); }
.num { text-align:right; font-variant-numeric:tabular-nums; }
.highlight { color:var(--accent); font-weight:700; }
.good { color:var(--green); font-weight:600; }
.bad { color:var(--red); font-weight:600; }
.warn { color:var(--orange); font-weight:600; }
.gold-text { color:var(--gold); font-weight:700; }
.muted { color:var(--text2); }
.table-wrap { border-radius:8px; overflow:hidden; border:1px solid var(--card2); }
.match-list { display:flex; flex-direction:column; gap:10px; }
.match-card { background:var(--card); border-radius:12px; padding:14px 18px; display:grid; grid-template-columns:auto 1fr auto; align-items:center; gap:16px; border-left:4px solid var(--green); position:relative; overflow:hidden; }
.match-card.loss { border-left-color:var(--red); }
.match-card.dnb { border-left-color:var(--card2); opacity:0.7; }
.match-card.final-match { border-left-color:var(--gold); box-shadow:0 0 12px rgba(251,191,36,0.2); }
.match-card.semi-match { border-left-color:var(--purple); box-shadow:0 0 12px rgba(168,85,247,0.2); }
.match-badge { position:absolute; top:6px; right:12px; font-size:0.62rem; font-weight:700; padding:2px 6px; border-radius:4px; }
.badge-final { background:var(--gold); color:#000; }
.badge-semi { background:var(--purple); color:#fff; }
.badge-potm-match { background:rgba(251,191,36,0.2); color:var(--gold); border:1px solid var(--gold); }
.match-date { font-size:0.75rem; color:var(--text2); width:56px; text-align:center; }
.match-date .day { font-size:1.1rem; font-weight:700; color:var(--text); }
.match-date .mon { text-transform:uppercase; letter-spacing:1px; }
.match-body .opp { font-weight:600; font-size:0.9rem; }
.match-body .venue { color:var(--text2); font-size:0.75rem; margin-top:2px; }
.match-body .dismissal { color:var(--text2); font-size:0.75rem; margin-top:4px; font-style:italic; }
.match-score-block { text-align:right; min-width:80px; }
.match-score-block .runs { font-size:1.6rem; font-weight:800; color:var(--accent); }
.match-score-block .runs.dnb-text { font-size:1rem; color:var(--text2); font-weight:400; }
.match-score-block .meta { color:var(--text2); font-size:0.75rem; }
.match-score-block .sr { font-size:0.8rem; margin-top:2px; }
.phase-row { display:flex; gap:4px; margin-top:8px; align-items:center; flex-wrap:wrap; }
.phase-chip { font-size:0.65rem; font-weight:600; padding:2px 6px; border-radius:4px; }
.phase-chip.pp { background:rgba(59,130,246,0.2); color:#93c5fd; }
.phase-chip.mid { background:rgba(168,85,247,0.2); color:#d8b4fe; }
.phase-chip.death { background:rgba(239,68,68,0.2); color:#fca5a5; }
.bowl-card { background:var(--card); border-radius:12px; padding:14px 18px; display:grid; grid-template-columns:auto 1fr auto; align-items:center; gap:16px; border-left:4px solid var(--purple); margin-bottom:10px; }
.bowl-card.good-spell { border-left-color:var(--green); }
.bowl-card.bad-spell { border-left-color:var(--red); }
.bowl-card.dnb-spell { border-left-color:var(--card2); opacity:0.6; }
.insight { background:linear-gradient(135deg,rgba(59,130,246,0.12),rgba(168,85,247,0.08)); border:1px solid rgba(59,130,246,0.25); border-radius:10px; padding:14px 18px; margin-bottom:12px; }
.insight .icon { font-size:1.2rem; display:inline-block; margin-right:6px; }
.insight strong { color:var(--accent); }
.mini-stat-row { display:flex; justify-content:space-between; align-items:center; padding:7px 0; border-bottom:1px solid rgba(255,255,255,0.04); }
.mini-stat-row:last-child { border-bottom:none; }
.mini-stat-row .lbl { color:var(--text2); font-size:0.82rem; }
.mini-stat-row .val { font-weight:600; font-size:0.82rem; }
.prog-bar { height:8px; border-radius:4px; background:var(--card2); overflow:hidden; margin-top:6px; }
.prog-bar-fill { height:100%; border-radius:4px; }
.download-btn { display:inline-block; margin-top:10px; padding:6px 14px; background:rgba(59,130,246,0.15); border:1px solid rgba(59,130,246,0.4); border-radius:8px; color:#93c5fd; font-size:0.75rem; cursor:pointer; transition:all 0.2s; }
.download-btn:hover { background:rgba(59,130,246,0.3); }
footer { text-align:center; padding:28px 0; color:var(--text2); font-size:0.78rem; border-top:1px solid var(--card2); margin-top:30px; }
.back-link { display:inline-block; margin-bottom:20px; color:var(--accent); font-size:0.85rem; text-decoration:none; }
.back-link:hover { text-decoration:underline; }
"""

CHART_JS_CDN = '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>'
DATALABELS_CDN = '<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0"></script>'

CHART_COMMON_JS = """
const GRID = { color:'rgba(255,255,255,0.06)' };
const TICK = { color:'#94a3b8', font:{size:11} };
const FONT = { size:11, family:"'Segoe UI',system-ui,sans-serif" };
Chart.register(ChartDataLabels);
const DL_OFF = { plugins: { datalabels: { display: false } } };

function downloadChart(id, name) {
  const a = document.createElement('a');
  a.href = document.getElementById(id).toDataURL('image/png');
  a.download = name + '.png';
  a.click();
}

function barDL(color) {
  return {
    datalabels: {
      display: true,
      color: color || '#e2e8f0',
      font: { size: 10, weight: '600' },
      anchor: 'end', align: 'end',
      formatter: v => v === 0 ? '' : v
    }
  };
}

function doughnutDL() {
  return {
    datalabels: {
      display: true,
      color: '#fff',
      font: { size: 11, weight: '700' },
      formatter: (v, ctx) => {
        const total = ctx.dataset.data.reduce((a,b) => a+b, 0);
        const pct = (v/total*100).toFixed(1);
        return v > 0 ? pct + '%' : '';
      }
    }
  };
}
"""

MATCHES = [
    {"day":"07","mon":"Feb","opp":"USA","full":"United States of America","venue":"Wankhede Stadium, Mumbai","result":"India won by 29 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"12","mon":"Feb","opp":"Namibia","full":"Namibia","venue":"Arun Jaitley Stadium, Delhi","result":"India won by 93 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"15","mon":"Feb","opp":"Pakistan","full":"Pakistan","venue":"R Premadasa Stadium, Colombo","result":"India won by 61 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"18","mon":"Feb","opp":"Netherlands","full":"Netherlands","venue":"Narendra Modi Stadium, Ahmedabad","result":"India won by 17 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"22","mon":"Feb","opp":"South Africa","full":"South Africa","venue":"Narendra Modi Stadium, Ahmedabad","result":"SA won by 76 runs","win":False,"is_final":False,"is_semi":False},
    {"day":"26","mon":"Feb","opp":"Zimbabwe","full":"Zimbabwe","venue":"MA Chidambaram Stadium, Chennai","result":"India won by 72 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"01","mon":"Mar","opp":"West Indies","full":"West Indies","venue":"Eden Gardens, Kolkata","result":"India won by 4 runs","win":True,"is_final":False,"is_semi":False},
    {"day":"05","mon":"Mar","opp":"England","full":"England","venue":"Wankhede Stadium, Mumbai","result":"India won by 7 runs","win":True,"is_final":False,"is_semi":True},
    {"day":"08","mon":"Mar","opp":"New Zealand","full":"New Zealand","venue":"Narendra Modi Stadium, Ahmedabad","result":"India won by 96 runs","win":True,"is_final":True,"is_semi":False},
]

def match_card_class(m, potm=False):
    if m["is_final"]: return "match-card final-match"
    if m["is_semi"]: return "match-card semi-match"
    if not m["win"]: return "match-card loss"
    return "match-card"

def match_badges(m, is_potm):
    badges = []
    if m["is_final"]: badges.append('<span class="match-badge badge-final">🏆 FINAL</span>')
    if m["is_semi"]: badges.append('<span class="match-badge badge-semi">★ SEMI FINAL</span>')
    if is_potm: badges.append('<span class="match-badge badge-potm-match">★ POTM</span>')
    return "\n".join(badges)

def sr_class(sr):
    if sr == 0: return "bad"
    if sr >= 170: return "gold-text"
    if sr >= 130: return "good"
    if sr >= 100: return "warn"
    return "bad"

def runs_color(r):
    if r == 0: return "bad"
    if r >= 50: return "gold-text"
    if r >= 25: return "good"
    return "warn"

def econ_class(e):
    if e <= 7: return "good"
    if e <= 9: return ""
    if e <= 11: return "warn"
    return "bad"

def page_head(title, avatar_color):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
{CHART_JS_CDN}
{DATALABELS_CDN}
<style>
{CSS}
</style>
</head>
<body>
<div class="container">
<a class="back-link" href="dashboard.html">← Back to Dashboard</a>
"""

def page_foot(name):
    return f"""
<footer>
  <p>Data: Cricsheet &bull; ICC Men's T20 World Cup 2026 &bull; India Analytics Dashboard</p>
  <p style="margin-top:4px;">Analysis: <span style="color:var(--india-orange);">{name}</span> &bull; Tournament: Feb 7 – Mar 8, 2026</p>
</footer>
</div>
"""

def header_html(initials, avatar_bg, name, role, potm_str, period):
    return f"""
<div class="header">
  <div class="player-hero">
    <div class="player-avatar" style="background:{avatar_bg};">{initials}</div>
    <div class="player-info">
      <h1>{name}</h1>
      <div class="subtitle">
        <span>🇮🇳 India</span>
        <span class="badge-role">{role}</span>
        {f'<span class="badge-potm">★ {potm_str}</span>' if potm_str else ''}
        <span style="color:var(--text2);">🏆 T20 World Cup 2026 Champions &bull; {period}</span>
      </div>
    </div>
  </div>
</div>
"""

def kpi_html(kpis):
    html = '<div class="kpi-row">\n'
    for color, value, label in kpis:
        html += f'  <div class="kpi {color}"><div class="value">{value}</div><div class="label">{label}</div></div>\n'
    html += '</div>\n'
    return html

def insight_box(insights):
    html = '<div class="section"><div class="section-title">🔥 Social Hype — Fire Stats</div>\n'
    for ins in insights:
        html += f'<div class="insight">{ins}</div>\n'
    html += '</div>\n'
    return html

def chart_card(title, canvas_id, height="280px", extra=""):
    return f"""<div class="card">
  <h3>{title}</h3>
  <div class="chart-container" style="height:{height};">
    <canvas id="{canvas_id}"></canvas>
  </div>
  {extra}
  <button class="download-btn" onclick="downloadChart('{canvas_id}','{canvas_id}')">📥 Download Chart</button>
</div>
"""

def bat_match_card(m, batting, potm=False):
    card_class = match_card_class(m, potm)
    badges = match_badges(m, potm)
    if batting is None:
        return f"""<div class="{card_class} dnb">
  {badges}
  <div class="match-date"><div class="day">{m['day']}</div><div class="mon">{m['mon']}</div></div>
  <div class="match-body">
    <div class="opp">vs {m['full']}</div>
    <div class="venue">{m['venue']} &bull; {m['result']}</div>
    <div class="dismissal muted">Did not bat</div>
  </div>
  <div class="match-score-block">
    <div class="runs dnb-text">DNB</div>
    <div class="meta">—</div>
  </div>
</div>"""
    runs = batting.get('runs', 0)
    balls = batting.get('balls', 0)
    fours = batting.get('fours', 0)
    sixes = batting.get('sixes', 0)
    not_out = batting.get('not_out', False)
    dismissal = batting.get('dismissal', '')
    phases = batting.get('phases', {})
    sr_val = round(runs / balls * 100, 1) if balls else 0
    rc = runs_color(runs)
    sc = sr_class(sr_val)
    not_out_mark = '<sup style="font-size:1rem">*</sup>' if not_out else ''
    phase_html = ""
    for ph, label, cls in [('pp','PP','pp'),('mid','Mid','mid'),('death','Death','death')]:
        if ph in phases:
            phase_html += f'<span class="phase-chip {cls}">{label}: {phases[ph]}</span>'
    return f"""<div class="{card_class}">
  {badges}
  <div class="match-date"><div class="day">{m['day']}</div><div class="mon">{m['mon']}</div></div>
  <div class="match-body">
    <div class="opp">vs {m['full']}</div>
    <div class="venue">{m['venue']} &bull; {m['result']}</div>
    <div class="dismissal">{dismissal if dismissal else ('Not Out*' if not_out else '')}</div>
    <div class="phase-row">{phase_html}</div>
  </div>
  <div class="match-score-block">
    <div class="runs {rc}">{runs}{not_out_mark}</div>
    <div class="meta">({balls}) &bull; 4s:{fours} &bull; 6s:{sixes}</div>
    <div class="sr {sc}">SR {sr_val}</div>
  </div>
</div>"""

def bowl_match_card(m, bowling, potm=False):
    badges = match_badges(m, potm)
    if bowling is None:
        return f"""<div class="bowl-card dnb-spell">
  {badges}
  <div class="match-date"><div class="day">{m['day']}</div><div class="mon">{m['mon']}</div></div>
  <div class="match-body"><div class="opp">vs {m['full']}</div><div class="venue muted">Did not bowl</div></div>
  <div class="match-score-block"><div class="runs dnb-text">DNB</div></div>
</div>"""
    overs = bowling.get('overs', 0)
    runs = bowling.get('runs', 0)
    wkts = bowling.get('wkts', 0)
    econ = bowling.get('econ', 0.0)
    dots = bowling.get('dots', 0)
    ec = econ_class(econ)
    spell_class = "bowl-card good-spell" if econ <= 7 else ("bowl-card bad-spell" if econ >= 12 else "bowl-card")
    return f"""<div class="{spell_class}">
  {badges}
  <div class="match-date"><div class="day">{m['day']}</div><div class="mon">{m['mon']}</div></div>
  <div class="match-body">
    <div class="opp">vs {m['full']}</div>
    <div class="venue">{m['venue']} &bull; {m['result']}</div>
    <div class="dismissal">{overs} ov &bull; Dots: {dots}</div>
  </div>
  <div class="match-score-block">
    <div class="runs {ec if ec else 'highlight'}" style="font-size:1.2rem;">{wkts}/{runs}</div>
    <div class="meta">Econ <span class="{ec}">{econ}</span></div>
  </div>
</div>"""

# ========== SAMSON ==========
def generate_samson():
    potm = [6,7]  # 0-indexed match indices
    bat_data = [
        None,
        {"runs":22,"balls":8,"fours":1,"sixes":3,"not_out":False,"dismissal":"caught","phases":{"pp":"22(8)"}},
        None,
        None,
        None,
        {"runs":24,"balls":15,"fours":1,"sixes":2,"not_out":False,"dismissal":"caught","phases":{"pp":"24(15)"}},
        {"runs":97,"balls":50,"fours":12,"sixes":4,"not_out":True,"dismissal":"","phases":{"pp":"24(13)","mid":"50(28)","death":"23(9)"}},
        {"runs":89,"balls":42,"fours":8,"sixes":7,"not_out":False,"dismissal":"caught","phases":{"pp":"41(20)","mid":"48(22)"}},
        {"runs":89,"balls":46,"fours":5,"sixes":8,"not_out":False,"dismissal":"caught","phases":{"pp":"33(17)","mid":"56(28)","death":"0(1)"}},
    ]
    match_cards = ""
    left_cards = ""
    right_cards = ""
    for i, m in enumerate(MATCHES):
        card = bat_match_card(m, bat_data[i], i in potm)
        if i < 5:
            left_cards += card
        else:
            right_cards += card

    runs_data = [0,22,0,0,0,24,97,89,89]
    labels = ['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']

    html = page_head("SV Samson — T20 World Cup 2026 Analysis", "#fbbf24")
    html += header_html("SS","linear-gradient(135deg,#fbbf24,#f59e0b)","Sanju Samson","WK-BATTER","2× Player of the Match (WI &amp; ENG)","Feb 12 – Mar 8, 2026")
    html += kpi_html([
        ("gold","321","Total Runs"),("green","80.25","Average"),("purple","199.38","Strike Rate"),
        ("orange","97*","High Score"),("cyan","24","Sixes Hit"),("","27","Fours Hit"),
        ("pink","5","Innings"),("red","4","Dismissals"),
    ])
    html += insight_box([
        '<span class="icon">🔥</span><strong>89 in BOTH knockouts</strong> — scored 89 vs England (Semi) and 89 vs New Zealand (Final). Ice-cold in the big moments.',
        '<span class="icon">⚡</span>Strike rate of <strong>199.38</strong> — the fastest keeper-batter at any T20 World Cup in history.',
        '<span class="icon">🏏</span><strong>97*</strong> not out vs West Indies — closest to a century without getting one. Carried India home.',
        '<span class="icon">👑</span><strong>2× POTM</strong> in the knockouts. He showed up when it mattered most — the definition of a big-game player.',
    ])
    html += f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">5 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_cards}</div><div class="match-list">{right_cards}</div></div>
</div>"""

    html += f"""<div class="section">
  <div class="section-title">📊 Batting Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match", "chartRuns", "280px")}
    {chart_card("Boundary Types (4s vs 6s)", "chartBoundary", "280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Phase-wise Runs (PP/Mid/Death)", "chartPhase", "280px")}
    {chart_card("Shot Profile Distribution", "chartShots", "280px")}
  </div>
</div>"""

    html += """<div class="section">
  <div class="section-title">⚡ Phase Deep Dive</div>
  <div class="grid-3">
    <div class="card" style="border-top:3px solid #3b82f6;">
      <h3>Powerplay (Ov 1-6)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">120</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">50</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val good">240.0</span></div>
    </div>
    <div class="card" style="border-top:3px solid #8b5cf6;">
      <h3>Middle Overs (Ov 7-15)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">154</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">78</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val good">197.4</span></div>
    </div>
    <div class="card" style="border-top:3px solid #ef4444;">
      <h3>Death Overs (Ov 16-20)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">23</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">10</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val warn">230.0</span></div>
    </div>
  </div>
</div>"""

    html += page_foot("Sanju Samson")
    html += f"""
<script>
{CHART_COMMON_JS}
const labels = {labels};
const runsData = {runs_data};
new Chart(document.getElementById('chartRuns'), {{
  type:'bar',
  data:{{ labels, datasets:[{{ label:'Runs', data:runsData,
    backgroundColor:runsData.map(r=>r===0?'#334155':r>=80?'#fbbf24':r>=50?'#22c55e':'#3b82f6'),
    borderRadius:6 }}] }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{display:false}}, ...barDL() }},
    scales:{{ x:{{grid:GRID,ticks:TICK}}, y:{{grid:GRID,ticks:TICK,beginAtZero:true}} }}
  }}
}});
new Chart(document.getElementById('chartBoundary'), {{
  type:'bar',
  data:{{ labels,
    datasets:[
      {{label:'Fours',data:[0,1,0,0,0,1,12,8,5],backgroundColor:'#3b82f6',borderRadius:4}},
      {{label:'Sixes',data:[0,3,0,0,0,2,4,7,8],backgroundColor:'#a855f7',borderRadius:4}},
    ]
  }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{labels:{{color:'#94a3b8'}}}}, datalabels:{{display:false}} }},
    scales:{{ x:{{grid:GRID,ticks:TICK,stacked:true}}, y:{{grid:GRID,ticks:TICK,stacked:true}} }}
  }}
}});
new Chart(document.getElementById('chartPhase'), {{
  type:'radar',
  data:{{
    labels:['Powerplay','Middle Overs','Death Overs'],
    datasets:[{{
      label:'Runs',data:[120,154,23],
      backgroundColor:'rgba(251,191,36,0.2)',borderColor:'#fbbf24',pointBackgroundColor:'#fbbf24',borderWidth:2
    }}]
  }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{labels:{{color:'#94a3b8'}}}}, datalabels:{{display:false}} }},
    scales:{{ r:{{ticks:{{color:'#94a3b8',backdropColor:'transparent'}},grid:{{color:'rgba(255,255,255,0.1)'}},pointLabels:{{color:'#e2e8f0',font:{{size:11}}}}}} }}
  }}
}});
new Chart(document.getElementById('chartShots'), {{
  type:'doughnut',
  data:{{ labels:['Sixes','Fours','Twos','Singles','Dots'],
    datasets:[{{data:[24,27,4,62,44],
      backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],
      borderWidth:2,borderColor:'#1e293b'}}]
  }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}}, ...doughnutDL() }}
  }}
}});
</script></body></html>"""
    return html

# ========== KISHAN ==========
def generate_kishan():
    potm = [2]
    bat_data = [
        {"runs":20,"balls":16,"fours":1,"sixes":2,"not_out":False,"dismissal":"caught","phases":{"pp":"20(16)"}},
        {"runs":61,"balls":24,"fours":6,"sixes":5,"not_out":False,"dismissal":"caught","phases":{"pp":"50(20)","mid":"11(4)"}},
        {"runs":77,"balls":40,"fours":10,"sixes":3,"not_out":False,"dismissal":"bowled","phases":{"pp":"42(25)","mid":"35(15)"}},
        {"runs":18,"balls":7,"fours":2,"sixes":1,"not_out":False,"dismissal":"bowled","phases":{"pp":"18(7)"}},
        {"runs":0,"balls":4,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"0(4)"}},
        {"runs":38,"balls":24,"fours":4,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"15(9)","mid":"23(15)"}},
        {"runs":10,"balls":6,"fours":2,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"10(6)"}},
        {"runs":39,"balls":18,"fours":4,"sixes":2,"not_out":False,"dismissal":"caught","phases":{"pp":"16(9)","mid":"23(9)"}},
        {"runs":54,"balls":25,"fours":4,"sixes":4,"not_out":False,"dismissal":"caught","phases":{"mid":"54(24)"}},
    ]
    left_cards = ""
    right_cards = ""
    for i, m in enumerate(MATCHES):
        card = bat_match_card(m, bat_data[i], i in potm)
        if i < 5:
            left_cards += card
        else:
            right_cards += card

    runs_data = [20,61,77,18,0,38,10,39,54]
    labels = ['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']

    html = page_head("IK Kishan — T20 World Cup 2026 Analysis","#fbbf24")
    html += header_html("IK","linear-gradient(135deg,#fbbf24,#ea580c)","Ishan Kishan","WK-BATTER","1× Player of the Match (PAK)","Feb 7 – Mar 8, 2026")
    html += kpi_html([
        ("gold","317","Total Runs"),("green","35.22","Average"),("purple","193.29","Strike Rate"),
        ("orange","77","High Score"),("cyan","18","Sixes Hit"),("","33","Fours Hit"),
        ("pink","9","Innings"),("red","6","WK Dismissals"),
    ])
    html += insight_box([
        '<span class="icon">🔥</span><strong>77 vs Pakistan</strong> — the most decisive innings of the Super 8s. Took Pakistan apart ball by ball.',
        '<span class="icon">⚡</span>Strike rate of <strong>193.29</strong> across 9 innings — more consistent than Samson, scoring in every game.',
        '<span class="icon">🏏</span><strong>54 in the Final</strong> vs New Zealand — showed up on the grandest stage.',
        '<span class="icon">👊</span><strong>317 runs in 9 innings</strong> — the tournament\'s most prolific WK-batter. Scored in 8 of 9 games.',
    ])
    html += f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">9 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_cards}</div><div class="match-list">{right_cards}</div></div>
</div>"""
    html += f"""<div class="section">
  <div class="section-title">📊 Batting Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match","chartRuns","280px")}
    {chart_card("Phase-wise Performance","chartPhase","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Boundary Distribution","chartBoundary","280px")}
    {chart_card("Shot Profile","chartShots","280px")}
  </div>
</div>"""
    html += """<div class="section">
  <div class="section-title">⚡ Phase Deep Dive</div>
  <div class="grid-3">
    <div class="card" style="border-top:3px solid #3b82f6;">
      <h3>Powerplay (Ov 1-6)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">161</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">71</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val good">226.8</span></div>
    </div>
    <div class="card" style="border-top:3px solid #8b5cf6;">
      <h3>Middle Overs (Ov 7-15)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">146</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">69</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val good">211.6</span></div>
    </div>
    <div class="card" style="border-top:3px solid #ef4444;">
      <h3>Death Overs (Ov 16-20)</h3>
      <div class="mini-stat-row"><span class="lbl">Runs</span><span class="val highlight">10</span></div>
      <div class="mini-stat-row"><span class="lbl">Balls</span><span class="val">24</span></div>
      <div class="mini-stat-row"><span class="lbl">Strike Rate</span><span class="val bad">41.7</span></div>
    </div>
  </div>
</div>"""
    html += page_foot("Ishan Kishan")
    html += f"""
<script>
{CHART_COMMON_JS}
const labels={labels};
const runsData={runs_data};
new Chart(document.getElementById('chartRuns'),{{
  type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,
    backgroundColor:runsData.map(r=>r===0?'#334155':r>=60?'#fbbf24':r>=30?'#22c55e':'#3b82f6'),borderRadius:6}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}
}});
new Chart(document.getElementById('chartPhase'),{{
  type:'radar',
  data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Runs',data:[161,146,10],
    backgroundColor:'rgba(251,191,36,0.2)',borderColor:'#fbbf24',pointBackgroundColor:'#fbbf24',borderWidth:2}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{r:{{ticks:{{color:'#94a3b8',backdropColor:'transparent'}},grid:{{color:'rgba(255,255,255,0.1)'}},pointLabels:{{color:'#e2e8f0',font:{{size:11}}}}}}}}}}
}});
new Chart(document.getElementById('chartBoundary'),{{
  type:'bar',data:{{labels,datasets:[
    {{label:'Fours',data:[1,6,10,2,0,4,2,4,4],backgroundColor:'#3b82f6',borderRadius:4}},
    {{label:'Sixes',data:[2,5,3,1,0,1,0,2,4],backgroundColor:'#a855f7',borderRadius:4}},
  ]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK,stacked:true}},y:{{grid:GRID,ticks:TICK,stacked:true}}}}}}
}});
new Chart(document.getElementById('chartShots'),{{
  type:'doughnut',data:{{labels:['Sixes','Fours','Twos','Singles','Dots'],
    datasets:[{{data:[18,33,5,60,48],backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],borderWidth:2,borderColor:'#1e293b'}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}
}});
</script></body></html>"""
    return html

# ========== SA YADAV ==========
def generate_yadav():
    potm = [0]
    bat_data = [
        {"runs":84,"balls":49,"fours":0,"sixes":5,"not_out":True,"dismissal":"","phases":{"pp":"1(2)","mid":"35(29)","death":"48(18)"}},
        {"runs":12,"balls":13,"fours":0,"sixes":1,"not_out":False,"dismissal":"stumped","phases":{"mid":"12(13)"}},
        {"runs":32,"balls":29,"fours":3,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"mid":"22(18)","death":"10(11)"}},
        {"runs":34,"balls":28,"fours":2,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"7(6)","mid":"27(22)"}},
        {"runs":18,"balls":22,"fours":2,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"11(11)","mid":"7(11)"}},
        {"runs":33,"balls":13,"fours":3,"sixes":2,"not_out":False,"dismissal":"caught","phases":{"mid":"33(13)"}},
        {"runs":18,"balls":16,"fours":1,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"3(6)","mid":"15(10)"}},
        {"runs":11,"balls":6,"fours":0,"sixes":1,"not_out":False,"dismissal":"stumped","phases":{"mid":"5(4)","death":"6(2)"}},
        {"runs":0,"balls":1,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"death":"0(1)"}},
    ]
    left_cards=""
    right_cards=""
    for i, m in enumerate(MATCHES):
        card = bat_match_card(m, bat_data[i], i in potm)
        if i<5: left_cards+=card
        else: right_cards+=card
    runs_data=[84,12,32,34,18,33,18,11,0]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("SA Yadav — T20 World Cup 2026 Analysis","#f59e0b")
    html+=header_html("SY","linear-gradient(135deg,#f59e0b,#ea580c)","Suryakumar Yadav","BATTER","1× Player of the Match (USA)","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("orange","242","Total Runs"),("green","30.25","Average"),("purple","136.72","Strike Rate"),
        ("gold","84*","High Score"),("cyan","10","Sixes Hit"),("","21","Fours Hit"),
        ("pink","9","Innings"),("","3","Fielding Dis."),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>84* off 49 vs USA</strong> — tournament opener, set the tone. India\'s captain\'s innings when it mattered.',
        '<span class="icon">⚡</span>His 360-degree game: hit sixes to all parts. <strong>5 sixes in the opening match alone</strong>.',
        '<span class="icon">💫</span>Scored in <strong>8 of 9 games</strong> — the only failure was a golden duck in the Final (1 ball).',
        '<span class="icon">🎯</span>SR of <strong>136.72</strong> across 177 balls — a tournament-long contribution from No. 3.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">9 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_cards}</div><div class="match-list">{right_cards}</div></div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Batting Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match","chartRuns","280px")}
    {chart_card("Phase-wise Runs","chartPhase","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Boundary Distribution","chartBoundary","280px")}
    {chart_card("Shot Profile","chartShots","280px")}
  </div>
</div>"""
    html+=page_foot("Suryakumar Yadav")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const runsData={runs_data};
new Chart(document.getElementById('chartRuns'),{{type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,backgroundColor:runsData.map(r=>r===0?'#334155':r>=70?'#fbbf24':r>=30?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartPhase'),{{type:'radar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Runs',data:[22,136,84],backgroundColor:'rgba(245,158,11,0.2)',borderColor:'#f59e0b',pointBackgroundColor:'#f59e0b',borderWidth:2}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{r:{{ticks:{{color:'#94a3b8',backdropColor:'transparent'}},grid:{{color:'rgba(255,255,255,0.1)'}},pointLabels:{{color:'#e2e8f0',font:{{size:11}}}}}}}}}}}});
new Chart(document.getElementById('chartBoundary'),{{type:'bar',data:{{labels,datasets:[{{label:'Fours',data:[0,0,3,2,2,3,1,0,0],backgroundColor:'#3b82f6',borderRadius:4}},{{label:'Sixes',data:[5,1,0,1,0,2,1,1,0],backgroundColor:'#a855f7',borderRadius:4}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK,stacked:true}},y:{{grid:GRID,ticks:TICK,stacked:true}}}}}}}});
new Chart(document.getElementById('chartShots'),{{type:'doughnut',data:{{labels:['Sixes','Fours','Twos','Singles','Dots'],datasets:[{{data:[10,21,3,80,63],backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== DUBE ==========
def generate_dube():
    potm=[3]
    bat_data=[
        {"runs":0,"balls":1,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"0(1)"}},
        {"runs":23,"balls":16,"fours":1,"sixes":1,"not_out":False,"dismissal":"run out","phases":{"mid":"13(9)","death":"10(7)"}},
        {"runs":27,"balls":17,"fours":3,"sixes":1,"not_out":False,"dismissal":"run out","phases":{"mid":"1(3)","death":"26(14)"}},
        {"runs":66,"balls":31,"fours":4,"sixes":6,"not_out":False,"dismissal":"caught","phases":{"mid":"26(19)","death":"40(12)"}},
        {"runs":42,"balls":37,"fours":1,"sixes":3,"not_out":False,"dismissal":"caught","phases":{"mid":"19(18)","death":"23(19)"}},
        None,
        {"runs":8,"balls":4,"fours":2,"sixes":0,"not_out":True,"dismissal":"","phases":{"death":"8(4)"}},
        {"runs":43,"balls":25,"fours":1,"sixes":4,"not_out":False,"dismissal":"run out","phases":{"mid":"28(19)","death":"15(6)"}},
        {"runs":26,"balls":8,"fours":1,"sixes":3,"not_out":True,"dismissal":"","phases":{"death":"26(8)"}},
    ]
    bowl_data=[
        None,
        {"overs":"2.2","runs":11,"wkts":1,"econ":4.71,"dots":7},
        None,
        {"overs":"3.0","runs":35,"wkts":2,"econ":11.67,"dots":5},
        {"overs":"2.0","runs":32,"wkts":1,"econ":16.0,"dots":3},
        {"overs":"2.0","runs":46,"wkts":1,"econ":23.0,"dots":2},
        None,
        {"overs":"1.0","runs":22,"wkts":0,"econ":22.0,"dots":0},
        None,
    ]
    left_bat=""
    right_bat=""
    for i,m in enumerate(MATCHES):
        card=bat_match_card(m,bat_data[i],i in potm)
        if i<5: left_bat+=card
        else: right_bat+=card
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i],i in potm)
    runs_data=[0,23,27,66,42,0,8,43,26]
    econ_data=[0,4.71,0,11.67,16.0,23.0,0,22.0,0]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("S Dube — T20 World Cup 2026 Analysis","#ea580c")
    html+=header_html("SD","linear-gradient(135deg,#ea580c,#a855f7)","Shivam Dube","ALL-ROUNDER","1× Player of the Match (NED)","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("orange","235","Batting Runs"),("green","39.17","Batting Avg"),("purple","169.06","Strike Rate"),
        ("gold","66","High Score"),("cyan","17","Sixes Hit"),("","15","Fours Hit"),
        ("pink","5","Bowling Wkts"),("red","14.13","Economy"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>66 off 31 vs Netherlands</strong> — SR 212.9. The innings that won POTM and sealed the group stage.',
        '<span class="icon">⚡</span><strong>26* off 8 in the FINAL</strong> — SR 325! Dube\'s finishing touch won India the World Cup.',
        '<span class="icon">💥</span><strong>17 sixes</strong> — most by any Indian batter in this tournament. Every six a statement.',
        '<span class="icon">🎯</span>Death overs SR of <strong>191.1</strong> across all matches — India\'s premier finisher, period.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">8 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_bat}</div><div class="match-list">{right_bat}</div></div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">5 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div class="card">
      <h3>Bowling Summary</h3>
      <div class="mini-stat-row"><span class="lbl">Total Overs</span><span class="val">10.2</span></div>
      <div class="mini-stat-row"><span class="lbl">Wickets</span><span class="val good">5</span></div>
      <div class="mini-stat-row"><span class="lbl">Economy</span><span class="val bad">14.13</span></div>
      <div class="mini-stat-row"><span class="lbl">Death Wkts</span><span class="val good">4</span></div>
      <div class="mini-stat-row"><span class="lbl">Middle Wkts</span><span class="val">2</span></div>
      {chart_card("Economy Per Spell","chartEcon","180px")}
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Batting Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match","chartRuns","280px")}
    {chart_card("Shot Profile","chartShots","280px")}
  </div>
</div>"""
    html+=page_foot("Shivam Dube")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};
const runsData={runs_data};
const econData={econ_data};
new Chart(document.getElementById('chartRuns'),{{type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,backgroundColor:runsData.map(r=>r===0?'#334155':r>=60?'#fbbf24':r>=30?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'bar',data:{{labels:['NAM','NED','SA','ZIM','ENG'],datasets:[{{label:'Economy',data:[4.71,11.67,16.0,23.0,22.0],backgroundColor:['#22c55e','#f59e0b','#ef4444','#ef4444','#ef4444'],borderRadius:5}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartShots'),{{type:'doughnut',data:{{labels:['Sixes','Fours','Twos','Singles','Dots'],datasets:[{{data:[17,15,3,61,43],backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== PANDYA ==========
def generate_pandya():
    potm=[1,5]
    bat_data=[
        {"runs":5,"balls":6,"fours":1,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"mid":"5(6)"}},
        {"runs":52,"balls":28,"fours":4,"sixes":4,"not_out":False,"dismissal":"caught","phases":{"mid":"26(15)","death":"26(13)"}},
        {"runs":0,"balls":1,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"mid":"0(1)"}},
        {"runs":30,"balls":21,"fours":0,"sixes":3,"not_out":False,"dismissal":"caught","phases":{"mid":"5(6)","death":"25(15)"}},
        {"runs":18,"balls":17,"fours":0,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"mid":"18(17)"}},
        {"runs":50,"balls":23,"fours":2,"sixes":4,"not_out":True,"dismissal":"","phases":{"mid":"12(8)","death":"38(15)"}},
        {"runs":17,"balls":14,"fours":2,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"mid":"1(1)","death":"16(13)"}},
        {"runs":27,"balls":12,"fours":3,"sixes":2,"not_out":False,"dismissal":"run out","phases":{"death":"27(12)"}},
        {"runs":18,"balls":13,"fours":1,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"death":"18(13)"}},
    ]
    bowl_data=[
        {"overs":"4.0","runs":34,"wkts":0,"econ":8.5,"dots":7},
        {"overs":"4.0","runs":21,"wkts":2,"econ":5.25,"dots":12},
        {"overs":"3.0","runs":16,"wkts":2,"econ":5.33,"dots":13},
        {"overs":"3.0","runs":40,"wkts":1,"econ":13.33,"dots":2},
        {"overs":"4.0","runs":45,"wkts":0,"econ":11.25,"dots":6},
        {"overs":"3.0","runs":21,"wkts":0,"econ":7.0,"dots":8},
        {"overs":"4.0","runs":40,"wkts":1,"econ":10.0,"dots":11},
        {"overs":"4.0","runs":38,"wkts":2,"econ":9.5,"dots":8},
        {"overs":"4.0","runs":36,"wkts":1,"econ":9.0,"dots":6},
    ]
    left_bat=""
    right_bat=""
    for i,m in enumerate(MATCHES):
        card=bat_match_card(m,bat_data[i],i in potm)
        if i<5: left_bat+=card
        else: right_bat+=card
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i],i in potm)
    runs_data=[5,52,0,30,18,50,17,27,18]
    econ_data=[8.5,5.25,5.33,13.33,11.25,7.0,10.0,9.5,9.0]
    wkts_data=[0,2,2,1,0,0,1,2,1]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("HH Pandya — T20 World Cup 2026 Analysis","#a855f7")
    html+=header_html("HP","linear-gradient(135deg,#a855f7,#ea580c)","Hardik Pandya","ALL-ROUNDER","2× Player of the Match (NAM &amp; ZIM)","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("orange","217","Batting Runs"),("green","27.12","Batting Avg"),("purple","160.74","Strike Rate"),
        ("gold","52","High Score"),("cyan","9","Bowling Wkts"),("","8.82","Economy"),
        ("pink","9","Matches"),("red","2","POTM Awards"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>52 vs Namibia + 50* vs Zimbabwe</strong> — back-to-back POTM performances with both bat AND ball.',
        '<span class="icon">⚡</span>Bowling economy of <strong>5.25 vs Namibia</strong> and <strong>5.33 vs Pakistan</strong> — world-class PP bowling.',
        '<span class="icon">🎳</span><strong>9 wickets across the tournament</strong> at economy 8.82 — India\'s most reliable seam option.',
        '<span class="icon">🏆</span>The <strong>only player</strong> to win POTM in both batting AND bowling-dominant performances.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">9 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_bat}</div><div class="match-list">{right_bat}</div></div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">9 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div>
      {chart_card("Wickets Per Match","chartWkts","220px")}
      {chart_card("Economy Per Match","chartEcon","220px")}
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 All-Round Charts</div>
  <div class="grid-2">
    {chart_card("Batting Runs Per Match","chartRuns","280px")}
    {chart_card("Phase Wickets (PP/Mid/Death)","chartPhaseWkts","280px")}
  </div>
</div>"""
    html+=page_foot("Hardik Pandya")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};
const runsData={runs_data};
const econData={econ_data};
const wktsData={wkts_data};
new Chart(document.getElementById('chartRuns'),{{type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,backgroundColor:runsData.map(r=>r===0?'#334155':r>=40?'#fbbf24':r>=20?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartWkts'),{{type:'bar',data:{{labels,datasets:[{{label:'Wickets',data:wktsData,backgroundColor:wktsData.map(w=>w>=2?'#22c55e':w===1?'#3b82f6':'#334155'),borderRadius:5}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:4}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'line',data:{{labels,datasets:[{{label:'Economy',data:econData,borderColor:'#a855f7',backgroundColor:'rgba(168,85,247,0.1)',borderWidth:2.5,pointRadius:5,pointBackgroundColor:'#a855f7',tension:0.3}},{{label:'Ref (8.0)',data:Array(9).fill(8.0),borderColor:'#ef4444',borderWidth:1,borderDash:[4,4],pointRadius:0,datalabels:{{display:false}}}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,min:4,max:16}}}}}}}});
new Chart(document.getElementById('chartPhaseWkts'),{{type:'bar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Wickets',data:[2,3,4],backgroundColor:['#3b82f6','#8b5cf6','#ef4444'],borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:6}}}}}}}});
</script></body></html>"""
    return html

# ========== TILAK VARMA ==========
def generate_tilak():
    potm=[]
    bat_data=[
        {"runs":25,"balls":16,"fours":3,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"25(16)"}},
        {"runs":25,"balls":21,"fours":3,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"13(8)","mid":"12(13)"}},
        {"runs":25,"balls":24,"fours":2,"sixes":1,"not_out":False,"dismissal":"lbw","phases":{"pp":"10(7)","mid":"15(17)"}},
        {"runs":31,"balls":27,"fours":3,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"26(20)","mid":"5(7)"}},
        {"runs":1,"balls":2,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"1(2)"}},
        {"runs":44,"balls":16,"fours":1,"sixes":3,"not_out":True,"dismissal":"","phases":{"mid":"4(1)","death":"40(15)"}},
        {"runs":27,"balls":15,"fours":4,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"mid":"27(15)"}},
        {"runs":21,"balls":7,"fours":0,"sixes":3,"not_out":False,"dismissal":"bowled","phases":{"death":"21(7)"}},
        {"runs":8,"balls":6,"fours":0,"sixes":0,"not_out":True,"dismissal":"","phases":{"death":"8(6)"}},
    ]
    left_bat=""
    right_bat=""
    for i,m in enumerate(MATCHES):
        card=bat_match_card(m,bat_data[i],i in potm)
        if i<5: left_bat+=card
        else: right_bat+=card
    runs_data=[25,25,25,31,1,44,27,21,8]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("Tilak Varma — T20 World Cup 2026 Analysis","#ea580c")
    html+=header_html("TV","linear-gradient(135deg,#ea580c,#3b82f6)","Tilak Varma","BATTER","","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("orange","207","Total Runs"),("green","29.57","Average"),("purple","154.48","Strike Rate"),
        ("gold","44*","High Score"),("cyan","11","Sixes Hit"),("","18","Fours Hit"),
        ("pink","9","Innings"),("red","8","Catches — Most in Team"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>8 catches</strong> — the most by ANY India fielder this tournament. A match-winner in the field!',
        '<span class="icon">⚡</span><strong>21 off 7 vs England</strong> (SR 300) in the Semi Final — that\'s how you play a knockout.',
        '<span class="icon">🏏</span>Incredible consistency: scored <strong>25 in 3 consecutive games</strong> (USA, NAM, PAK).',
        '<span class="icon">💪</span><strong>44* vs Zimbabwe</strong> — unbeaten, unstoppable. Death overs SR of 266+ in that game.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">9 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_bat}</div><div class="match-list">{right_bat}</div></div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Batting Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match","chartRuns","280px")}
    {chart_card("Phase-wise Runs","chartPhase","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Boundary Distribution","chartBoundary","280px")}
    {chart_card("Shot Profile","chartShots","280px")}
  </div>
</div>"""
    html+="""<div class="section">
  <div class="section-title">🧤 Fielding Brilliance <span class="badge green">8 Catches</span></div>
  <div class="card">
    <div class="insight"><span class="icon">🌟</span>Tilak Varma took <strong>8 catches</strong> across the tournament — the most by any India fielder. A genuine match-winner in the field.</div>
    <div class="mini-stat-row"><span class="lbl">Total Catches</span><span class="val gold-text">8</span></div>
    <div class="mini-stat-row"><span class="lbl">Fielding Dismissals</span><span class="val good">8</span></div>
    <div class="mini-stat-row"><span class="lbl">Fielding Rating</span><span class="val gold-text">Best in Team</span></div>
  </div>
</div>"""
    html+=page_foot("Tilak Varma")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const runsData={runs_data};
new Chart(document.getElementById('chartRuns'),{{type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,backgroundColor:runsData.map(r=>r===0?'#334155':r>=40?'#fbbf24':r>=25?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartPhase'),{{type:'radar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Runs',data:[101,62,69],backgroundColor:'rgba(234,88,12,0.2)',borderColor:'#ea580c',pointBackgroundColor:'#ea580c',borderWidth:2}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{r:{{ticks:{{color:'#94a3b8',backdropColor:'transparent'}},grid:{{color:'rgba(255,255,255,0.1)'}},pointLabels:{{color:'#e2e8f0',font:{{size:11}}}}}}}}}}}});
new Chart(document.getElementById('chartBoundary'),{{type:'bar',data:{{labels,datasets:[{{label:'Fours',data:[3,3,2,3,0,1,4,0,0],backgroundColor:'#3b82f6',borderRadius:4}},{{label:'Sixes',data:[1,0,1,1,0,3,1,3,0],backgroundColor:'#a855f7',borderRadius:4}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK,stacked:true}},y:{{grid:GRID,ticks:TICK,stacked:true}}}}}}}});
new Chart(document.getElementById('chartShots'),{{type:'doughnut',data:{{labels:['Sixes','Fours','Twos','Singles','Dots'],datasets:[{{data:[11,18,2,55,48],backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== ABHISHEK ==========
def generate_abhishek():
    potm=[]
    bat_data=[
        {"runs":0,"balls":1,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"0(1)"}},
        None,
        {"runs":0,"balls":4,"fours":0,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"0(4)"}},
        {"runs":0,"balls":3,"fours":0,"sixes":0,"not_out":False,"dismissal":"bowled","phases":{"pp":"0(3)"}},
        {"runs":15,"balls":12,"fours":2,"sixes":1,"not_out":False,"dismissal":"caught","phases":{"pp":"15(12)"}},
        {"runs":55,"balls":30,"fours":4,"sixes":4,"not_out":False,"dismissal":"caught","phases":{"pp":"33(13)","mid":"22(17)"}},
        {"runs":10,"balls":11,"fours":2,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"10(11)"}},
        {"runs":9,"balls":7,"fours":2,"sixes":0,"not_out":False,"dismissal":"caught","phases":{"pp":"9(7)"}},
        {"runs":52,"balls":21,"fours":6,"sixes":3,"not_out":False,"dismissal":"caught","phases":{"pp":"51(19)","mid":"1(2)"}},
    ]
    left_bat=""
    right_bat=""
    for i,m in enumerate(MATCHES):
        card=bat_match_card(m,bat_data[i])
        if i<5: left_bat+=card
        else: right_bat+=card
    runs_data=[0,0,0,0,15,55,10,9,52]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("Abhishek Sharma — T20 World Cup 2026 Analysis","#ea580c")
    html+=header_html("AS","linear-gradient(135deg,#ea580c,#22c55e)","Abhishek Sharma","OPENING BATTER / ALL-ROUNDER","","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("orange","141","Total Runs"),("green","17.62","Average"),("purple","158.43","Strike Rate"),
        ("gold","55","High Score"),("cyan","8","Sixes Hit"),("","16","Fours Hit"),
        ("pink","8","Innings"),("red","1","Bowling Wkt"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>52 in the FINAL</strong> vs New Zealand — walked out and smashed 51 off 19 in the powerplay alone!',
        '<span class="icon">⚡</span><strong>55 vs Zimbabwe</strong> was his first big score — and he went massive when India needed it.',
        '<span class="icon">🎳</span>Took a wicket in the Final too — <strong>1/5 in 1 over</strong>. A true all-round contribution on the biggest day.',
        '<span class="icon">💪</span>Returned from early-tournament struggles (3 ducks) to become a <strong>Final hero</strong>. The comeback king.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">📅 Match-by-Match Batting <span class="badge orange">8 Innings</span></div>
  <div class="grid-2"><div class="match-list">{left_bat}</div><div class="match-list">{right_bat}</div></div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Charts</div>
  <div class="grid-2">
    {chart_card("Runs Per Match","chartRuns","280px")}
    {chart_card("Shot Profile","chartShots","280px")}
  </div>
</div>"""
    html+=page_foot("Abhishek Sharma")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const runsData={runs_data};
new Chart(document.getElementById('chartRuns'),{{type:'bar',data:{{labels,datasets:[{{label:'Runs',data:runsData,backgroundColor:runsData.map(r=>r===0?'#334155':r>=50?'#fbbf24':r>=20?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true}}}}}}}});
new Chart(document.getElementById('chartShots'),{{type:'doughnut',data:{{labels:['Sixes','Fours','Twos','Singles','Dots'],datasets:[{{data:[8,16,2,34,29],backgroundColor:['#a855f7','#3b82f6','#22c55e','#f59e0b','#ef4444'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== BUMRAH ==========
def generate_bumrah():
    potm=[8]
    bowl_data=[
        None,
        {"overs":"4.0","runs":20,"wkts":1,"econ":5.0,"dots":12},
        {"overs":"2.0","runs":17,"wkts":2,"econ":8.5,"dots":5},
        {"overs":"3.0","runs":17,"wkts":1,"econ":5.67,"dots":11},
        {"overs":"4.0","runs":15,"wkts":3,"econ":3.75,"dots":12},
        {"overs":"3.0","runs":21,"wkts":0,"econ":7.0,"dots":8},
        {"overs":"4.0","runs":36,"wkts":2,"econ":9.0,"dots":6},
        {"overs":"4.0","runs":33,"wkts":1,"econ":8.25,"dots":8},
        {"overs":"4.0","runs":15,"wkts":4,"econ":3.75,"dots":12},
    ]
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i],i in potm)
    wkts_data=[0,1,2,1,3,0,2,1,4]
    econ_data=[0,5.0,8.5,5.67,3.75,7.0,9.0,8.25,3.75]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("JJ Bumrah — T20 World Cup 2026 Analysis","#3b82f6")
    html+=header_html("JB","linear-gradient(135deg,#1e40af,#3b82f6)","Jasprit Bumrah","BOWLER","1× Player of the Match (FINAL)","Feb 12 – Mar 8, 2026")
    html+=kpi_html([
        ("cyan","14","Total Wickets"),("green","6.21","Economy"),("purple","12.0","Strike Rate"),
        ("gold","4/15","Best Spell"),("orange","28","Overs Bowled"),("","49","Dot Balls"),
        ("pink","8","Matches"),("red","6","PP + Death Wkts"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>4/15 in the FINAL</strong> — economy 3.75. Dismantled New Zealand on cricket\'s grandest stage. POTM winner.',
        '<span class="icon">⚡</span><strong>3/15 vs South Africa</strong> (econ 3.75) — the only bowler to contain the Proteas. India\'s match-saver.',
        '<span class="icon">🎯</span><strong>14 wickets</strong> at economy 6.21 — best figures for any pace bowler in this tournament.',
        '<span class="icon">💣</span><strong>6 Powerplay + 6 Death wickets</strong> — lethal in both phases. Batters have nowhere to hide.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">8 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div class="card">
      <h3>Bowling Summary</h3>
      <div class="mini-stat-row"><span class="lbl">Total Wickets</span><span class="val gold-text">14</span></div>
      <div class="mini-stat-row"><span class="lbl">Economy Rate</span><span class="val good">6.21</span></div>
      <div class="mini-stat-row"><span class="lbl">Bowling Average</span><span class="val good">12.43</span></div>
      <div class="mini-stat-row"><span class="lbl">Bowling Strike Rate</span><span class="val good">12.0</span></div>
      <div class="mini-stat-row"><span class="lbl">Best Spell</span><span class="val gold-text">4/15 vs NZ (FINAL)</span></div>
      <div class="mini-stat-row"><span class="lbl">Dot Balls</span><span class="val good">49</span></div>
      <div class="mini-stat-row"><span class="lbl">Powerplay Wickets</span><span class="val">6</span></div>
      <div class="mini-stat-row"><span class="lbl">Death Wickets</span><span class="val">6</span></div>
      <div class="mini-stat-row"><span class="lbl">Middle Wickets</span><span class="val">2</span></div>
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Bowling Charts</div>
  <div class="grid-2">
    {chart_card("Wickets Per Match","chartWkts","280px")}
    {chart_card("Economy Per Match","chartEcon","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Wickets by Phase","chartPhaseWkts","280px")}
    {chart_card("Dot Ball % vs Boundary %","chartDotBound","280px")}
  </div>
</div>"""
    html+=page_foot("Jasprit Bumrah")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};
const wktsData={wkts_data};
const econData={econ_data};
new Chart(document.getElementById('chartWkts'),{{type:'bar',data:{{labels,datasets:[{{label:'Wickets',data:wktsData,backgroundColor:wktsData.map(w=>w>=4?'#fbbf24':w>=2?'#22c55e':w===1?'#3b82f6':'#334155'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:5}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'line',data:{{labels:['NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)'],datasets:[{{label:'Economy',data:[5.0,8.5,5.67,3.75,7.0,9.0,8.25,3.75],borderColor:'#3b82f6',backgroundColor:'rgba(59,130,246,0.1)',borderWidth:2.5,pointRadius:5,pointBackgroundColor:'#3b82f6',tension:0.3}},{{label:'Ref(8.0)',data:Array(8).fill(8.0),borderColor:'#ef4444',borderWidth:1,borderDash:[4,4],pointRadius:0,datalabels:{{display:false}}}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,min:2,max:12}}}}}}}});
new Chart(document.getElementById('chartPhaseWkts'),{{type:'bar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Wickets',data:[6,2,6],backgroundColor:['#3b82f6','#8b5cf6','#ef4444'],borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:8}}}}}}}});
new Chart(document.getElementById('chartDotBound'),{{type:'doughnut',data:{{labels:['Dot Balls (49)','Boundaries Conceded','Other'],datasets:[{{data:[49,22,97],backgroundColor:['#22c55e','#ef4444','#3b82f6'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== CV VARUN ==========
def generate_varun():
    potm=[]
    bowl_data=[
        {"overs":"4.0","runs":24,"wkts":1,"econ":6.0,"dots":10},
        {"overs":"2.0","runs":7,"wkts":3,"econ":3.5,"dots":6},
        {"overs":"3.0","runs":17,"wkts":2,"econ":5.67,"dots":8},
        {"overs":"3.0","runs":14,"wkts":3,"econ":4.67,"dots":9},
        {"overs":"4.0","runs":47,"wkts":1,"econ":11.75,"dots":7},
        {"overs":"4.0","runs":35,"wkts":1,"econ":8.75,"dots":8},
        {"overs":"4.0","runs":40,"wkts":1,"econ":10.0,"dots":5},
        {"overs":"4.0","runs":64,"wkts":1,"econ":16.0,"dots":3},
        {"overs":"3.0","runs":39,"wkts":1,"econ":13.0,"dots":4},
    ]
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i])
    wkts_data=[1,3,2,3,1,1,1,1,1]
    econ_data=[6.0,3.5,5.67,4.67,11.75,8.75,10.0,16.0,13.0]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("CV Varun — T20 World Cup 2026 Analysis","#3b82f6")
    html+=header_html("CV","linear-gradient(135deg,#1e40af,#06b6d4)","Varun Chakravarthy","SPINNER","","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("cyan","14","Total Wickets"),("green","9.26","Economy"),("purple","13.3","Strike Rate"),
        ("gold","3/7","Best Spell"),("orange","31","Overs Bowled"),("","60","Dot Balls"),
        ("pink","9","Matches"),("red","9","Middle Wkts"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>3/7 vs Namibia</strong> (econ 3.5) — the most economical spell by any Indian bowler in the tournament.',
        '<span class="icon">⚡</span><strong>3/14 vs Netherlands</strong> (econ 4.67) — back-to-back magical spells in group stage.',
        '<span class="icon">🌀</span><strong>9 middle-over wickets</strong> — the MIDDLE OVERS KING. Strangled opponents from overs 7-15.',
        '<span class="icon">🎯</span><strong>14 wickets</strong> — joint top wicket-taker alongside Bumrah. The spin twin delivered.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">9 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div class="card">
      <h3>Bowling Summary</h3>
      <div class="mini-stat-row"><span class="lbl">Total Wickets</span><span class="val gold-text">14</span></div>
      <div class="mini-stat-row"><span class="lbl">Economy</span><span class="val warn">9.26</span></div>
      <div class="mini-stat-row"><span class="lbl">Best Spell</span><span class="val gold-text">3/7 vs NAM</span></div>
      <div class="mini-stat-row"><span class="lbl">Powerplay Wkts</span><span class="val">2</span></div>
      <div class="mini-stat-row"><span class="lbl">Middle Wkts</span><span class="val good">9</span></div>
      <div class="mini-stat-row"><span class="lbl">Death Wkts</span><span class="val">3</span></div>
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Bowling Charts</div>
  <div class="grid-2">
    {chart_card("Wickets Per Match","chartWkts","280px")}
    {chart_card("Economy Per Match","chartEcon","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Wickets by Phase","chartPhaseWkts","280px")}
    {chart_card("Dot Ball Distribution","chartDotBound","280px")}
  </div>
</div>"""
    html+=page_foot("Varun Chakravarthy")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const wktsData={wkts_data};const econData={econ_data};
new Chart(document.getElementById('chartWkts'),{{type:'bar',data:{{labels,datasets:[{{label:'Wickets',data:wktsData,backgroundColor:wktsData.map(w=>w>=3?'#fbbf24':w>=2?'#22c55e':'#3b82f6'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:4}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'line',data:{{labels,datasets:[{{label:'Economy',data:econData,borderColor:'#06b6d4',backgroundColor:'rgba(6,182,212,0.1)',borderWidth:2.5,pointRadius:5,pointBackgroundColor:'#06b6d4',tension:0.3}},{{label:'Ref(8.0)',data:Array(9).fill(8.0),borderColor:'#ef4444',borderWidth:1,borderDash:[4,4],pointRadius:0,datalabels:{{display:false}}}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,min:2,max:18}}}}}}}});
new Chart(document.getElementById('chartPhaseWkts'),{{type:'bar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Wickets',data:[2,9,3],backgroundColor:['#3b82f6','#8b5cf6','#ef4444'],borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:11}}}}}}}});
new Chart(document.getElementById('chartDotBound'),{{type:'doughnut',data:{{labels:['Dot Balls (60)','Boundaries Conceded','Other'],datasets:[{{data:[60,28,98],backgroundColor:['#22c55e','#ef4444','#3b82f6'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== AR PATEL ==========
def generate_patel():
    potm=[]
    bowl_data=[
        {"overs":"4.0","runs":24,"wkts":2,"econ":6.0,"dots":10},
        {"overs":"3.0","runs":20,"wkts":2,"econ":6.67,"dots":11},
        {"overs":"4.0","runs":29,"wkts":2,"econ":7.25,"dots":13},
        None,
        None,
        {"overs":"4.0","runs":35,"wkts":1,"econ":8.75,"dots":6},
        {"overs":"4.0","runs":35,"wkts":0,"econ":8.75,"dots":9},
        {"overs":"3.0","runs":35,"wkts":1,"econ":11.67,"dots":5},
        {"overs":"3.0","runs":27,"wkts":3,"econ":9.0,"dots":8},
    ]
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i])
    wkts_data=[2,2,2,0,0,1,0,1,3]
    econ_data=[6.0,6.67,7.25,0,0,8.75,8.75,11.67,9.0]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("AR Patel — T20 World Cup 2026 Analysis","#a855f7")
    html+=header_html("AP","linear-gradient(135deg,#a855f7,#1e40af)","Axar Patel","SPIN ALL-ROUNDER","","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("purple","11","Total Wickets"),("green","8.20","Economy"),("cyan","13.6","Strike Rate"),
        ("gold","3/27","Best Spell (FINAL)"),("orange","25","Overs Bowled"),("","62","Dot Balls"),
        ("pink","7","Bowling Innings"),("red","4","Catches"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>3/27 in the FINAL</strong> vs New Zealand — took 3 wickets when it mattered most!',
        '<span class="icon">⚡</span>Took <strong>2 wickets in each of the first 3 games</strong> — set up India\'s group stage dominance.',
        '<span class="icon">🌀</span><strong>6 middle-over wickets</strong> — the backbone of India\'s spin attack in the powerplay and middle.',
        '<span class="icon">🤲</span><strong>4 catches</strong> to go with 11 wickets — a complete all-round package.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">7 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div class="card">
      <h3>Bowling Summary</h3>
      <div class="mini-stat-row"><span class="lbl">Total Wickets</span><span class="val gold-text">11</span></div>
      <div class="mini-stat-row"><span class="lbl">Economy</span><span class="val">8.20</span></div>
      <div class="mini-stat-row"><span class="lbl">Best Spell</span><span class="val gold-text">3/27 vs NZ (FINAL)</span></div>
      <div class="mini-stat-row"><span class="lbl">Powerplay Wkts</span><span class="val">3</span></div>
      <div class="mini-stat-row"><span class="lbl">Middle Wkts</span><span class="val good">6</span></div>
      <div class="mini-stat-row"><span class="lbl">Death Wkts</span><span class="val">2</span></div>
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Bowling Charts</div>
  <div class="grid-2">
    {chart_card("Wickets Per Match","chartWkts","280px")}
    {chart_card("Economy Per Match","chartEcon","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Wickets by Phase","chartPhaseWkts","280px")}
    {chart_card("Dot Ball Distribution","chartDotBound","280px")}
  </div>
</div>"""
    html+=page_foot("Axar Patel")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const wktsData={wkts_data};const econData={econ_data};
new Chart(document.getElementById('chartWkts'),{{type:'bar',data:{{labels,datasets:[{{label:'Wickets',data:wktsData,backgroundColor:wktsData.map(w=>w>=3?'#fbbf24':w>=2?'#22c55e':w===1?'#3b82f6':'#334155'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:4}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'line',data:{{labels:['USA','NAM','PAK','ZIM','WI','ENG','NZ(F)'],datasets:[{{label:'Economy',data:[6.0,6.67,7.25,8.75,8.75,11.67,9.0],borderColor:'#a855f7',backgroundColor:'rgba(168,85,247,0.1)',borderWidth:2.5,pointRadius:5,pointBackgroundColor:'#a855f7',tension:0.3}},{{label:'Ref(8.0)',data:Array(7).fill(8.0),borderColor:'#ef4444',borderWidth:1,borderDash:[4,4],pointRadius:0,datalabels:{{display:false}}}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,min:4,max:14}}}}}}}});
new Chart(document.getElementById('chartPhaseWkts'),{{type:'bar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Wickets',data:[3,6,2],backgroundColor:['#3b82f6','#8b5cf6','#ef4444'],borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:8}}}}}}}});
new Chart(document.getElementById('chartDotBound'),{{type:'doughnut',data:{{labels:['Dot Balls (62)','Boundaries Conceded','Other'],datasets:[{{data:[62,24,64],backgroundColor:['#22c55e','#ef4444','#a855f7'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html

# ========== ARSHDEEP ==========
def generate_arshdeep():
    potm=[]
    bowl_data=[
        {"overs":"4.0","runs":18,"wkts":2,"econ":4.5,"dots":12},
        {"overs":"3.0","runs":36,"wkts":1,"econ":12.0,"dots":4},
        None,
        {"overs":"3.0","runs":22,"wkts":0,"econ":7.33,"dots":7},
        {"overs":"4.0","runs":28,"wkts":2,"econ":7.0,"dots":9},
        {"overs":"4.0","runs":24,"wkts":3,"econ":6.0,"dots":12},
        {"overs":"4.0","runs":43,"wkts":0,"econ":10.75,"dots":8},
        {"overs":"4.0","runs":51,"wkts":1,"econ":12.75,"dots":8},
        {"overs":"4.0","runs":32,"wkts":0,"econ":8.0,"dots":11},
    ]
    bowl_cards=""
    for i,m in enumerate(MATCHES):
        bowl_cards+=bowl_match_card(m,bowl_data[i])
    wkts_data=[2,1,0,0,2,3,0,1,0]
    econ_data=[4.5,12.0,0,7.33,7.0,6.0,10.75,12.75,8.0]
    labels=['USA','NAM','PAK','NED','SA','ZIM','WI','ENG','NZ(F)']
    html=page_head("Arshdeep Singh — T20 World Cup 2026 Analysis","#3b82f6")
    html+=header_html("AR","linear-gradient(135deg,#1e40af,#22c55e)","Arshdeep Singh","LEFT-ARM PACER","","Feb 7 – Mar 8, 2026")
    html+=kpi_html([
        ("cyan","9","Total Wickets"),("green","8.47","Economy"),("purple","20.0","Strike Rate"),
        ("gold","3/24","Best Spell"),("orange","30","Overs Bowled"),("","71","Dot Balls"),
        ("pink","8","Matches"),("red","5","Death Wickets"),
    ])
    html+=insight_box([
        '<span class="icon">🔥</span><strong>2/18 vs USA</strong> (econ 4.5) — perfect tournament opener. Set the tone with 12 dot balls.',
        '<span class="icon">⚡</span><strong>3/24 vs Zimbabwe</strong> — his best figures, 3 wickets with 12 dot balls.',
        '<span class="icon">🎯</span><strong>5 death wickets</strong> — India\'s go-to death bowler, breaking partnerships at the end.',
        '<span class="icon">💪</span><strong>71 dot balls</strong> in 30 overs — the pressure-merchant. Batters are always under the pump.',
    ])
    html+=f"""<div class="section">
  <div class="section-title">🎳 Match-by-Match Bowling <span class="badge purple">8 Spells</span></div>
  <div class="grid-2">
    <div>{bowl_cards}</div>
    <div class="card">
      <h3>Bowling Summary</h3>
      <div class="mini-stat-row"><span class="lbl">Total Wickets</span><span class="val highlight">9</span></div>
      <div class="mini-stat-row"><span class="lbl">Economy</span><span class="val warn">8.47</span></div>
      <div class="mini-stat-row"><span class="lbl">Best Spell</span><span class="val good">3/24 vs ZIM</span></div>
      <div class="mini-stat-row"><span class="lbl">Powerplay Wkts</span><span class="val">3</span></div>
      <div class="mini-stat-row"><span class="lbl">Middle Wkts</span><span class="val">1</span></div>
      <div class="mini-stat-row"><span class="lbl">Death Wkts</span><span class="val good">5</span></div>
      <div class="mini-stat-row"><span class="lbl">Dot Balls</span><span class="val good">71</span></div>
    </div>
  </div>
</div>"""
    html+=f"""<div class="section">
  <div class="section-title">📊 Bowling Charts</div>
  <div class="grid-2">
    {chart_card("Wickets Per Match","chartWkts","280px")}
    {chart_card("Economy Per Match","chartEcon","280px")}
  </div>
  <div class="grid-2" style="margin-top:20px;">
    {chart_card("Wickets by Phase","chartPhaseWkts","280px")}
    {chart_card("Dot Ball Distribution","chartDotBound","280px")}
  </div>
</div>"""
    html+=page_foot("Arshdeep Singh")
    html+=f"""
<script>
{CHART_COMMON_JS}
const labels={labels};const wktsData={wkts_data};const econData={econ_data};
new Chart(document.getElementById('chartWkts'),{{type:'bar',data:{{labels,datasets:[{{label:'Wickets',data:wktsData,backgroundColor:wktsData.map(w=>w>=3?'#fbbf24':w>=2?'#22c55e':w===1?'#3b82f6':'#334155'),borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:4}}}}}}}});
new Chart(document.getElementById('chartEcon'),{{type:'line',data:{{labels:['USA','NAM','NED','SA','ZIM','WI','ENG','NZ(F)'],datasets:[{{label:'Economy',data:[4.5,12.0,7.33,7.0,6.0,10.75,12.75,8.0],borderColor:'#22c55e',backgroundColor:'rgba(34,197,94,0.1)',borderWidth:2.5,pointRadius:5,pointBackgroundColor:'#22c55e',tension:0.3}},{{label:'Ref(8.0)',data:Array(8).fill(8.0),borderColor:'#ef4444',borderWidth:1,borderDash:[4,4],pointRadius:0,datalabels:{{display:false}}}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'#94a3b8'}}}},datalabels:{{display:false}}}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,min:3,max:15}}}}}}}});
new Chart(document.getElementById('chartPhaseWkts'),{{type:'bar',data:{{labels:['Powerplay','Middle','Death'],datasets:[{{label:'Wickets',data:[3,1,5],backgroundColor:['#3b82f6','#8b5cf6','#ef4444'],borderRadius:6}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{display:false}},...barDL()}},scales:{{x:{{grid:GRID,ticks:TICK}},y:{{grid:GRID,ticks:TICK,beginAtZero:true,max:7}}}}}}}});
new Chart(document.getElementById('chartDotBound'),{{type:'doughnut',data:{{labels:['Dot Balls (71)','Boundaries Conceded','Other'],datasets:[{{data:[71,25,84],backgroundColor:['#22c55e','#ef4444','#3b82f6'],borderWidth:2,borderColor:'#1e293b'}}]}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{color:'#94a3b8',font:FONT}}}},...doughnutDL()}}}}}});
</script></body></html>"""
    return html


# ========== WRITE ALL FILES ==========
PLAYERS = [
    ("samson_analysis.html", generate_samson),
    ("kishan_analysis.html", generate_kishan),
    ("yadav_analysis.html", generate_yadav),
    ("dube_analysis.html", generate_dube),
    ("pandya_analysis.html", generate_pandya),
    ("tilak_analysis.html", generate_tilak),
    ("abhishek_analysis.html", generate_abhishek),
    ("bumrah_analysis.html", generate_bumrah),
    ("varun_analysis.html", generate_varun),
    ("patel_analysis.html", generate_patel),
    ("arshdeep_analysis.html", generate_arshdeep),
]

if __name__ == "__main__":
    for filename, generator in PLAYERS:
        path = os.path.join(BASE_DIR, filename)
        print(f"Generating {filename}...")
        html = generator()
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        size_kb = os.path.getsize(path) / 1024
        print(f"  Written: {path} ({size_kb:.1f} KB)")
    print(f"\nAll {len(PLAYERS)} player files generated successfully!")
