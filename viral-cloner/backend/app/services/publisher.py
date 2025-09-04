# app/services/publisher.py
import os
import shlex
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional

from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.database import SessionLocal
from app.models import Video, User

# === CONFIG ===
# Carpeta RAÍZ que CONTIENE la carpeta 'uploader/' (¡no apuntes a ...\uploader, sino a su padre!)
UPLOADER_ROOT = os.getenv(
    "VIRALIT_UPLOADER_ROOT",
    r"C:\Users\ASUS VivoBook\Desktop\viralit\viral-cloner\backend\app\services\Uploader\rednote-instagram-auto-uploader-main"
)
# Intérprete de Python para ejecutar el uploader
PYTHON_EXE = os.getenv("VIRALIT_PYTHON", "python")

# Carpeta 'media' del backend (backend/media) — subir DOS niveles desde services/
MEDIA_DIR = (Path(__file__).resolve().parents[2] / "media").resolve()
os.makedirs(MEDIA_DIR, exist_ok=True)  # crea si no existe

def _due_videos(db: Session) -> List[Tuple[Video, User]]:
    """Devuelve lista de (video, user) vencidos y no publicados, ordenados por hora."""
    now = datetime.now()
    rows: List[Tuple[Video, User]] = []
    q = (
        db.query(Video, User)
        .join(User, User.id == Video.user_id)
        .filter(and_(Video.published == False, Video.scheduled_time <= now))  # noqa: E712
        .order_by(Video.scheduled_time.asc())
        .all()
    )
    for v, u in q:
        rows.append((v, u))
    return rows

def _build_video_path(user: User, video: Video) -> Path:
    """
    Unifica la ruta del archivo de vídeo dentro de MEDIA_DIR.
    Si filename ya incluye '<usuario>\\archivo.mp4', lo respeta;
    si no, monta MEDIA_DIR/<usuario>/<filename>.
    Además normaliza separadores por si en DB hay backslashes.
    """
    raw = str(video.filename).replace("\\", "/")
    fname = Path(raw)
    parts = [p for p in fname.parts if p not in (".",)]
    if parts and (user.ig_username or "") and parts[0].lower() == (user.ig_username or "").lower():
        rel = Path(*parts)  # ya incluye carpeta de usuario
    else:
        rel = Path(user.ig_username or "") / fname.name
    return (MEDIA_DIR / rel).resolve()

def _call_uploader(
    video_path: Path,
    caption: Optional[str],
    username: str,
    password: str,
    debug: bool = True
):
    """
    Ejecuta: python -m uploader -v "<ruta>" -c "<caption>" -d
    en el directorio UPLOADER_ROOT (que DEBE contener la carpeta 'uploader/').
    Pasa credenciales por entorno (no se escribe .env).
    """
    if not video_path.exists():
        raise FileNotFoundError(f"No existe el vídeo: {video_path}")

    cmd = [PYTHON_EXE, "-m", "uploader", "-v", str(video_path)]
    if caption:
        cmd += ["-c", caption]
    if debug:
        cmd += ["-d"]

    env = {
        **os.environ,
        "INSTAGRAM_USERNAME": username,
        "INSTAGRAM_PASSWORD": password,
    }

    print(f"[PUBLISHER] cwd={UPLOADER_ROOT}")
    print(f"[PUBLISHER] Ejecutando: {' '.join(shlex.quote(c) for c in cmd)}")
    subprocess.run(cmd, cwd=str(UPLOADER_ROOT), env=env, check=True)

def publish_due_videos():
    """Publica todos los vídeos vencidos; tras cada éxito, marca published=1."""
    uploader_root = Path(UPLOADER_ROOT).resolve()
    if not uploader_root.exists():
        raise RuntimeError(f"UPLOADER_ROOT no existe: {uploader_root}")
    if not (uploader_root / "uploader").exists():
        raise RuntimeError(
            f"UPLOADER_ROOT debe contener la carpeta 'uploader'. Revisa la ruta: {uploader_root}"
        )
    if not MEDIA_DIR.exists():
        raise RuntimeError(f"MEDIA_DIR no existe: {MEDIA_DIR}")  # debería existir por os.makedirs()

    db = SessionLocal()
    try:
        pendings = _due_videos(db)
        if not pendings:
            print("[PUBLISHER] No hay vídeos pendientes ahora mismo.")
            return

        for video, user in pendings:
            if not user.ig_username or not user.ig_password:
                print(f"[PUBLISHER] ❌ Usuario id={user.id} sin credenciales (saltando)")
                continue

            video_path = _build_video_path(user, video)
            caption = (video.description or "¡Dale like para más!").strip()

            if not video_path.exists():
                print(f"[PUBLISHER] ❌ No existe el archivo: {video_path} (saltando)")
                continue

            print(f"[PUBLISHER] Usuario={user.ig_username}  Video={video_path.name}  Hora={video.scheduled_time}")
            try:
                _call_uploader(
                    video_path,
                    caption,
                    username=user.ig_username,
                    password=user.ig_password,
                    debug=True
                )
                video.published = True
                db.add(video)
                db.commit()
                print("[PUBLISHER] ✅ Publicado y marcado como 'published=1'")
            except subprocess.CalledProcessError as e:
                print(f"[PUBLISHER] ❌ Uploader falló con código {e.returncode} (se mantiene published=0)")
            except Exception as e:
                print(f"[PUBLISHER] ❌ Error inesperado: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    publish_due_videos()
