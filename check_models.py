import os
import google.generativeai as genai
from dotenv import load_dotenv

def verificar_modelos():
    """
    Script de diagnostico para listar modelos disponibles 
    para la API Key actual.
    """
    # Cargar entorno
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("[ERROR] No se encontro GEMINI_API_KEY en .env")
        return

    print("--- DIAGNOSTICO DE MODELOS GEMINI ---")
    print(f"Key detectada: {api_key[:5]}...{api_key[-4:]}")
    
    try:
        genai.configure(api_key=api_key)
        
        print("\nConsultando a Google sobre modelos disponibles...")
        print("(Solo listando modelos que soportan 'generateContent')\n")
        
        found = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f" [DISPONIBLE] Nombre: {m.name}")
                print(f"              Display: {m.display_name}")
                print(f"              Version: {m.version}")
                print("-" * 30)
                found = True
        
        if not found:
            print("[ALERTA] No se encontraron modelos con capacidad de generar texto.")
            print("Verifica si tu API Key tiene permisos habilitados.")

    except Exception as e:
        print(f"\n[FATAL ERROR] Fallo la conexion: {e}")
        print("Posibles causas: Key invalida, Bloqueo regional, Sin internet.")

if __name__ == "__main__":
    verificar_modelos()