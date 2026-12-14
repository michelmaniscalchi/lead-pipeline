"""
Lead Pipeline — huvudskript
Kör: python main.py
Öppnar sedan dashboard.html i webbläsaren.
"""

import webbrowser
import os
from datetime import datetime
from leadfeeder_client import get_visits
from mock_data import get_dynamics_existing_companies
from scorer import score_company
from config import OUTPUT_FILE, SCORE_CREATE_LEAD, SCORE_WATCH

# ── 1. Hämta data ────────────────────────────────────────────
print("⏳ Hämtar besöksdata från Leadfeeder...")
try:
    visits = get_visits(days_back=7)
except Exception as e:
    print(f"❌ Kunde inte hämta Leadfeeder-data: {e}")
    print("   → Använder mock-data istället")
    from mock_data import get_leadfeeder_visits
    visits = get_leadfeeder_visits()

print("⏳ Kontrollerar befintliga bolag i Dynamics 365...")
existing = {c["org_number"]: c for c in get_dynamics_existing_companies()}

# ── 2. Poängsätt ─────────────────────────────────────────────
print("📊 Poängsätter bolag...")
scored = []
for company in visits:
    crm_match = existing.get(company["org_number"])
    result = score_company(company, crm_match)
    scored.append(result)

scored.sort(key=lambda x: x["score"], reverse=True)

creates = [c for c in scored if c["status"] == "create"]
watches  = [c for c in scored if c["status"] == "watch"]
skips    = [c for c in scored if c["status"] == "skip"]

print(f"✅ Skapa lead: {len(creates)} bolag")
print(f"👁  Bevaka:    {len(watches)} bolag")
print(f"⏭  Skippa:    {len(skips)} bolag")

# ── 3. (Placeholder) AI-berikning ────────────────────────────
# TODO: Anropa Claude API för att skriva en personlig leadtext
# TODO: Slå upp Allabolag för ytterligare bolagsdata
# TODO: Skapa lead i Dynamics 365 via API

# ── 4. Bygg dashboard ────────────────────────────────────────
def status_badge(s, score):
    if s == "create":
        return f'<span class="badge green">Skapa lead · {score}p</span>'
    elif s == "watch":
        return f'<span class="badge yellow">Bevaka · {score}p</span>'
    else:
        return f'<span class="badge gray">Skippa · {score}p</span>'

def score_bar(score):
    pct = max(0, min(score, 100))
    color = "#16a34a" if score >= SCORE_CREATE_LEAD else "#f59e0b" if score >= SCORE_WATCH else "#94a3b8"
    return f'<div class="bar-track"><div class="bar-fill" style="width:{pct}%;background:{color}"></div></div>'

def visit_row(v):
    pages = " · ".join(v["pages"])
    date  = v["date"][:10]
    dur   = f"{v['duration_seconds']//60}m {v['duration_seconds']%60}s"
    return f'<tr><td>{date}</td><td>{pages}</td><td>{dur}</td><td>{v["source"]}</td></tr>'

def company_card(c):
    visits_html = "\n".join(visit_row(v) for v in c["visits"])
    reasons_html = "".join(f"<li>{r}</li>" for r in c["reasons"])
    hi_pages = ", ".join(c["high_intent_pages"]) or "—"
    crm_note = ""
    if c.get("crm_status"):
        crm_note = f'<p class="crm-note">⚠️ Finns i CRM som <strong>{c["crm_status"]}</strong> hos {c.get("crm_owner","")}</p>'

    btn = ""
    if c["status"] == "create":
        btn = '<button class="btn-create" onclick="createLead(this)">➕ Skapa lead i Dynamics</button>'

    return f"""
    <div class="card status-{c['status']}">
      <div class="card-header">
        <div>
          <h2>{c['company_name']}</h2>
          <p class="meta">{c.get('industry','—')} · {c.get('employees','?')} anst. · Org.nr {c['org_number']}</p>
        </div>
        <div class="score-col">
          {status_badge(c['status'], c['score'])}
          {score_bar(c['score'])}
        </div>
      </div>
      {crm_note}
      <div class="stats-row">
        <div class="stat"><span>Besök totalt</span><strong>{c['total_visits']}</strong></div>
        <div class="stat"><span>Senast</span><strong>{c['latest_visit']}</strong></div>
        <div class="stat"><span>Tid på sajten</span><strong>{c.get('total_duration_min','?')} min</strong></div>
        <div class="stat"><span>Högt-intentionssidor</span><strong>{hi_pages}</strong></div>
      </div>
      <details>
        <summary>Besökshistorik</summary>
        <table><thead><tr><th>Datum</th><th>Sidor</th><th>Tid</th><th>Källa</th></tr></thead>
        <tbody>{visits_html}</tbody></table>
      </details>
      <details>
        <summary>Scoring-motivering</summary>
        <ul class="reasons">{reasons_html}</ul>
      </details>
      {btn}
    </div>"""

cards_create = "\n".join(company_card(c) for c in creates)
cards_watch  = "\n".join(company_card(c) for c in watches)
cards_skip   = "\n".join(company_card(c) for c in skips)

