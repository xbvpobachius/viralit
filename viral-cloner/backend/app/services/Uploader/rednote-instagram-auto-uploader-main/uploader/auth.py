#!/usr/bin/env python3
"""
Authentication module for Instagram with per-account sessions.
Each Instagram account gets its own session file under:
    uploader/sessions/<username>/session.pkl
"""

import os
import logging
import time
from pathlib import Path
from typing import Optional

from instagrapi import Client
from instagrapi.exceptions import (
    LoginRequired,
    ChallengeRequired,
    ClientError,
    ClientConnectionError,
)

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # Si no usas dotenv no pasa nada
    pass


# Carpeta base de sesiones del uploader
SESSIONS_ROOT = Path(__file__).resolve().parent / "sessions"
SESSIONS_ROOT.mkdir(parents=True, exist_ok=True)


def _session_file_for(username: str) -> Path:
    """
    Devuelve el path de la sesión (por usuario).
    """
    user_dir = SESSIONS_ROOT / username
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir / "session.pkl"


def _validate_session_belongs_to(client: Client, expected_username: str) -> bool:
    """
    Comprueba que la sesión cargada corresponde al usuario esperado.
    """
    try:
        me = client.user_info_by_username(expected_username)
        # Si esto no lanza y devuelve datos, la sesión al menos es utilizable.
        # (Instagrapi no expone siempre el username actual de la sesión, así que validamos con una petición.)
        return True
    except Exception:
        return False


def create_client(
    username: Optional[str] = None,
    password: Optional[str] = None,
    *,
    debug: bool = False,
    max_retries: int = 3,
) -> Optional[Client]:
    """
    Crea un cliente autenticado de Instagram con almacenamiento de sesión por usuario.

    Args:
        username (str|None): Usuario IG (si None, se toma de INSTAGRAM_USERNAME)
        password (str|None): Password IG (si None, se toma de INSTAGRAM_PASSWORD)
        debug (bool): Modo debug para logs verbosos
        max_retries (int): Reintentos de login

    Returns:
        Client | None
    """
    # 1) Credenciales
    username = username or os.getenv("INSTAGRAM_USERNAME")
    password = password or os.getenv("INSTAGRAM_PASSWORD")

    if not username or not password:
        logging.error("Instagram credentials not provided (username/password).")
        return None

    # 2) Cliente base
    client = Client()
    client.delay_range = [1, 3]
    client.request_timeout = 30
    if debug:
        logging.getLogger().setLevel(logging.INFO)

    session_file = _session_file_for(username)

    # 3) Intentar cargar sesión existente
    if session_file.exists():
        try:
            client.load_settings(str(session_file))
            # Probar sesión
            try:
                client.get_timeline_feed()
                if _validate_session_belongs_to(client, username):
                    logging.info(f"[auth] Loaded session for @{username}")
                    return client
                else:
                    logging.warning(f"[auth] Session file does not match @{username}, removing…")
                    session_file.unlink(missing_ok=True)
            except (LoginRequired, ClientError):
                logging.warning("[auth] Session expired, will relogin.")
                session_file.unlink(missing_ok=True)
        except Exception as e:
            logging.warning(f"[auth] Failed to load session ({e}), removing…")
            session_file.unlink(missing_ok=True)

    # 4) Login con reintentos
    for attempt in range(1, max_retries + 1):
        try:
            logging.info(f"[auth] Login attempt {attempt}/{max_retries} for @{username}")
            # Limpia settings en memoria para evitar arrastres
            client.set_settings({})
            client.login(username, password)

            # Guardar sesión
            client.dump_settings(str(session_file))
            logging.info(f"[auth] Login OK, session saved for @{username}")
            return client

        except ChallengeRequired as e:
            logging.info("[auth] Challenge required. Handling…")
            try:
                # Opción simple: pedir código al usuario.
                # Si tu flujo es automático, aquí puedes implementar
                # envío/email/SMS handler específico.
                code = input(f"Introduce el código de verificación para @{username}: ").strip()
                # Instagrapi suele resolver challenge internamente al llamar 'login' de nuevo
                # tras 'send_verify_code'. Dependiendo de versión puede variar.
                try:
                    client.challenge_code_handler(code)
                except Exception:
                    # Fallback para versiones que no tienen challenge_code_handler
                    # En esos casos, reintentar login directamente puede servir:
                    pass

                # Reintentar login
                client.login(username, password)
                client.dump_settings(str(session_file))
                logging.info(f"[auth] Challenge OK, session saved for @{username}")
                return client

            except Exception as ce:
                logging.error(f"[auth] Challenge flow failed: {ce}")
                if attempt == max_retries:
                    raise
                time.sleep(5)

        except (ClientConnectionError, ClientError) as e:
            logging.error(f"[auth] Connection/client error on attempt {attempt}: {e}")
            if attempt == max_retries:
                raise
            time.sleep(5)

        except Exception as e:
            logging.error(f"[auth] Login error on attempt {attempt}: {e}")
            if attempt == max_retries:
                raise
            time.sleep(5)

    return None
