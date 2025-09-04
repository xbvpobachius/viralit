import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import accounts, auth, stats, videos
from app.database import Base, engine

# --- NUEVO: scheduler ---
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from pytz import timezone

# Crear tablas si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Cambia esto en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir /media (backend/media)
MEDIA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../media"))
if not os.path.exists(MEDIA_DIR):
    os.makedirs(MEDIA_DIR)
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")

# Routers
app.include_router(accounts.router)
app.include_router(auth.router)
app.include_router(stats.router)
app.include_router(videos.router)

@app.get("/")
def root():
    return {"message": "Viral Cloner backend listo."}

# --- NUEVO: Scheduler que dispara el publisher cada 60s ---
scheduler = BackgroundScheduler(timezone=timezone("Europe/Madrid"))

def _publisher_job():
    try:
        # Import dentro del job para evitar import circular
        from app.services.publisher import publish_due_videos
        publish_due_videos()
    except Exception as e:
        print(f"[SCHEDULER] Error en publish_due_videos: {e}")

@app.on_event("startup")
def _start_scheduler():
    # Revisa cada 60s si hay vídeos cuya hora ya llegó
    scheduler.add_job(
        _publisher_job,
        IntervalTrigger(seconds=60),
        id="publisher_job",
        replace_existing=True,
    )
    scheduler.start()
    print("[SCHEDULER] ✅ Iniciado (cada 60s)")

@app.on_event("shutdown")
def _stop_scheduler():
    scheduler.shutdown(wait=False)
    print("[SCHEDULER] 🛑 Parado")
