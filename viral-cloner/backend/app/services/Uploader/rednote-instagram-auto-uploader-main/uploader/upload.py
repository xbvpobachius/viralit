#!/usr/bin/env python3
"""
Upload helpers for Instagram Reels
"""
import os
from pathlib import Path
from typing import Optional

from .auth import create_client  # usa el auth con sesiones por usuario (sessions/<user>/session.pkl)

def _validate_video(video_path: str):
    p = Path(video_path)
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if p.suffix.lower() != ".mp4":
        # Puedes relajar esto si subes .mov/.avi re-encodeados
        raise ValueError("Only .mp4 files are supported for now")

def upload_reel(
    video_path: str,
    caption: str,
    *,
    username: Optional[str] = None,
    password: Optional[str] = None,
    debug: bool = False,
) -> Optional[str]:
    """
    Subir un Reel a Instagram.

    Args:
        video_path (str): ruta del .mp4
        caption (str): texto del Reel
        username (str|None): usuario IG (si None, se toma de env INSTAGRAM_USERNAME)
        password (str|None): password IG (si None, se toma de env INSTAGRAM_PASSWORD)
        debug (bool): modo debug

    Returns:
        media_id (str) | None
    """
    _validate_video(video_path)

    # Credenciales: CLI > ENV
    username = username or os.getenv("INSTAGRAM_USERNAME")
    password = password or os.getenv("INSTAGRAM_PASSWORD")
    if not username or not password:
        raise RuntimeError("Missing credentials: username/password")

    # Autenticación (con sesiones por cuenta)
    cl = create_client(username=username, password=password, debug=debug)
    if not cl:
        raise RuntimeError("Could not create authenticated client")

    # Subida como Reel
    # instagrapi: clip_upload(path, caption)
    media = cl.clip_upload(video_path, caption or "#reels")
    # Devuelve media dict-like con id
    media_id = None
    try:
        media_id = getattr(media, "id", None) or (media and media.dict().get("id"))
    except Exception:
        pass
    return media_id or None
