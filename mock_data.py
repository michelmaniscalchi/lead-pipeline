"""
Mock-data som simulerar svar från Leadfeeder och Dynamics 365.
Byts ut mot riktiga API-anrop när nycklar finns på plats.
"""

from datetime import datetime, timedelta

def get_leadfeeder_visits():
    """Simulerar Leaffeeders /visits endpoint."""
    today = datetime.today()

    return [
        {
            "company_name": "Volvo Lastvagnar AB",
            "org_number": "556013-9700",
            "industry": "Tillverkning",
            "employees": 850,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=0)).isoformat(),
                    "pages": ["/", "/produkter", "/priser", "/kontakt"],
                    "duration_seconds": 420,
                    "source": "Google"
                },
                {
                    "date": (today - timedelta(days=3)).isoformat(),
                    "pages": ["/produkter", "/case-studies"],
                    "duration_seconds": 280,
                    "source": "Direct"
                },
                {
                    "date": (today - timedelta(days=8)).isoformat(),
                    "pages": ["/om-oss"],
                    "duration_seconds": 90,
                    "source": "LinkedIn"
                },
            ]
        },
        {
            "company_name": "Skanska Sverige AB",
            "org_number": "556033-9086",
            "industry": "Bygg & Fastighet",
            "employees": 1200,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=1)).isoformat(),
                    "pages": ["/priser", "/demo"],
                    "duration_seconds": 310,
                    "source": "Google"
                },
            ]
        },
        {
            "company_name": "Northvolt AB",
            "org_number": "559024-8048",
            "industry": "Energi",
            "employees": 340,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=0)).isoformat(),
                    "pages": ["/", "/integrationer", "/priser"],
                    "duration_seconds": 540,
                    "source": "Direct"
                },
                {
                    "date": (today - timedelta(days=5)).isoformat(),
                    "pages": ["/integrationer"],
                    "duration_seconds": 200,
                    "source": "Direct"
                },
            ]
        },
        {
            "company_name": "Klarna Bank AB",
            "org_number": "556737-0431",
            "industry": "Fintech",
            "employees": 4500,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=12)).isoformat(),
                    "pages": ["/blogg/artikel-1"],
                    "duration_seconds": 65,
                    "source": "Twitter"
                },
            ]
        },
        {
            "company_name": "Capio AB",
            "org_number": "556552-1799",
            "industry": "Vård & Omsorg",
            "employees": 12000,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=2)).isoformat(),
                    "pages": ["/", "/produkter", "/case-studies", "/priser", "/kontakt"],
                    "duration_seconds": 680,
                    "source": "Google"
                },
                {
                    "date": (today - timedelta(days=9)).isoformat(),
                    "pages": ["/produkter"],
                    "duration_seconds": 150,
                    "source": "Google"
                },
            ]
        },
        {
            "company_name": "Bergman & Beving AB",
            "org_number": "556034-8590",
            "industry": "Industri",
            "employees": 175,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=0)).isoformat(),
                    "pages": ["/priser", "/demo", "/kontakt"],
                    "duration_seconds": 390,
                    "source": "LinkedIn"
                },
            ]
        },
        {
            "company_name": "Lilla Bygg HB",
            "org_number": "969700-1234",
            "industry": "Bygg & Fastighet",
            "employees": 4,
            "country": "SE",
            "visits": [
                {
                    "date": (today - timedelta(days=1)).isoformat(),
                    "pages": ["/priser"],
                    "duration_seconds": 45,
                    "source": "Google"
                },
            ]
        },
    ]


def get_dynamics_existing_companies():
    """Simulerar befintliga bolag i Dynamics 365 CRM."""
    return [
        {"org_number": "556737-0431", "status": "kund",          "owner": "Anna Svensson"},
        {"org_number": "556552-1799", "status": "pågående affär", "owner": "Björn Lindqvist"},
    ]
