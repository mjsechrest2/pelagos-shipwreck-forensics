#!/usr/bin/env python3
"""
Builds the Pelagos v4 Interactive Command Center HTML from pelagos_v4_results.json.
Features:
  - Multi-Era WW1 (1914-1918) + WW2 (1939-1945) global Sinkhorn attributions
  - Red-Team Discovery Readiness Grades (A+, A, B, C, FLAGGED) + Strengths & Risk Flags
  - Automated Multibeam Sonar CV structural state (intact_hull / broken_in_two / debris_field)
  - U-Boat Patrol Kinematics links & 1914-1945 IGRF Magnetic Shift Vectors
"""
import json
from pathlib import Path

V4_PATH = Path("shipwreck_engine/data/pelagos_v4_results.json")
V2_PATH = Path("shipwreck_engine/data/pelagos_v2_results.json")
OUT_HTML = Path("artifacts/file_generation/ttl=63d/output/pelagos_command_center.html")

def main():
    v4 = json.loads(V4_PATH.read_text())
    v2 = json.loads(V2_PATH.read_text())

    payload = {
        "stats": {
            "total_losses": v4["total_losses_ingested"],
            "ww1_count": v4["ww1_count"],
            "ww2_count": v4["ww2_count"],
            "patrols_bridged": v4["patrols_bridged"],
            "total_assignments": v4["total_assignments"],
            "grade_counts": v4["grade_counts"],
            "a_plus": v4["grade_counts"].get("A+", 0),
            "a_grade": v4["grade_counts"].get("A", 0),
        },
        "unidentified": v2["unidentified_points"],
        "assignments": v4["assignments"],
    }
    payload_json = json.dumps(payload)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>PELAGOS v4 — Autonomous Multi-Era Shipwreck Discovery Suite</title>
