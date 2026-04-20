import pandas as pd
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Game, Profile, User 
import auth


# Coloca estas funciones arriba de tu ciclo for index, row in df.iterrows():
def es_verdadero(valor):
    if pd.isna(valor) or valor is None: 
        return False
    # Limpiamos el texto y lo pasamos a mayúsculas
    texto = str(valor).strip().upper()
    # Si la celda está vacía o tiene un valor negativo literal, regresa False
    if texto in ['', 'NAN', 'N', 'NO', 'FALSE', '0']:
        return False
    # Si la celda tiene CUALQUIER OTRA COSA escrita (como "PREVENTA" o "LUDOTECA"), regresa True
    return True


def tiene_premio(valor):
    """Si la celda tiene texto (el nombre del premio), es True. Si está vacía o dice 'N' o 'NaN', es False."""
    if pd.isna(valor): return False
    texto = str(valor).strip().upper()
    return texto not in ['', 'NAN', 'NONE', 'N', 'NO', 'FALSE', '0']


def seed_games(db: Session, csv_path: str):
    try:
        # db.query(Game).delete()
        # db.commit()
        # Verificamos si ya hay juegos para no volver a procesar el Excel si no es necesario
        if db.query(Game).first():
            print("⏩ Los juegos ya existían en la base de datos.")
            return

        print("⏳ Leyendo el archivo de inventario para insertar juegos...")
        # df = pd.read_csv(csv_path)
        df = pd.read_csv(csv_path, encoding='utf-8-sig', skiprows=2)
        # df = pd.read_csv(csv_path, encoding='utf-8-sig')
        df = df.where(pd.notnull(df), None)
        
        games_to_insert = []
        
        for index, row in df.iterrows():
            if not row['SKU']:
                continue
                
            new_game = Game(
                sku=str(row['SKU']).strip(),
                title=str(row.get('Nombre Shopify', '')).strip() if pd.notna(row.get('Nombre Shopify')) else "Sin título",
                msrp_price=float(row['MSRP']) if pd.notna(row.get('MSRP')) else 0.0,
                cost=float(row['Costo']) if pd.notna(row.get('Costo')) else 0.0,
                min_players=int(row['min Jugadores']) if pd.notna(row.get('min Jugadores')) else None,
                max_players=int(row['Max Jugadores']) if pd.notna(row.get('Max Jugadores')) else None,
                play_time=str(row.get('Tiempo', '')).strip() if pd.notna(row.get('Tiempo')) else None,
                age=str(row.get('Edad', '')).strip() if pd.notna(row.get('Edad')) else None,
                video_url=str(row.get('video tutorial', '')).strip() if pd.notna(row.get('video tutorial')) else None,
                
                # --- LOS NUEVOS CAMPOS (Asegúrate de que la primera letra sea mayúscula si así está en Excel) ---
                barcode=str(row.get('Barcode', '')).strip() if pd.notna(row.get('Barcode')) else None,
                proveedor=str(row.get('Proveedor', '')).strip() if pd.notna(row.get('Proveedor')) else None,
                marca=str(row.get('Marca', '')).strip() if pd.notna(row.get('Marca')) else None,
                
                # --- LOS BOOLEANOS BLINDADOS ---
                is_presale=es_verdadero(row.get('Preventa')),
                ludoteca=es_verdadero(row.get('Ludoteca')),
                is_awarded=tiene_premio(row.get('Premios'))
            )
            games_to_insert.append(new_game)
            
        if games_to_insert:
            db.add_all(games_to_insert)
            db.commit()
            print(f"✅ {len(games_to_insert)} juegos insertados correctamente.")
            
    except Exception as e:
        db.rollback()
        print(f"❌ Ocurrió un error al insertar los juegos: {e}")


def seed_database(db: Session):
    # 1. Checar y clavar Perfiles (Esto se queda igualito)
    if not db.query(Profile).first():
        profiles_data = [
            Profile(id=1, description="ROOT"),
            Profile(id=2, description="ADMINISTRADOR"),
            Profile(id=3, description="CAPTURA"),
        ]
        db.add_all(profiles_data)
        db.commit()
        print("✅ Perfiles insertados.")
    else:
        print("⏩ Los perfiles ya existían.")

    # 2. Checar y clavar Usuarios
    if not db.query(User).first():
        users_data = [
            User(
                name="Root",
                email="root@root.com",
                profile=1,
                # 👇 3. Ahora usamos auth.hash_password()
                password=auth.hash_password("12345678"), 
                first_time=0
            ),
            User(
                name="Administrador",
                email="admin@admin.com",
                profile=2,
                password=auth.hash_password("12345678"),
                first_time=0
            ),
            User(
                name="Captura",
                email="captura@captura.com",
                profile=3,
                password=auth.hash_password("12345678"),
                first_time=0
            )
        ]
        db.add_all(users_data)
        db.commit()
        print("✅ Usuarios insertados.")
    else:
        print("⏩ Los usuarios ya existían.")

    seed_games(db, "inventario2026.csv")



# --- EL INTERRUPTOR DE ENCENDIDO ---
if __name__ == "__main__":
    print("Iniciando la forja del conocimiento... (Corriendo seeders)")
    
    # Abrimos la conexión a la base de datos
    db = SessionLocal()
    
    try:
        # Ejecutamos la función maestra
        seed_database(db)
    finally:
        # Siempre es buena práctica cerrar la puerta al salir
        db.close()
        
    print("¡Proceso terminado!")