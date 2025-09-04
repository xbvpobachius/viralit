from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class AccountCreate(BaseModel):
    ig_username: str
    ig_password: str
    target_account: str
    videos_por_dia: int
    tipo_clonacion: str

class UserBase(BaseModel):
    id: int
    ig_username: str

    class Config:
        from_attributes = True  # Pydantic v2+ compat

class VideoInfo(BaseModel):
    id: int
    filename: str
    scheduled_time: datetime
    published: bool

    class Config:
        from_attributes = True

# Para listar vídeos del usuario, si lo necesitas
class VideosResponse(BaseModel):
    videos: List[VideoInfo]

    class Config:
        from_attributes = True

# Opcional: Esquema para login (si lo usas en el endpoint)
class LoginSchema(BaseModel):
    username: str
    password: str

# Opcional: Respuesta de autenticación
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