<style>
  :root {{
    --bg: #070D19; --panel: #0E1729; --panel2: #13203A; --border: #1E2E4D;
    --text: #E2E8F0; --muted: #94A3B8; --cyan: #38BDF8; --amber: #F59E0B;
    --gold: #FDE047; --green: #10B981; --red: #F43F5E; --purple: #A78BFA;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden;
  }}
  header {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 18px; background: var(--panel); border-bottom: 1px solid var(--border);
  }}
  .brand {{ display: flex; align-items: center; gap: 10px; }}
  .brand h1 {{ margin: 0; font-size: 16px; letter-spacing: 1.5px; color: var(--cyan); }}
  .brand span {{ font-size: 11.5px; color: var(--muted); }}
  .kpis {{ display: flex; gap: 18px; }}
  .kpi {{ text-align: right; }}
  .kpi .val {{ font-size: 15px; font-weight: 700; color: #F8FAFC; }}
  .kpi .lbl {{ font-size: 9.5px; text-transform: uppercase; color: var(--muted); letter-spacing: 0.6px; }}
  .main {{
    flex: 1; display: grid; grid-template-columns: 1.32fr 1fr; gap: 12px; padding: 12px; overflow: hidden;
  }}
  .left-col, .right-col {{ display: flex; flex-direction: column; gap: 12px; min-height: 0; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .card-hdr {{
    padding: 8px 14px; background: var(--panel2); border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; font-size: 12px; font-weight: 600;
  }}
  .map-wrap {{ flex: 1; position: relative; background: #091224; min-height: 290px; }}
  canvas#mapCanvas {{ width: 100%; height: 100%; display: block; cursor: crosshair; }}
  .map-controls {{ position: absolute; top: 10px; left: 10px; display: flex; gap: 6px; flex-wrap: wrap; }}
  .chip {{
    background: rgba(14, 23, 41, 0.9); border: 1px solid var(--border); color: var(--text);
    padding: 5px 9px; border-radius: 6px; font-size: 11px; cursor: pointer; user-select: none;
  }}
  .chip.active {{ border-color: var(--cyan); color: var(--cyan); background: rgba(56, 189, 248, 0.14); }}
  .legend {{
    position: absolute; bottom: 10px; left: 10px; background: rgba(7, 13, 25, 0.88);
    border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 10.5px;
    display: flex; flex-direction: column; gap: 4px; pointer-events: none;
  }}
  .leg-row {{ display: flex; align-items: center; gap: 7px; color: var(--muted); }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
  .filters {{
    padding: 8px 12px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center;
    border-bottom: 1px solid var(--border); background: #0B1424;
  }}
  input[type="text"], select {{
    background: var(--bg); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 8px; font-size: 12px; outline: none;
  }}
  .table-wrap {{ flex: 1; overflow-y: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th {{
    position: sticky; top: 0; background: var(--panel2); color: var(--muted); text-align: left;
    padding: 7px 8px; font-size: 10px; text-transform: uppercase; letter-spacing: 0.4px;
    border-bottom: 1px solid var(--border);
  }}
  td {{ padding: 6.5px 8px; border-bottom: 1px solid #15223B; }}
  tr:hover {{ background: rgba(56, 189, 248, 0.08); cursor: pointer; }}
  tr.selected {{ background: rgba(56, 189, 248, 0.18); }}
  .g-badge {{ display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: 800; min-width: 28px; text-align: center; }}
  .g-Ap {{ background: rgba(16, 185, 129, 0.25); color: #34D399; border: 1px solid #10B981; }}
  .g-A  {{ background: rgba(56, 189, 248, 0.22); color: #38BDF8; border: 1px solid #38BDF8; }}
  .g-B  {{ background: rgba(245, 158, 11, 0.2); color: #FBBF24; border: 1px solid #F59E0B; }}
  .g-C  {{ background: rgba(148, 163, 184, 0.18); color: #CBD5E1; border: 1px solid #475569; }}
  .g-F  {{ background: rgba(244, 63, 94, 0.2); color: #FB7185; border: 1px solid #F43F5E; }}
  .era-tag {{ font-size: 9px; font-weight: 700; padding: 1px 4px; border-radius: 3px; background: #1E293B; color: #94A3B8; margin-left: 4px; }}
  .era-ww2 {{ background: rgba(167, 139, 250, 0.22); color: #C4B5FD; }}
  .inspector {{ padding: 12px 14px; overflow-y: auto; flex: 1; }}
  .insp-title {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
  .insp-title h2 {{ margin: 0; font-size: 17px; color: var(--gold); }}
  .insp-sub {{ font-size: 11.5px; color: var(--muted); margin-bottom: 10px; line-height: 1.45; }}
  .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 7px; margin-bottom: 10px; }}
  .m-box {{ background: var(--bg); border: 1px solid var(--border); border-radius: 7px; padding: 7px 9px; }}
  .m-box .ml {{ font-size: 9.5px; color: var(--muted); text-transform: uppercase; }}
  .m-box .mv {{ font-size: 13px; font-weight: 700; margin-top: 2px; color: #F8FAFC; }}
  .audit-box {{ background: #0A1324; border: 1px solid var(--border); border-radius: 7px; padding: 8px 10px; font-size: 11.5px; margin-bottom: 10px; }}
  .audit-ok {{ color: #34D399; margin: 2px 0; }}
  .audit-warn {{ color: #FB7185; margin: 2px 0; }}
  .links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .btn {{
    display: inline-block; text-decoration: none; font-size: 11.5px; font-weight: 600;
    padding: 6px 10px; border-radius: 6px; border: 1px solid var(--cyan); color: var(--cyan);
    background: rgba(56, 189, 248, 0.1);
  }}
  .btn:hover {{ background: rgba(56, 189, 248, 0.22); }}
  .btn-sec {{ border-color: var(--border); color: var(--text); background: var(--panel2); }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>PELAGOS v4</h1>
    <span>WW1 + WW2 Multi-Era · U-Boat Patrol Kinematics · Multibeam Sonar CV · Adversarial Red-Team Auditor</span>
  </div>
  <div class="kpis" id="kpis"></div>
</header>

<div class="main">
  <div class="left-col">
    <div class="card" style="flex: 1.25;">
      <div class="card-hdr">
        <span>Tactical Multi-Era Attribution Chart (Click wreck · Scroll zoom · Drag pan)</span>
        <span id="coordReadout" style="color: var(--muted); font-weight: 400;">—</span>
      </div>
      <div class="map-wrap">
        <canvas id="mapCanvas"></canvas>
        <div class="map-controls">
          <div class="chip active" id="togUnid">Unidentified Wrecks (395)</div>
          <div class="chip active" id="togVectors">Magnetic Shift Vectors</div>
          <div class="chip" id="togReset">Reset View</div>
        </div>
        <div class="legend">
          <div class="leg-row"><span class="dot" style="background:#34D399; border:1px solid #000"></span> Red-Team Grade A+ (8 targets)</div>
          <div class="leg-row"><span class="dot" style="background:#38BDF8"></span> Red-Team Grade A (7 targets)</div>
          <div class="leg-row"><span class="dot" style="background:#F59E0B"></span> Grade B / Magnetic Gain</div>
          <div class="leg-row"><span class="dot" style="background:#FB7185"></span> Flagged by Red-Team Skeptic</div>
          <div class="leg-row"><span style="color:#EF4444;font-weight:700">✕</span> Naive True &rarr; <span style="color:#22D3EE">IGRF Magnetic Vector</span></div>
        </div>
      </div>
    </div>

    <div class="card" style="flex: 1.1;">
      <div class="card-hdr">
        <span>Forensic &amp; Red-Team Skeptic Inspector</span>
        <span id="inspId" style="color: var(--cyan); font-weight: 600;">Select a target</span>
      </div>
      <div class="inspector" id="inspector"></div>
    </div>
  </div>

  <div class="right-col">
    <div class="card" style="flex: 1;">
      <div class="card-hdr">
        <span>Red-Team Audited Queue (<span id="rowCount">0</span> targets)</span>
        <span style="color: var(--green); font-size: 11px;">35 U-Boat Patrols Bridged · 508 Multi-Era Losses</span>
      </div>
      <div class="filters">
        <input type="text" id="searchBox" placeholder="Search ship, U-boat, wreck ID, WW2..." style="flex:1; min-width:140px;" />
        <select id="filterMode">
          <option value="all">All Audited (175)</option>
          <option value="top_grades">Grade A+ &amp; A Only (15)</option>
          <option value="ww2">WW2 Targets Only</option>
          <option value="mag_bf">Magnetic Evidence (log BF &ge; 1.5)</option>
          <option value="cv_inspected">Sonar CV Inspected (Top 25)</option>
        </select>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Grade</th>
              <th>Vessel (Date)</th>
              <th>Hist / Sonar</th>
              <th>Mag Gain</th>
              <th>Global P</th>
            </tr>
          </thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<script>
const DATA = {payload_json};
const s = DATA.stats;
document.getElementById('kpis').innerHTML = `
  <div class="kpi"><div class="val" style="color:#34D399">${{s.a_plus}}</div><div class="lbl">Grade A+</div></div>
  <div class="kpi"><div class="val" style="color:#38BDF8">${{s.a_grade}}</div><div class="lbl">Grade A</div></div>
  <div class="kpi"><div class="val" style="color:#C4B5FD">${{s.ww1_count}}+${{s.ww2_count}}</div><div class="lbl">WW1+WW2 Losses</div></div>
  <div class="kpi"><div class="val" style="color:#F59E0B">${{s.patrols_bridged}}</div><div class="lbl">Patrols Bridged</div></div>
`;

const IRELAND = [
  [-10.4,51.7],[-10.2,51.5],[-9.9,51.45],[-9.5,51.55],[-8.5,51.65],[-7.6,52.0],
  [-6.9,52.15],[-6.3,52.2],[-6.1,52.8],[-6.0,53.35],[-6.1,53.9],[-6.2,54.1],
  [-5.5,54.45],[-5.5,54.7],[-6.0,55.2],[-6.6,55.2],[-7.3,55.35],[-8.3,55.1],
  [-8.8,54.4],[-10.0,54.2],[-10.1,53.4],[-9.6,52.6],[-9.9,52.1],[-10.4,51.7]
];

let showUnid = true, showVectors = true;
let selected = DATA.assignments[0];
let view = {{ minLon: -12.3, maxLon: -4.9, minLat: 50.1, maxLat: 56.3 }};
const DEFAULT_VIEW = {{ ...view }};

const canvas = document.getElementById('mapCanvas');
const ctx = canvas.getContext('2d');

function resizeCanvas() {{
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * devicePixelRatio; canvas.height = rect.height * devicePixelRatio;
  ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
  drawMap();
}}
window.addEventListener('resize', resizeCanvas);

function project(lat, lon) {{
  const w = canvas.width / devicePixelRatio, h = canvas.height / devicePixelRatio;
  return [(lon - view.minLon) / (view.maxLon - view.minLon) * w, (1 - (lat - view.minLat) / (view.maxLat - view.minLat)) * h];
}}
function unproject(x, y) {{
  const w = canvas.width / devicePixelRatio, h = canvas.height / devicePixelRatio;
  return [view.minLat + (1 - y / h) * (view.maxLat - view.minLat), view.minLon + (x / w) * (view.maxLon - view.minLon)];
}}

function gradeClass(g) {{
  if (g === 'A+') return 'g-Ap';
  if (g === 'A') return 'g-A';
  if (g === 'B') return 'g-B';
  if (g === 'C') return 'g-C';
  return 'g-F';
}}

function drawMap() {{
  const w = canvas.width / devicePixelRatio, h = canvas.height / devicePixelRatio;
  ctx.clearRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(30, 46, 77, 0.55)'; ctx.lineWidth = 1;
  for (let lon = -12; lon <= -5; lon++) {{ const [x] = project(53, lon); ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }}
  for (let lat = 50; lat <= 56; lat++) {{ const [, y] = project(lat, -8); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }}

  ctx.beginPath();
  IRELAND.forEach(([lon, lat], i) => {{ const [x, y] = project(lat, lon); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }});
  ctx.closePath(); ctx.fillStyle = '#16243E'; ctx.fill(); ctx.strokeStyle = '#3B5278'; ctx.lineWidth = 1.4; ctx.stroke();

  if (showUnid) {{
    ctx.fillStyle = 'rgba(148, 163, 184, 0.25)';
    for (const u of DATA.unidentified) {{ const [x, y] = project(u.lat, u.lon); ctx.beginPath(); ctx.arc(x, y, 2.2, 0, Math.PI * 2); ctx.fill(); }}
  }}

  const filtered = getFiltered();
  for (const a of filtered) {{
    const [wx, wy] = project(a.wreck_lat, a.wreck_lon);
    const isSel = selected && selected.wreck_id === a.wreck_id && selected.ship_name === a.ship_name;
    const isTop = a.red_team_grade === 'A+' || a.red_team_grade === 'A';

    if (showVectors && a.proj_true && a.proj_mag && (isSel || a.red_team_grade === 'A+')) {{
      const [tx, ty] = project(a.proj_true[0], a.proj_true[1]);
      const [mx, my] = project(a.proj_mag[0], a.proj_mag[1]);
      ctx.strokeStyle = isSel ? '#22D3EE' : 'rgba(34, 211, 238, 0.5)'; ctx.lineWidth = isSel ? 2.4 : 1.3;
      ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(mx, my); ctx.stroke();
      ctx.save(); ctx.setLineDash([4, 3]); ctx.strokeStyle = isSel ? '#C084FC' : 'rgba(167, 139, 250, 0.45)';
      ctx.beginPath(); ctx.moveTo(mx, my); ctx.lineTo(wx, wy); ctx.stroke(); ctx.restore();
      ctx.strokeStyle = '#EF4444'; ctx.lineWidth = isSel ? 2 : 1.2;
      ctx.beginPath(); ctx.moveTo(tx-4, ty-4); ctx.lineTo(tx+4, ty+4); ctx.moveTo(tx+4, ty-4); ctx.lineTo(tx-4, ty+4); ctx.stroke();
    }}

    let col = '#64748B', r = 3.2;
    if (a.red_team_grade === 'A+') {{ col = '#34D399'; r = 6.2; }}
    else if (a.red_team_grade === 'A') {{ col = '#38BDF8'; r = 5.4; }}
    else if (a.red_team_grade === 'B') {{ col = '#F59E0B'; r = 4.0; }}
    else if (a.red_team_grade === 'FLAGGED') {{ col = '#FB7185'; r = 3.5; }}
    if (isSel) r = 8.2;

    ctx.beginPath(); ctx.arc(wx, wy, r, 0, Math.PI * 2); ctx.fillStyle = col; ctx.fill();
    ctx.strokeStyle = isSel ? '#FFFFFF' : '#070D19'; ctx.lineWidth = isSel ? 2.2 : 0.8; ctx.stroke();

    if (isSel || a.red_team_grade === 'A+') {{
      ctx.font = (isSel ? 'bold 11px' : '9.5px') + ' sans-serif';
      ctx.fillStyle = isSel ? '#FFFFFF' : '#E2E8F0';
      ctx.fillText(a.ship_name, wx + 9, wy + 3);
    }}
  }}
}}

let dragging = false, lastX = 0, lastY = 0;
canvas.addEventListener('mousedown', e => {{ dragging = true; lastX = e.offsetX; lastY = e.offsetY; }});
window.addEventListener('mouseup', () => dragging = false);
canvas.addEventListener('mousemove', e => {{
  const [lat, lon] = unproject(e.offsetX, e.offsetY);
  document.getElementById('coordReadout').textContent = `${{lat.toFixed(3)}}°N, ${{Math.abs(lon).toFixed(3)}}°W`;
  if (!dragging) return;
  const dx = e.offsetX - lastX, dy = e.offsetY - lastY; lastX = e.offsetX; lastY = e.offsetY;
  const w = canvas.width / devicePixelRatio, h = canvas.height / devicePixelRatio;
  const dLon = -(dx / w) * (view.maxLon - view.minLon), dLat = (dy / h) * (view.maxLat - view.minLat);
  view.minLon += dLon; view.maxLon += dLon; view.minLat += dLat; view.maxLat += dLat; drawMap();
}});
canvas.addEventListener('wheel', e => {{
  e.preventDefault(); const f = e.deltaY > 0 ? 1.15 : 0.87;
  const [lat, lon] = unproject(e.offsetX, e.offsetY);
  view.minLon = lon - (lon - view.minLon) * f; view.maxLon = lon + (view.maxLon - lon) * f;
  view.minLat = lat - (lat - view.minLat) * f; view.maxLat = lat + (view.maxLat - lat) * f; drawMap();
}}, {{ passive: false }});
canvas.addEventListener('click', e => {{
  let best = null, bestD = 16;
  for (const a of getFiltered()) {{ const [wx, wy] = project(a.wreck_lat, a.wreck_lon); const d = Math.hypot(wx - e.offsetX, wy - e.offsetY); if (d < bestD) {{ bestD = d; best = a; }} }}
  if (best) selectTarget(best);
}});

document.getElementById('togUnid').onclick = function() {{ showUnid = !showUnid; this.classList.toggle('active', showUnid); drawMap(); }};
document.getElementById('togVectors').onclick = function() {{ showVectors = !showVectors; this.classList.toggle('active', showVectors); drawMap(); }};
document.getElementById('togReset').onclick = function() {{ view = {{ ...DEFAULT_VIEW }}; drawMap(); }};

function getFiltered() {{
  const q = document.getElementById('searchBox').value.trim().toLowerCase();
  const fm = document.getElementById('filterMode').value;
  return DATA.assignments.filter(a => {{
    if (fm === 'top_grades' && !(a.red_team_grade === 'A+' || a.red_team_grade === 'A')) return false;
    if (fm === 'ww2' && a.era !== 'WW2') return false;
    if (fm === 'mag_bf' && (a.log_bf_mag_true || 0) < 1.5) return false;
    if (fm === 'cv_inspected' && a.cv_status !== 'ok') return false;
    if (q && !`${{a.ship_name}} ${{a.wreck_id}} ${{a.era}} ${{a.landmark || ''}} ${{a.attacker || ''}} ${{a.date}}`.toLowerCase().includes(q)) return false;
    return true;
  }});
}}

function renderTable() {{
  const list = getFiltered();
  document.getElementById('rowCount').textContent = list.length;
  const tbody = document.getElementById('tbody');
  tbody.innerHTML = list.map((a, idx) => {{
    const isSel = selected && selected.wreck_id === a.wreck_id && selected.ship_name === a.ship_name;
    const gainTxt = a.mag_gain_nm ? (a.mag_gain_nm > 0 ? `+${{a.mag_gain_nm.toFixed(1)}} nm` : `${{a.mag_gain_nm.toFixed(1)}} nm`) : '—';
    const gainCol = a.mag_gain_nm >= 2 ? 'color:#34D399;font-weight:600' : 'color:#94A3B8';
    return `<tr class="${{isSel ? 'selected' : ''}}" data-idx="${{idx}}">
      <td><span class="g-badge ${{gradeClass(a.red_team_grade)}}">${{a.red_team_grade}}</span></td>
      <td><strong>${{a.ship_name}}</strong><span class="era-tag ${{a.era === 'WW2' ? 'era-ww2' : ''}}">${{a.era}}</span><br><span style="color:#64748B;font-size:10.5px">${{a.date}} · ${{a.attacker || a.cause}} ${{a.cv_state ? '· '+a.cv_state.replace('_',' ') : ''}}</span></td>
      <td>${{a.exact_length_m ? a.exact_length_m.toFixed(0) : '?'}} / ${{a.wreck_len_m ? a.wreck_len_m.toFixed(0) : '?'}}m</td>
      <td style="${{gainCol}}">${{gainTxt}}</td>
      <td><strong>${{(100 * a.global_posterior).toFixed(1)}}%</strong></td>
    </tr>`;
  }}).join('');
  tbody.querySelectorAll('tr').forEach((tr, i) => tr.onclick = () => selectTarget(list[i]));
  drawMap();
}}

function selectTarget(a) {{
  selected = a;
  document.getElementById('inspId').textContent = `${{a.wreck_id}} · Survey ${{a.survey_id || 'N/A'}}`;
  const distLine = a.d_mag_nm !== null ? `${{a.d_mag_nm}} nm (Mag) vs ${{a.d_true_nm}} nm (True)` : `${{a.d_coord_nm}} nm (Coord)`;
  const strengthsHtml = (a.red_team_strengths || []).map(s => `<div class="audit-ok">✓ ${{s}}</div>`).join('');
  const flagsHtml = (a.red_team_flags || []).map(f => `<div class="audit-warn">⚠ ${{f}}</div>`).join('');

  let linksHtml = '';
  if (a.url_image) linksHtml += `<a class="btn" href="${{a.url_image}}" target="_blank" rel="noopener">INFOMAR Multibeam Sonar</a>`;
  if (a.url_pdf) linksHtml += `<a class="btn btn-sec" href="${{a.url_pdf}}" target="_blank" rel="noopener">INFOMAR PDF Sheet</a>`;
  if (a.uboat_url) linksHtml += `<a class="btn btn-sec" href="${{a.uboat_url}}" target="_blank" rel="noopener">Uboat.net Record</a>`;

  document.getElementById('inspector').innerHTML = `
    <div class="insp-title">
      <h2>${{a.ship_name}} <span class="g-badge ${{gradeClass(a.red_team_grade)}}">${{a.red_team_grade}}</span></h2>
      <span style="color:#34D399;font-weight:700;font-size:13.5px">Global P: ${{(100*a.global_posterior).toFixed(1)}}%</span>
    </div>
    <div class="insp-sub">
      <strong>${{a.era}}</strong> · Sunk ${{a.date}} · <strong>Attacker:</strong> ${{a.attacker || 'N/A'}} (${{a.cause}}) · <strong>Specs:</strong> ${{a.spec_source || a.vessel_type}}<br>
      ${{a.description}}
    </div>
    <div class="audit-box">
      <div style="font-weight:700;margin-bottom:3px;color:#E2E8F0">Adversarial Red-Team Audit (Runner-up margin: +${{a.runner_up_margin_ll}} LL · Nearby 6nm losses: ${{a.nearby_losses_6nm}})</div>
      ${{strengthsHtml || ''}}
      ${{flagsHtml || '<div class="audit-ok">✓ Zero Red-Team risk flags triggered</div>'}}
    </div>
    <div class="metrics">
      <div class="m-box"><div class="ml">IGRF Declination</div><div class="mv" style="color:#38BDF8">${{a.declination_deg}}°</div></div>
      <div class="m-box"><div class="ml">Spatial Fit</div><div class="mv">${{distLine}}</div></div>
      <div class="m-box"><div class="ml">Sonar CV Structure</div><div class="mv">${{a.cv_state ? a.cv_state.replace(/_/g,' ') + ' (' + a.cv_fragments + ' frag)' : 'Not yet scanned'}}</div></div>
      <div class="m-box"><div class="ml">Hull Length Fit</div><div class="mv">${{a.exact_length_m ?? '?'}}m vs ${{a.wreck_len_m ?? '?'}}m</div></div>
      <div class="m-box"><div class="ml">Wreck Coords</div><div class="mv">${{a.wreck_lat.toFixed(4)}}°N, ${{Math.abs(a.wreck_lon).toFixed(4)}}°W</div></div>
      <div class="m-box"><div class="ml">Depth / Width</div><div class="mv">${{a.wreck_depth_m ? a.wreck_depth_m.toFixed(1)+' m' : '—'}} · W: ${{a.wreck_wid_m ?? '—'}} m</div></div>
    </div>
    <div class="links">${{linksHtml}}</div>
  `;
  renderTable();
}}

document.getElementById('searchBox').oninput = renderTable;
document.getElementById('filterMode').onchange = renderTable;
resizeCanvas();
selectTarget(selected);
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html)
    print(f"Built Pelagos v4 Command Center: {OUT_HTML} ({len(html):,} bytes)")

if __name__ == "__main__":
    main()
