# app/api/stats.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Video

router = APIRouter()

@router.get("/stats/summary")
def stats_summary(user_id: int = Query(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "Usuario no encontrado"}
    videos = db.query(Video).filter(Video.user_id == user_id).all()
    total_videos = len(videos)
    published_videos = len([v for v in videos if v.published])
    return {
        "total_videos": total_videos,
        "published_videos": published_videos
    }
