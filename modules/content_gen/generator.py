import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv

# Asegurar carga de variables de entorno
load_dotenv()
logger = logging.getLogger(__name__)

class ContentGenerator:
    def __init__(self):
        """
        Configura el cliente Gemini.
        Actualizado para usar la serie GEMINI 2.0 segun diagnostico del usuario.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.critical("[CRITICAL] No se encontro GEMINI_API_KEY en .env")
            raise ValueError("Falta la GEMINI_API_KEY en el archivo .env")

        genai.configure(api_key=api_key)
        
        # LISTA DE PRIORIDAD (GEMINI 2.0 SERIES)
        # Segun tu diagnostico, tu API Key tiene acceso a estos modelos.
        # El orden prioriza potencia vs velocidad.
        self.modelos_candidatos = [
            'gemini-2.0-flash',       # Prioridad 1: El mas nuevo y potente de la serie Flash
            'gemini-2.0-flash-lite',  # Prioridad 2: Version ligera y ultra-rapida
            'gemini-flash-latest'     # Prioridad 3: Alias dinamico de fallback
        ]
        
        logger.info(f"[INIT] Generador listo. Candidatos (Serie 2.0): {self.modelos_candidatos}")

    def generar_guion(self, producto):
        """
        Genera un guion de venta intentando multiples modelos de la lista.
        """
        titulo = producto.get('titulo', 'Producto desconocido')
        precio = producto.get('precio', 'Consultar precio')
        rating = producto.get('rating', 'N/A')
        
        # Prompt optimizado para Venta Viral
        prompt = f"""
        ACTUA COMO: Un experto Copywriter para TikTok.
        TAREA: Escribir un guion de video corto (15-30s) altamente viral.
        
        PRODUCTO:
        - Nombre: {titulo}
        - Precio: {precio}
        - Rating: {rating}
        
        ESTRUCTURA OBLIGATORIA:
        1. GANCHO (Stop Scroll): Frase impactante visual o auditiva.
        2. PROBLEMA: Dolor del usuario.
        3. SOLUCION (El producto): Beneficio clave.
        4. LLAMADA A LA ACCION (CTA): Imperativa y clara.
        
        TONO: Energetico, persuasivo, Espanol de Espana.
        FORMATO: Texto plano limpio (sin markdown complejo).
        """

        # --- LOGICA DE REINTENTO Y FALLBACK ROBUSTA ---
        last_error = None

        for nombre_modelo in self.modelos_candidatos:
            try:
                logger.info(f"[AI] Intentando generar con modelo: {nombre_modelo}...")
                
                # Instanciamos el modelo dinamicamente
                model = genai.GenerativeModel(nombre_modelo)
                
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        candidate_count=1,
                        temperature=0.75 # Un poco mas creativo para la serie 2.0
                    )
                )
                
                if response.text:
                    logger.info(f"[SUCCESS] Guion generado exitosamente con {nombre_modelo}.")
                    return response.text
                
            except Exception as e:
                logger.warning(f"[WARNING] Fallo modelo {nombre_modelo}: {e}")
                last_error = e
                # No lanzamos error aun, probamos el siguiente de la lista
                continue 

        # Si llegamos aqui, ningun modelo funciono
        logger.error("[FATAL] Todos los modelos de la Serie 2.0 fallaron.")
        return f"Error de Generacion IA: {last_error}"