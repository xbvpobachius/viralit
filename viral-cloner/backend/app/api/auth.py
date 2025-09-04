from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
import jwt
from datetime import datetime, timedelta

router = APIRouter()  # <-- ¡DEFINIR ANTES DE USAR!

# Configuración del JWT
SECRET_KEY = "cambiaesto"  # ¡Cambia esto por una clave fuerte en producción!
ALGORITHM = "HS256"

# Esquema de datos de login
class LoginData(BaseModel):
    ig_username: str
    ig_password: str

# Función para crear el JWT
def create_access_token(data: dict, expires_delta=None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=2)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Endpoint para login
@router.post("/auth/login")
def login(data: LoginData, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.ig_username == data.ig_username).first()
    if not user or user.ig_password != data.ig_password:
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    # Genera el token
    access_token = create_access_token({
        "user_id": user.id,
        "ig_username": user.ig_username,
        "is_admin": user.is_admin
    })
    return {"access_token": access_token, "token_type": "bearer"}