html = f"""<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Lead Pipeline Dashboard</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f1f5f9;color:#1e293b;padding:2rem 1rem}}
.container{{max-width:900px;margin:0 auto}}
h1{{font-size:1.6rem;font-weight:700;margin-bottom:.25rem}}
.run-info{{color:#64748b;font-size:.875rem;margin-bottom:2rem}}
.section-title{{font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#64748b;margin:1.5rem 0 .75rem}}
.card{{background:#fff;border-radius:12px;padding:1.25rem 1.5rem;margin-bottom:1rem;box-shadow:0 1px 4px rgba(0,0,0,.08);border-left:4px solid #e2e8f0}}
.card.status-create{{border-left-color:#16a34a}}
.card.status-watch{{border-left-color:#f59e0b}}
.card.status-skip{{border-left-color:#cbd5e1;opacity:.75}}
.card-header{{display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;margin-bottom:.75rem}}
.card-header h2{{font-size:1.05rem;font-weight:700}}
.meta{{font-size:.8rem;color:#64748b;margin-top:.2rem}}
.score-col{{text-align:right;flex-shrink:0}}
.badge{{display:inline-block;padding:.2rem .65rem;border-radius:99px;font-size:.75rem;font-weight:700}}
.badge.green{{background:#dcfce7;color:#15803d}}
.badge.yellow{{background:#fef9c3;color:#a16207}}
.badge.gray{{background:#f1f5f9;color:#64748b}}
.bar-track{{width:120px;height:6px;background:#e2e8f0;border-radius:99px;margin-top:.4rem;margin-left:auto}}
.bar-fill{{height:100%;border-radius:99px;transition:width .4s}}
.stats-row{{display:flex;gap:1rem;flex-wrap:wrap;margin:.75rem 0}}
.stat{{background:#f8fafc;border-radius:8px;padding:.4rem .75rem;font-size:.8rem}}
.stat span{{display:block;color:#64748b;margin-bottom:.1rem}}
.stat strong{{font-size:.95rem}}
details{{margin:.5rem 0}}
summary{{cursor:pointer;font-size:.85rem;color:#475569;padding:.3rem 0}}
table{{width:100%;border-collapse:collapse;font-size:.8rem;margin-top:.5rem}}
th{{text-align:left;color:#94a3b8;font-weight:600;padding:.3rem .5rem;border-bottom:1px solid #e2e8f0}}
td{{padding:.35rem .5rem;border-bottom:1px solid #f1f5f9}}
.reasons{{padding:.5rem 0 .25rem 1.25rem;font-size:.82rem;color:#475569;line-height:1.8}}
.crm-note{{background:#fef9c3;border:1px solid #fde68a;border-radius:6px;padding:.4rem .75rem;font-size:.82rem;margin:.5rem 0}}
.btn-create{{margin-top:.75rem;background:#1d4ed8;color:#fff;border:none;padding:.45rem 1rem;border-radius:8px;cursor:pointer;font-size:.85rem;font-weight:600}}
.btn-create:hover{{background:#1e40af}}
.btn-create.done{{background:#16a34a;cursor:default}}
.summary-bar{{display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:2rem}}
.sum-box{{background:#fff;border-radius:10px;padding:1rem 1.25rem;box-shadow:0 1px 4px rgba(0,0,0,.08);text-align:center;min-width:120px}}
.sum-box .num{{font-size:1.8rem;font-weight:800}}
.sum-box .lbl{{font-size:.75rem;color:#64748b;margin-top:.2rem}}
.green-num{{color:#16a34a}}.yellow-num{{color:#d97706}}.gray-num{{color:#94a3b8}}
</style>
</head>
<body>
<div class="container">
  <h1>Lead Pipeline Dashboard</h1>
  <p class="run-info">Kördes {datetime.now().strftime('%Y-%m-%d %H:%M')} · {len(scored)} bolag analyserade</p>

  <div class="summary-bar">
    <div class="sum-box"><div class="num green-num">{len(creates)}</div><div class="lbl">Skapa lead</div></div>
    <div class="sum-box"><div class="num yellow-num">{len(watches)}</div><div class="lbl">Bevaka</div></div>
    <div class="sum-box"><div class="num gray-num">{len(skips)}</div><div class="lbl">Skippa</div></div>
  </div>

  <p class="section-title">Skapa lead i Dynamics 365</p>
  {cards_create if cards_create else '<p style="color:#94a3b8;font-size:.875rem">Inga bolag når gränsen idag.</p>'}

  <p class="section-title">Bevaka — återkom om aktiviteten ökar</p>
  {cards_watch if cards_watch else '<p style="color:#94a3b8;font-size:.875rem">Inga bolag i bevakningslistan.</p>'}

  <p class="section-title">Skippa</p>
  {cards_skip if cards_skip else '<p style="color:#94a3b8;font-size:.875rem">Inga bolag.</p>'}
</div>
<script>
function createLead(btn) {{
  btn.textContent = '✅ Lead skapat (simulerat)';
  btn.classList.add('done');
  btn.disabled = true;
  // TODO: anropa Dynamics 365 API här
}}
</script>
</body>
</html>"""

out_path = os.path.join(os.path.dirname(__file__), OUTPUT_FILE)
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n🌐 Dashboard sparad: {out_path}")
webbrowser.open(f"file:///{out_path.replace(os.sep, '/')}")
