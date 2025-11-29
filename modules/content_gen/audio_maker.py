import os
import re
import logging
import edge_tts
import asyncio

logger = logging.getLogger(__name__)

class AudioGenerator:
    def __init__(self, voice="es-ES-AlvaroNeural"):
        """
        Inicializa el generador de audio TTS.
        Voz por defecto: AlvaroNeural (Masculina, España, Energetica).
        Otras opciones: 'es-ES-ElviraNeural', 'es-AR-TomasNeural'.
        """
        self.voice = voice
        # Definir ruta de salida temporal
        self.output_dir = os.path.join("output", "temp")
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info(f"[INIT] AudioGenerator listo. Voz: {self.voice}")

    def _limpiar_texto_para_tts(self, texto_raw):
        """
        Elimina marcadores de guion que no deben leerse en voz alta.
        Ej: Elimina "[GANCHO]", "1. PROBLEMA:", "**Hola**".
        """
        # 1. Eliminar negritas de Markdown (ej: **Texto**)
        texto = texto_raw.replace("*", "")
        
        # 2. Eliminar referencias de estructura entre corchetes (ej: [GANCHO])
        texto = re.sub(r"\[.*?\]", "", texto)
        
        # 3. Eliminar enumeraciones explicitas al inicio de linea (ej: "1. GANCHO:")
        # Busca numero + punto + texto en mayusculas + dos puntos
        texto = re.sub(r"^\d+\.\s+[A-Z\s\(\)]+:", "", texto, flags=re.MULTILINE)
        
        # 4. Eliminar lineas que sean solo etiquetas (ej: "CTA:")
        texto = re.sub(r"^[A-Z\s]+:$", "", texto, flags=re.MULTILINE)

        # 5. Limpieza final de espacios extra
        texto = "\n".join([line.strip() for line in texto.split("\n") if line.strip()])
        return texto

    async def generar_audio(self, texto_guion, nombre_archivo="audio_temp.mp3"):
        """
        Genera un archivo MP3 a partir del texto.
        Es una funcion asincrona (requiere await).
        """
        texto_limpio = self._limpiar_texto_para_tts(texto_guion)
        ruta_completa = os.path.join(self.output_dir, nombre_archivo)
        
        logger.info(f"[TTS] Generando audio ({len(texto_limpio)} caracteres)...")
        logger.info(f"[TTS] Guardando en: {ruta_completa}")

        try:
            communicate = edge_tts.Communicate(texto_limpio, self.voice)
            await communicate.save(ruta_completa)
            
            if os.path.exists(ruta_completa):
                logger.info("[SUCCESS] Archivo de audio generado correctamente.")
                return ruta_completa
            else:
                logger.error("[ERROR] El archivo no aparece en disco.")
                return None
                
        except Exception as e:
            logger.error(f"[ERROR] Fallo en Edge-TTS: {e}")
            return None