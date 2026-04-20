import jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext

# En producción, esto debería ir en un archivo .env
SECRET_KEY = "tu_super_clave_secreta_para_firmar_tokens_aqui" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 # El token durará 7 días

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Función para verificar la contraseña en el login
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# Función para encriptar (puedes importarla en tu seeder desde aquí ahora)
def hash_password(password: str):
    return pwd_context.hash(password)

# Función para crear el JWT
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt