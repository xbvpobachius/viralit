from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt

from app.database import get_db
from app.models import Video, User

# =======================
# Configuración de JWT
# =======================
SECRET_KEY = "cambiaesto"  # ⚠️ Sustituye por el mismo valor que uses en auth.py
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

router = APIRouter(
    prefix="/videos",
    tags=["videos"]
)


# =======================
# Utilidades
# =======================
def _parse_datetime_human_or_iso(value: str) -> datetime:
    """
    Acepta "YYYY-MM-DD HH:MM" o ISO (p.ej. "2025-09-01T18:05" o "2025-09-01 18:05:00").
    Devuelve datetime naive (sin tz) para ser consistente con el esquema actual.
    """
    # Intento 1: ISO
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        # Si trae tz, lo "naivizamos" (quitamos tzinfo para seguir tu patrón actual)
        if dt.tzinfo:
            return dt.replace(tzinfo=None)
        return dt
    except Exception:
        pass

    # Intento 2: "YYYY-MM-DD HH:MM"
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M")
    except Exception:
        pass

    # Intento 3: "YYYY-MM-DD HH:MM:SS"
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except Exception:
        pass

    raise HTTPException(status_code=400, detail="Formato de fecha/hora incorrecto. Usa ISO o 'YYYY-MM-DD HH:MM'.")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Obtiene el usuario autenticado desde el JWT.
    Espera que el payload incluya 'user_id'.
    """
    credentials_exception = HTTPException(
        status_code=401,
        detail="No autorizado"
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user


# =======================
# Endpoints
# =======================

@router.get("/")
def list_user_videos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista los vídeos del usuario autenticado.
    """
    videos = db.query(Video).filter(Video.user_id == current_user.id).all()
    return [
        {
            "id": v.id,
            "filename": v.filename,
            "scheduled_time": v.scheduled_time,
            "published": v.published,
            "description": v.description,
            "ig_username": current_user.ig_username,
        }
        for v in videos
    ]


@router.get("/{video_id}")
def get_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Devuelve el detalle de un vídeo del usuario.
    """
    v = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    if not v:
        raise HTTPException(status_code=404, detail="Video no encontrado")
    return {
        "id": v.id,
        "filename": v.filename,
        "scheduled_time": v.scheduled_time,
        "published": v.published,
        "description": v.description,
        "ig_username": current_user.ig_username,
    }


@router.put("/{video_id}/reschedule")
def reschedule_video(
    video_id: int,
    new_time: str = Body(..., embed=True, description="Nueva fecha/hora. ISO o 'YYYY-MM-DD HH:MM'"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cambia la hora de publicación de un vídeo pendiente.
    - new_time: fecha/hora nueva (ISO o 'YYYY-MM-DD HH:MM').
    """
    v = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    if not v:
        raise HTTPException(status_code=404, detail="Video no encontrado")

    dt = _parse_datetime_human_or_iso(new_time)
    v.scheduled_time = dt
    v.published = False  # por si estaba marcado
    db.add(v)
    db.commit()
    db.refresh(v)

    return {
        "message": "Hora de publicación actualizada",
        "video": {
            "id": v.id,
            "filename": v.filename,
            "scheduled_time": v.scheduled_time,
            "published": v.published,
            "description": v.description
        }
    }


@router.patch("/{video_id}/caption")
def update_caption(
    video_id: int,
    caption: Optional[str] = Body(None, embed=True, description="Nuevo caption/descripcion"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Actualiza el caption (description) del vídeo.
    """
    v = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    if not v:
        raise HTTPException(status_code=404, detail="Video no encontrado")

    v.description = (caption or "").strip()
    db.add(v)
    db.commit()
    db.refresh(v)
    return {
        "message": "Caption actualizado",
        "video": {
            "id": v.id,
            "filename": v.filename,
            "scheduled_time": v.scheduled_time,
            "published": v.published,
            "description": v.description
        }
    }


@router.post("/{video_id}/publish-now")
def publish_now(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marca el vídeo para publicar inmediatamente:
    - pone scheduled_time = ahora
    - published = False (por si antes estaba True)
    El scheduler lo cogerá en su siguiente ciclo (hasta cada 60s).
    """
    v = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    if not v:
        raise HTTPException(status_code=404, detail="Video no encontrado")

    v.scheduled_time = datetime.now()
    v.published = False
    db.add(v)
    db.commit()
    db.refresh(v)

    return {
        "message": "Programado para publicar ahora",
        "video": {
            "id": v.id,
            "filename": v.filename,
            "scheduled_time": v.scheduled_time,
            "published": v.published,
            "description": v.description
        }
    }
