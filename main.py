
from fastapi import FastAPI
from fastapi_pagination import add_pagination
from contextlib import asynccontextmanager
from database import engine, SessionLocal
from fastapi.middleware.cors import CORSMiddleware
import models
import seeders
from routers import authentication, products, users


# 1. Crear las tablas en la base de datos (Equivalente a php artisan migrate)
# Esto lee tu archivo models.py y construye las tablas en tu BD
models.Base.metadata.create_all(bind=engine)

# 2. Configurar el "Lifespan" (Cosas que pasan al prender la API)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Abrimos una sesión de la base de datos
    db = SessionLocal()
    try:
        # Corremos el seeder (Equivalente a php artisan db:seed)
        seeders.seed_database(db)
    finally:
        # Siempre cerramos la conexión
        db.close()
    yield # Aquí la API se queda prendida escuchando peticiones

# 3. Inicializar FastAPI con el lifespan que acabamos de crear
app = FastAPI(lifespan=lifespan)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # Permite todos los métodos (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"], # Permite todas las cabeceras (incluyendo la de Authorization con tu Token)
)

add_pagination(app)

app.include_router(authentication.router)
app.include_router(users.router)
app.include_router(products.router)


@app.get("/")
def home():
    return {
        "mensaje": "¡API funcionando!",
        "estado": "Migraciones y seeders ejecutados correctamente"
    }


