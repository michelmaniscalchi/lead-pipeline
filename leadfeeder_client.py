"""
Hämtar besöksdata från Leadfeeder/Dealfront Public API v1.
"""

import requests
from config import LEADFEEDER_API_KEY

BASE_URL = "https://api.leadfeeder.com/v1"

def get_visits(days_back=7):
    headers = {
        "X-Api-Key": LEADFEEDER_API_KEY,
        "Content-Type": "application/json"
    }

    # Verifiera att nyckeln fungerar
    print("  → Kontrollerar API-nyckel...")
    me = requests.get(f"{BASE_URL}/users/me", headers=headers)
    if me.status_code == 401:
        raise Exception("Ogiltig Leadfeeder API-nyckel. Kontrollera config.py.")
    if me.status_code != 200:
        raise Exception(f"Leadfeeder API-fel: {me.status_code} — {me.text}")

    # Hämta konton
    print("  → Hämtar konton...")
    accounts_resp = requests.get(f"{BASE_URL}/accounts", headers=headers)
    if accounts_resp.status_code != 200:
        raise Exception(f"Kunde inte hämta konton: {accounts_resp.status_code} — {accounts_resp.text}")

    accounts = accounts_resp.json().get("data", [])
    if not accounts:
        raise Exception("Inga konton hittades på detta API-konto.")

    account_id = accounts[0]["id"]
    print(f"  → Använder konto: {accounts[0].get('attributes', {}).get('name', account_id)}")

    # Hämta bolag med besöksdata
    print("  → Hämtar bolag med besöksdata...")
    resp = requests.get(
        f"{BASE_URL}/accounts/{account_id}/leads",
        headers=headers,
        params={
            "include": "web_visits",
            "per_page": 100
        }
    )

    if resp.status_code != 200:
        # Fallback: prova utan account_id i URL
        resp = requests.get(
            f"{BASE_URL}/leads",
            headers=headers,
            params={"include": "web_visits", "per_page": 100}
        )

    if resp.status_code != 200:
        raise Exception(f"Kunde inte hämta leads: {resp.status_code} — {resp.text[:300]}")

    data = resp.json().get("data", [])
    print(f"  → Hittade {len(data)} bolag")

    companies = []
    for item in data:
        attrs = item.get("attributes", {})
        visits_raw = attrs.get("web_visits", []) or []

        visits = []
        for v in visits_raw:
            visits.append({
                "date": v.get("date", "")[:10],
                "pages": v.get("pages", []) if isinstance(v.get("pages"), list) else [],
                "duration_seconds": v.get("duration", 0) or 0,
                "source": v.get("source", "Direct") or "Direct"
            })

        companies.append({
            "company_name": attrs.get("name") or attrs.get("company_name") or "Okänt bolag",
            "org_number":   attrs.get("business_id") or item.get("id", ""),
            "industry":     attrs.get("industry") or "",
            "employees":    attrs.get("employee_count") or 0,
            "country":      attrs.get("country") or "",
            "visits":       visits
        })

    return companies
