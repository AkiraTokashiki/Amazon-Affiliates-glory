import os
from pathlib import Path

# Definición de la arquitectura del proyecto
PROJECT_STRUCTURE = {
    "modules": [
        "market_research",  # Pytrends, APIs de datos
        "sourcing",         # Amazon, Shein Scrapers
        "content_gen",      # LLMs, Image Gen, Video Gen
        "social_upload"     # Uploaders para TikTok/YT/IG
    ],
    "utils": [
        "logger",           # Sistema de logs centralizado
        "helpers"           # Funciones comunes (limpieza de texto, manejo de fechas)
    ],
    "data": [               # MEJORA: Separar output final de datos intermedios
        "raw",              # HTMLs crudos, JSONs sin procesar
        "processed"         # Datasets limpios listos para el generador de video
    ],
    "output": [
        "videos",           # Archivos .mp4 finales
        "thumbnails",       # Miniaturas generadas
        "logs"              # Archivos .log
    ]
}

FILES_TO_CREATE = {
    "config.py": """import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    # Configuración General
    HEADLESS_MODE = os.getenv("HEADLESS_MODE", "True").lower() == "true"
    DEFAULT_TIMEOUT = 30000  # ms
    
    # Rutas Base
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

    # Configuración de Scraping
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
""",
    "main.py": "", # Se llenará después
    ".env": "HEADLESS_MODE=False\n# Añade aquí tus API KEYS (OPENAI_API_KEY, etc.)",
    ".gitignore": "venv/\n__pycache__/\n.env\noutput/\ndata/raw/\n*.log\n.DS_Store",
    "requirements.txt": "playwright\nbeautifulsoup4\npytrends\npandas\npython-dotenv\nopenai\n"
}

def create_structure():
    base_path = Path.cwd()
    print(f"🚀 Iniciando construcción de arquitectura en: {base_path}")

    # 1. Crear Directorios
    for folder, subfolders in PROJECT_STRUCTURE.items():
        # Crear carpeta padre
        (base_path / folder).mkdir(exist_ok=True)
        # Crear __init__.py en la carpeta padre para que sea un paquete Python
        (base_path / folder / "__init__.py").touch()
        
        for sub in subfolders:
            # Crear subcarpetas
            path = base_path / folder / sub
            path.mkdir(exist_ok=True, parents=True)
            # Crear __init__.py en subcarpetas (solo si son módulos de código, no data/output)
            if folder in ["modules", "utils"]:
                (path / "__init__.py").touch()
                print(f"   📂 Paquete creado: {folder}.{sub}")
            else:
                print(f"   📁 Directorio creado: {folder}/{sub}")

    # 2. Crear Archivos Base
    for filename, content in FILES_TO_CREATE.items():
        file_path = base_path / filename
        if not file_path.exists():
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"   📄 Archivo creado: {filename}")
        else:
            print(f"   ⚠️ El archivo {filename} ya existe. Omitiendo.")

    print("\n✅ Arquitectura 'Faceless System' desplegada con éxito.")
    print("👉 Siguiente paso: Copia el código de main.py y ejecuta 'pip install -r requirements.txt'")

if __name__ == "__main__":
    create_structure()