from apscheduler.schedulers.background import BackgroundScheduler
from app.db.session import SessionLocal
from app.services.aqi_fetcher import fetch_and_store_all

scheduler = BackgroundScheduler()

def fetch_aqi_job():
    print("⏰ Scheduler: fetching AQI data...")
    db = SessionLocal()
    try:
        fetch_and_store_all(db)
    finally:
        db.close()

def start_scheduler():
    scheduler.add_job(fetch_aqi_job, "interval", minutes=15, id="aqi_fetch")
    scheduler.start()
    print("✅ Scheduler started — AQI fetch every 15 minutes")

def stop_scheduler():
    scheduler.shutdown()