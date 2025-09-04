from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    ig_username = Column(String, unique=True, index=True, nullable=False)
    ig_password = Column(String, nullable=False)
    target_account = Column(String)
    videos_por_dia = Column(Integer)
    tipo_clonacion = Column(String)
    is_admin = Column(Boolean, default=False)  # Para admin panel
    videos = relationship("Video", back_populates="owner", cascade="all, delete-orphan")
    calendar_entries = relationship("Calendar", back_populates="user", cascade="all, delete-orphan")

class Video(Base):
    __tablename__ = "videos"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    scheduled_time = Column(DateTime)
    published = Column(Boolean, default=False)
    description = Column(String, nullable=True)   # <-- Nuevo campo para la descripción del reel
    owner = relationship("User", back_populates="videos")

class Calendar(Base):
    __tablename__ = "calendar"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    video_file = Column(String)
    fecha = Column(String)  # Si quieres puedes cambiarlo a Date si lo manejas como date
    hora = Column(String)
    user = relationship("User", back_populates="calendar_entries")
