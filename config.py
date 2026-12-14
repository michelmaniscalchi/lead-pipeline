# =============================================================
#  KONFIGURATION — fyll i dina riktiga nycklar här senare
# =============================================================

LEADFEEDER_API_KEY   = "514e5bbf4b97104e3b66f5de8d2359df4bd534b2"
ANTHROPIC_API_KEY    = "DIN_ANTHROPIC_NYCKEL"

DYNAMICS_URL         = "https://endeavorprod.crm4.dynamics.com"
DYNAMICS_CLIENT_ID   = "DIN_AZURE_APP_CLIENT_ID"
DYNAMICS_CLIENT_SECRET = "DIN_AZURE_APP_SECRET"
DYNAMICS_TENANT_ID   = "DIN_AZURE_TENANT_ID"

# --- Scoring-gränser ---
SCORE_CREATE_LEAD    = 40   # >= detta skapas lead i Dynamics
SCORE_WATCH          = 20   # 20–39 hamnar i "bevaka"-listan

# --- Dashboard ---
OUTPUT_FILE          = "dashboard.html"

# --- Din ICP (Ideal Customer Profile) ---
TARGET_INDUSTRIES    = [
    "Tillverkning", "Logistik", "Bygg & Fastighet",
    "Industri", "Teknik & IT", "Energi"
]
TARGET_MIN_EMPLOYEES = 20   # bolag mindre än detta deprioriteras
