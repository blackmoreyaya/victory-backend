import re
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Game
from youtube_transcript_api import YouTubeTranscriptApi
# 1. Importamos la NUEVA librería
from google import genai

# 2. Configuramos el cliente con la nueva sintaxis
API_KEY = "AIzaSyBf7Z_72W_9I20_gHaeDjXcZFppjWm2Gho"
client = genai.Client(api_key=API_KEY)

def extraer_video_id(url):
    if not url: return None
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

def obtener_transcripcion(video_id):
    try:
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript = ytt_api.fetch(video_id, languages=['es', 'en'])
        texto_crudo = " ".join([fragmento.text for fragmento in fetched_transcript])
        return texto_crudo[:15000] 
    except Exception as e:
        # Ya no imprimimos error, lo manejamos en silencio porque sabemos que muchos están caídos
        return None

def generar_descripcion(titulo, texto_video=None):
    """La IA ahora es inteligente: si no hay video, improvisa con el título"""
    
    if texto_video:
        prompt = f"""
        Eres un experto vendedor de juegos de mesa. 
        Basado en la siguiente transcripción de un tutorial, escribe una descripción épica y atractiva para vender el juego '{titulo}'.
        Estructúralo en 2 párrafos cortos y una viñeta final de "Por qué te encantará". No menciones el video.
        
        Transcripción: {texto_video}
        """
    else:
        prompt = f"""
        Eres un experto vendedor de juegos de mesa.
        Escribe una descripción épica, atractiva y precisa para vender el famoso juego de mesa '{titulo}'.
        Habla de sus mecánicas o temática general. Estructúralo en 2 párrafos cortos y una viñeta final de "Por qué te encantará".
        """
    
    try:
        # Usamos la nueva sintaxis y el modelo más reciente (2.5-flash)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"  ❌ Error de la IA al generar texto: {e}")
        return None

def correr_magia_ai():
    print("Iniciando la forja automática de descripciones...")
    db = SessionLocal()
    
    try:
        juegos_pendientes = db.query(Game).filter(
            (Game.description.is_(None) | (Game.description == ''))
        ).all()
        
        print(f"Encontramos {len(juegos_pendientes)} juegos esperando su historia.")
        
        for juego in juegos_pendientes:
            print(f"\nProcesando: {juego.title}")
            video_id = extraer_video_id(juego.video_url) if juego.video_url else None
            transcripcion = None
            
            if video_id:
                print("  📥 Intentando extraer guion del video...")
                transcripcion = obtener_transcripcion(video_id)
            
            # EL PLAN DE RESPALDO
            if not transcripcion:
                print("  ⚠️ Sin video disponible. Creando reseña experta basada en el título...")
            else:
                print("  ✨ Creando reseña precisa basada en el video...")
                
            descripcion_final = generar_descripcion(juego.title, transcripcion)
            
            if descripcion_final:
                juego.description = descripcion_final
                db.commit()
                print("  ✅ ¡Descripción forjada y guardada!")
                
    finally:
        db.close()
        print("\n¡Proceso de IA terminado!")

if __name__ == "__main__":
    correr_magia_ai()

