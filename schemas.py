from typing import List, Optional
import uuid
from pydantic import BaseModel, EmailStr, model_validator
from datetime import datetime
from uuid import UUID

class LoginRequest(BaseModel):
    email: str
    password: str


class ChangePasswordRequest(BaseModel):
    new_password: str
    confirm_password: str

    # Esto es el equivalente a la regla "confirmed" de Laravel
    @model_validator(mode='after')
    def check_passwords_match(self):
        if self.new_password != self.confirm_password:
            raise ValueError('Las contraseñas no coinciden')
        return self
    

class UserResponse(BaseModel):
    id: UUID | str
    name: str
    email: str
    profile: int
    first_time: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True # Esto permite que Pydantic lea los datos de SQLAlchemy


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    profile: int


# Esquema para recibir imágenes desde React
class GameImageUpdate(BaseModel):
    id: Optional[uuid.UUID] = None  # Si trae ID, ya existe. Si es None, es una imagen nueva.
    url: str
    is_primary: bool = False


# Tu esquema de actualización del juego
class GameUpdate(BaseModel):
    title: Optional[str] = None
    msrp_price: Optional[float] = None
    cost: Optional[float] = None
    video_url: Optional[str] = None
    description: Optional[str] = None
    images: Optional[List[GameImageUpdate]] = None
