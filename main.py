import sys
import logging
import asyncio
import os
from modules.content_gen import ContentGenerator, AudioGenerator
from config import Config

# Importaciones de Modulos
# Usamos bloques try/except para diagnositco rapido si falta algun archivo
try:
    from modules.market_research import TrendAnalyzer
    from modules.sourcing import AmazonScraper
    from modules.content_gen import ContentGenerator
except ImportError as e:
    print(f"[FATAL ERROR] Falta un modulo o archivo: {e}")
    sys.exit(1)

# Crear directorios necesarios antes de configurar logging
os.makedirs("output/logs", exist_ok=True)
os.makedirs("output/temp", exist_ok=True)
os.makedirs("output/final_videos", exist_ok=True)

# Configuracion de Logging (Formato limpio sin emojis)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%H:%M:%S',
    handlers=[
        logging.FileHandler("output/logs/system.log", mode='a', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("ORCHESTRATOR")

def mostrar_menu():
    print("\n" + "="*50)
    print("      FACELESS AUTOMATION SYSTEM - v1.2 (STABLE)")
    print("="*50)
    print("1. [TEST] Ejecutar Pipeline Completo (Mock)")
    print("2. [MODULE] Market Research (Pytrends)")
    print("3. [MODULE] Sourcing (Amazon Scraper)")
    print("4. [MODULE] Content Gen (Gemini AI)")
    print("5. Salir")
    print("-" * 50)

def iniciar_sistema():
    logger.info("Iniciando secuencia principal...")
    print("\n[INFO] Esta funcionalidad unira todos los modulos pronto.")
    print("[TODO] Implementar paso de datos: Trends -> Amazon -> Gemini -> Video.")

def main():
    logger.info(f"Sistema inicializado. Headless Mode: {Config.HEADLESS_MODE}")
    
    while True:
        mostrar_menu()
        opcion = input(">> Selecciona una opcion: ")

        if opcion == "1":
            iniciar_sistema()
            
        elif opcion == "2":
            print("\n--- [MODULO] MARKET RESEARCH ---")
            raw_input = input("Keywords semilla (ej: teclado, mouse): ")
            semillas = [k.strip() for k in raw_input.split(",") if k.strip()]
            
            if semillas:
                try:
                    analizador = TrendAnalyzer(geo='ES')
                    res = analizador.filtrar_tendencias_positivas(semillas)
                    print(f"\n[RESULTADOS] Encontradas: {len(res)}")
                    for item in res:
                        print(f" * {item['keyword']} (+{item['growth_percent']}%)")
                except Exception as e:
                    logger.error(f"Error en Trends: {e}")
            
        elif opcion == "3":
            print("\n--- [MODULO] AMAZON SOURCING ---")
            keyword = input("Producto a buscar: ")
            if keyword:
                scraper = AmazonScraper()
                try:
                    prods = scraper.buscar_productos(keyword)
                    for p in prods:
                        print(f"\n[ITEM] {p['titulo'][:50]}...")
                        print(f"       Precio: {p['precio']} | Rating: {p['rating']}")
                except Exception as e:
                    logger.error(f"Error Scraper: {e}")
                finally:
                    scraper.cerrar()

        elif opcion == "4":
            print("\n--- [MODULO] CONTENT GEN (TEXTO + AUDIO) ---")
            
            try:
                # 1. Generacion de Texto (Gemini)
                print("Step 1: Generando Guion con Gemini 2.0...")
                text_gen = ContentGenerator()
                
                producto_mock = {
                    "titulo": "Teclado Mecanico Logitech G Pro TKL RGB",
                    "precio": "129.99",
                    "rating": "4.8",
                    "origen": "Amazon"
                }
                
                guion = text_gen.generar_guion(producto_mock)
                
                print("\n" + "="*10 + " GUION RAW " + "="*10)
                # Impresion segura ASCII
                try:
                    print(guion)
                except:
                    print(guion.encode('ascii', 'ignore').decode('ascii'))
                print("="*35)

                # 2. Generacion de Audio (Edge TTS)
                print("\nStep 2: Convirtiendo a Voz Neural (Edge-TTS)...")
                audio_gen = AudioGenerator() # Usa voz por defecto AlvaroNeural
                
                # Ejecutamos la funcion asincrona dentro del flujo sincrono
                ruta_audio = asyncio.run(audio_gen.generar_audio(guion, "test_locucion.mp3"))

                if ruta_audio:
                    print(f"\n✅ PROCESO COMPLETADO.")
                    print(f"📁 Audio guardado en: {ruta_audio}")
                    print("👉 Ve a la carpeta 'output/temp' y reproduce el archivo para verificar la voz.")
                else:
                    print("\n❌ Error al generar el audio.")

            except Exception as e:
                print(f"[ERROR INTEGRAL] {e}")

        elif opcion == "5":
            print("[SHUTDOWN] Cerrando sistema.")
            break
        else:
            print("[ERROR] Opcion no valida.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[STOP] Interrupcion manual.")
        sys.exit(0)