from app.db.session import SessionLocal
from app.models.aqi import Station

DELHI_STATIONS = [
    {"id": "delhi-anand-vihar",  "name": "Anand Vihar",   "latitude": 28.6469, "longitude": 77.3152},
    {"id": "delhi-ito",          "name": "ITO",            "latitude": 28.6289, "longitude": 77.2399},
    {"id": "delhi-punjabi-bagh", "name": "Punjabi Bagh",   "latitude": 28.6663, "longitude": 77.1317},
    {"id": "delhi-rk-puram",     "name": "RK Puram",       "latitude": 28.5640, "longitude": 77.1855},
    {"id": "delhi-mandir-marg",  "name": "Mandir Marg",    "latitude": 28.6361, "longitude": 77.2006},
    {"id": "delhi-dwarka",       "name": "Dwarka",         "latitude": 28.5921, "longitude": 77.0460},
]

def seed_stations():
    db = SessionLocal()
    try:
        for s in DELHI_STATIONS:
            exists = db.query(Station).filter(Station.id == s["id"]).first()
            if not exists:
                db.add(Station(city="Delhi", is_active=True, **s))
        db.commit()
        print(f"✅ Seeded {len(DELHI_STATIONS)} Delhi stations")
    finally:
        db.close()

if __name__ == "__main__":
    seed_stations()