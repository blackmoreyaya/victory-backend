import uuid
from datetime import datetime
from sqlalchemy import Boolean, Column, Float, String, Integer, ForeignKey, DateTime, Text, Uuid, func
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relación inversa para acceder a los usuarios de este perfil
    users = relationship("User", back_populates="profile_rel")

class User(Base):
    __tablename__ = "users"

    # Usamos Uuid nativo y le pasamos uuid.uuid4 para que lo genere automáticamente
    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    
    # Llave foránea y su índice, igual que en Laravel
    profile = Column(Integer, ForeignKey("profiles.id"), index=True, nullable=True)
    
    first_time = Column(Integer, default=0)
    status = Column(Boolean, default=True)
    password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relación para poder hacer cosas como user.profile_rel.description
    profile_rel = relationship("Profile", back_populates="users")


class Game(Base):
    __tablename__ = 'games'

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    sku = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)          # El "Nombre Shopify" del Excel
    msrp_price = Column(Float, nullable=False)      # El precio de venta
    cost = Column(Float, nullable=False)            # Para calcular ganancias
    min_players = Column(Integer)
    max_players = Column(Integer)
    play_time = Column(String)                      # Ej: "45-60 min"
    age = Column(String)                            # Ej: "12+"
    video_url = Column(String)                      # Aquí guardamos el link de YouTube
    description = Column(Text)                      # El texto que yo generaré después
    is_presale = Column(Boolean, default=False)
    is_awarded = Column(Boolean, default=False)
    ludoteca = Column(Boolean, default=False)  # El nuevo booleano
    barcode = Column(String, index=True, nullable=True)
    proveedor = Column(String, nullable=True)
    marca = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    images = relationship("GameImage", back_populates="game", cascade="all, delete-orphan")


class GameImage(Base):
    __tablename__ = 'game_images'
    
    id = Column(Uuid, primary_key=True, default=uuid.uuid4, index=True)
    # Vinculamos la imagen al ID del juego
    game_id = Column(Uuid, ForeignKey('games.id', ondelete="CASCADE"), nullable=False)
    url = Column(String, nullable=False)
    # Este booleano es vital para saber cuál es la portada del catálogo
    is_primary = Column(Boolean, default=False) 
    
    # Relación de vuelta al juego
    game = relationship("Game", back_populates="images")