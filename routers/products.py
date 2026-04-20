import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from database import SessionLocal
from models import Game
import models
import schemas


router = APIRouter(
    prefix="/products",
    tags=["Products"] # Esto agrupa las rutas bonito en la documentación de Swagger
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.get("/")
def get_all_games(db: Session = Depends(get_db)):
    # joinedload le dice a la BD: "tráeme los juegos y haz un JOIN automático con sus imágenes"
    games = db.query(Game).options(joinedload(Game.images)).order_by(Game.title).all()
    return games




@router.put("/{game_id}")
def update_game(game_id: uuid.UUID, game_data: schemas.GameUpdate, db: Session = Depends(get_db)):
    # 1. Buscamos el juego en la base de datos
    db_game = db.query(models.Game).filter(models.Game.id == game_id).first()
    
    if not db_game:
        raise HTTPException(status_code=404, detail="El juego no fue encontrada")

    # Convertimos los datos que mandó React a un diccionario, ignorando lo que no se envió
    update_dict = game_data.model_dump(exclude_unset=True)

    # 2. LA MAGIA DE LAS IMÁGENES
    if 'images' in update_dict:
        incoming_images = update_dict.pop('images')
        
        # Mapeamos las imágenes que ya tiene el juego en la BD
        current_images = {img.id: img for img in db_game.images}
        
        # Extraemos los IDs de las imágenes que React nos está enviando
        incoming_ids = [img['id'] for img in incoming_images if img.get('id')]

        # PASO A: Eliminar las fotos que el usuario borró en React (las que ya no vienen en la lista)
        for img_id, img_obj in current_images.items():
            if img_id not in incoming_ids:
                db.delete(img_obj)

        # PASO B: Actualizar existentes o Crear nuevas
        for img_data in incoming_images:
            if img_data.get('id') and img_data['id'] in current_images:
                # Si ya existía, solo actualizamos si es la portada y la URL
                current_img = current_images[img_data['id']]
                current_img.is_primary = img_data['is_primary']
                current_img.url = img_data['url']
            else:
                # Si no trae ID, es una foto nueva que el usuario pegó
                new_image = models.GameImage(
                    game_id=db_game.id,
                    url=img_data['url'],
                    is_primary=img_data.get('is_primary', False)
                )
                db.add(new_image)

    # 3. Actualizar el resto de los campos (título, precio, etc.)
    for key, value in update_dict.items():
        setattr(db_game, key, value)

    # 4. Guardamos todo de un solo golpe
    db.commit()
    db.refresh(db_game)
    
    return db_game