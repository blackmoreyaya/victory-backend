from fastapi import APIRouter, Depends, HTTPException, status
from database import SessionLocal
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from models import User
import schemas
import auth
import jwt



router = APIRouter(
    # prefix="/ventas",
    tags=["Auth"] # Esto agrupa las rutas bonito en la documentación de Swagger
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Tu endpoint de Login
@router.post("/login")
def login(request: schemas.LoginRequest, db: Session = Depends(get_db)):
    # 1. Buscar al usuario por email en la base de datos
    user = db.query(User).filter(User.email == request.email).first()
    
    # 2. Si no existe o la contraseña no coincide, lanzamos error 401
    if not user or not auth.verify_password(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )
        
    # 3. Crear el payload del token (los datos que van dentro del JWT)
    access_token = auth.create_access_token(
        data={"sub": user.email, "id": str(user.id), "profile": user.profile}
    )
    
    # 4. Devolver la respuesta que tu Redux en React está esperando
    return {
        "token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "profile": user.profile,
            "first_time": user.first_time # ¡Aquí está la magia para tu frontend!
        }
    }


# 1. Este es nuestro "Middleware" de Autenticación
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    # Si el token falla, preparamos el error 401
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Desencriptamos el token usando nuestra llave secreta de auth.py
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="El token ha expirado")
    except jwt.InvalidTokenError:
        raise credentials_exception
        
    # Buscamos al usuario en la BD
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
        
    return user


# 2. La ruta protegida para cambiar la contraseña
@router.post("/change-password")
def change_password(
    request: schemas.ChangePasswordRequest, 
    # Al pedir "current_user", FastAPI ejecuta automáticamente el middleware de arriba
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    # Encriptamos la nueva contraseña
    hashed_pw = auth.hash_password(request.new_password)
    
    # Actualizamos el usuario
    current_user.password = hashed_pw
    current_user.first_time = 1 # ¡Aquí completamos el ciclo!
    
    # Guardamos en la base de datos
    db.commit()
    db.refresh(current_user)
    
    return {
        "message": "Contraseña actualizada correctamente", 
        "first_time": current_user.first_time
    }