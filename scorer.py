"""
Scoring-motor: beräknar lead-poäng och returnerar motivering.
"""

from datetime import datetime, timedelta
from config import TARGET_INDUSTRIES, TARGET_MIN_EMPLOYEES

HIGH_INTENT_PAGES = {"/priser", "/demo", "/kontakt", "/köp", "/boka-demo"}
MEDIUM_INTENT_PAGES = {"/produkter", "/integrationer", "/case-studies", "/funktioner"}


def score_company(company, existing_crm: dict | None) -> dict:
    visits   = company["visits"]
    org_num  = company["org_number"]
    today    = datetime.today()
    score    = 0
    reasons  = []

    # --- CRM-kontroll (avvisa direkt) ---
    if existing_crm:
        status = existing_crm["status"]
        return {
            **company,
            "score": -1,
            "status": "skip",
            "crm_status": status,
            "crm_owner": existing_crm.get("owner", ""),
            "reasons": [f"Redan i CRM som '{status}' ({existing_crm.get('owner', '')})"],
            "high_intent_pages": [],
            "latest_visit": visits[0]["date"][:10] if visits else "—",
            "total_visits": len(visits),
        }

    # --- Besöksanalys ---
    all_pages      = [p for v in visits for p in v["pages"]]
    high_intent    = [p for p in all_pages if p in HIGH_INTENT_PAGES]
    medium_intent  = [p for p in all_pages if p in MEDIUM_INTENT_PAGES]
    total_duration = sum(v["duration_seconds"] for v in visits)
    recent_visits  = [v for v in visits if datetime.fromisoformat(v["date"][:10]) >= today - timedelta(days=14)]
    latest_visit   = max(visits, key=lambda v: v["date"])["date"][:10] if visits else None
    days_since     = (today - datetime.fromisoformat(latest_visit)).days if latest_visit else 999

    # Högt-intentionssidor
    if high_intent:
        pts = min(len(high_intent) * 15, 40)
        score += pts
        reasons.append(f"Besökt köp-/demo-/prissida: {', '.join(set(high_intent))} (+{pts}p)")

    # Mellannivå-sidor
    if medium_intent:
        pts = min(len(set(medium_intent)) * 5, 15)
        score += pts
        reasons.append(f"Besökt produktsidor: {', '.join(set(medium_intent))} (+{pts}p)")

    # Återkommande besök senaste 14 dagarna
    if len(recent_visits) >= 3:
        score += 25
        reasons.append(f"3+ besök senaste 14 dagarna (+25p)")
    elif len(recent_visits) >= 2:
        score += 12
        reasons.append(f"2 besök senaste 14 dagarna (+12p)")

    # Sidor per session
    avg_pages = len(all_pages) / max(len(visits), 1)
    if avg_pages >= 5:
        score += 15
        reasons.append(f"Snitt {avg_pages:.1f} sidor/besök — engagerat (+15p)")
    elif avg_pages >= 3:
        score += 7
        reasons.append(f"Snitt {avg_pages:.1f} sidor/besök (+7p)")

    # Senast besökt
    if days_since == 0:
        score += 20
        reasons.append("Besökte idag — hett just nu (+20p)")
    elif days_since <= 2:
        score += 10
        reasons.append(f"Besökte för {days_since} dag(ar) sedan (+10p)")

    # Tid på sajten totalt
    if total_duration > 600:
        score += 10
        reasons.append(f"Totalt {total_duration//60} min på sajten (+10p)")

    # Bransch-match
    if company.get("industry") in TARGET_INDUSTRIES:
        score += 10
        reasons.append(f"Bransch '{company['industry']}' matchar ICP (+10p)")
    else:
        score -= 5
        reasons.append(f"Bransch '{company.get('industry', 'okänd')}' matchar ej ICP (-5p)")

    # Bolagsstorlek
    employees = company.get("employees", 0)
    if employees < TARGET_MIN_EMPLOYEES:
        score -= 10
        reasons.append(f"Litet bolag ({employees} anst.) — lägre prioritet (-10p)")
    elif employees >= 100:
        score += 5
        reasons.append(f"Stabilt bolag ({employees} anst.) (+5p)")

    # Statusbedömning
    if score >= 40:
        status = "create"
    elif score >= 20:
        status = "watch"
    else:
        status = "skip"

    return {
        **company,
        "score": score,
        "status": status,
        "crm_status": None,
        "crm_owner": None,
        "reasons": reasons,
        "high_intent_pages": list(set(high_intent)),
        "latest_visit": latest_visit or "—",
        "total_visits": len(visits),
        "total_duration_min": round(total_duration / 60, 1),
    }
