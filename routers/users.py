from fastapi import APIRouter, Depends, HTTPException, status
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import or_
from auth import hash_password
from database import SessionLocal
from sqlalchemy.orm import Session
from typing import List
from models import User
from routers.authentication import get_current_user
import schemas




router = APIRouter(
    prefix="/users",
    tags=["Users"] # Esto agrupa las rutas bonito en la documentación de Swagger
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.get("/", response_model=Page[schemas.UserResponse])
def get_all_users(
        search: str = None,
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ):
    if current_user.profile != 1 and current_user.profile != 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="No tienes permisos para ver esta sección"
        )
        
    # 2. Preparamos la consulta (sin ejecutar el .all())
    query = db.query(User).filter(User.status == True)

    if search:
        query = query.filter(
            or_(
                User.name.ilike(f"%{search}%"), # ilike es case-insensitive
                User.email.ilike(f"%{search}%")
            )
        )
    
    # 3. Dejamos que la librería haga la magia del conteo y la división
    return paginate(db, query.order_by(User.name.asc()))


@router.post("/", response_model=schemas.UserResponse)
def create_user(
        user: schemas.UserCreate, 
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ):
    # Solo el Root puede crear usuarios
    if current_user.profile != 1 and current_user.profile != 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="No tienes permisos para crear usuarios"
        )
        
    # Verificamos que el correo no exista ya en la base de datos
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    # Creamos el usuario con contraseña genérica y first_time en 0
    hashed_password = hash_password("12345678") # Contraseña por defecto
    
    new_user = User(
        name=user.name,
        email=user.email,
        profile=user.profile,
        password=hashed_password,
        first_time=0  # Obligamos a que la cambie al entrar
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@router.put("/{user_id}", response_model=schemas.UserResponse)
def update_user(
        user_id: str, # Recibimos el ID por la URL
        user_update: schemas.UserCreate, # Reciclamos el esquema de creación
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ):
    # Solo el Root puede editar
    if current_user.profile != 1 and current_user.profile != 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="No tienes permisos para editar usuarios"
        )

    # Buscamos al usuario en la base de datos
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Si está intentando cambiar el correo, verificamos que no lo tenga ya otra persona
    if db_user.email != user_update.email:
        existing_email = db.query(User).filter(User.email == user_update.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Este correo ya está siendo usado por otro usuario")

    # Actualizamos los datos
    db_user.name = user_update.name
    db_user.email = user_update.email
    db_user.profile = user_update.profile
    
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.delete("/{user_id}")
def delete_user(
        user_id: str, 
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ):
    if current_user.profile != 1 and current_user.profile != 2:
        raise HTTPException(status_code=403, detail="No tienes permisos para eliminar")
        
    # ¡Blindaje extra! Evitamos que el Root se suicide digitalmente
    if str(current_user.id) == str(user_id):
        raise HTTPException(status_code=400, detail="No puedes eliminar tu propia cuenta")

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # 🔥 LA BAJA LÓGICA 🔥
    db_user.status = False
    db.commit()
    
    return {"message": "Usuario eliminado correctamente"}


@router.post("/{user_id}/reset-password")
def reset_user_password(
        user_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
    if current_user.profile != 1 and current_user.profile != 2:
        raise HTTPException(status_code=403, detail="No autorizado")

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Regresamos a valores de fábrica
    db_user.password = hash_password("12345678")
    db_user.first_time = 0
    db.commit()

    return {"message": "Contraseña reseteada correctamente"}