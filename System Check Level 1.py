import sys
import pandas as pd
from pytrends.request import TrendReq
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup

def analizar_tendencia_pytrends(keyword):
    """
    Consulta Google Trends para ver el interés en los últimos 30 días.
    Retorna un string con el análisis de la tendencia.
    """
    print(f"📊 Analizando tendencias para: '{keyword}'...")
    try:
        # Inicializar Pytrends en español y zona horaria adecuada
        pytrends = TrendReq(hl='es-ES', tz=60)
        
        # Construir payload: últimos 30 días ('today 1-m'), geo España ('ES')
        pytrends.build_payload([keyword], cat=0, timeframe='today 1-m', geo='ES', gprop='')
        
        data = pytrends.interest_over_time()
        
        if data.empty:
            return "⚠️ No hay suficientes datos de tendencia para analizar."

        # Lógica simple de tendencia: Comparar promedio de primeros 5 días vs últimos 5
        # Esto suaviza picos diarios irrelevantes.
        inicio_avg = data[keyword].head(5).mean()
        final_avg = data[keyword].tail(5).mean()
        
        cambio_porcentual = ((final_avg - inicio_avg) / (inicio_avg + 0.01)) * 100 # +0.01 evita div por cero

        direccion = "📈 SUBE" if cambio_porcentual > 0 else "📉 BAJA"
        return f"Tendencia en ES (30 días): {direccion} (Cambio aprox: {cambio_porcentual:.2f}%)"

    except Exception as e:
        return f"⚠️ Error al conectar con Pytrends: {e}"

def scraping_amazon_hibrido(keyword):
    """
    Navega con Playwright y extrae datos con BeautifulSoup.
    Retorna una lista de diccionarios con los top 3 productos.
    """
    print(f"🛒 Iniciando navegación en Amazon.es para: '{keyword}'...")
    resultados = []
    
    try:
        with sync_playwright() as p:
            # Lanzamos navegador. Headless=False para que veas la "prueba de sistema" visualmente.
            # Amazon es sensible a bots, un User-Agent real es crucial.
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            )
            page = context.new_page()

            # 1. Navegación
            page.goto("https://www.amazon.es", timeout=60000)

            # Manejo de Cookies (Selector común en Amazon ES)
            try:
                # Espera corta para ver si aparece el pop-up
                page.wait_for_selector("#sp-cc-accept", timeout=3000) 
                page.click("#sp-cc-accept")
                print("✅ Cookies aceptadas.")
            except PlaywrightTimeout:
                print("ℹ️ No apareció banner de cookies o ya fue gestionado.")

            # 2. Búsqueda con Locator Inteligente
            # Buscamos el input por su ID estándar o nombre
            search_input = page.locator("input[name='field-keywords']")
            search_input.wait_for(state="visible")
            search_input.fill(keyword)
            search_input.press("Enter")

            # 3. Espera Inteligente de Resultados
            # Esperamos a que cargue el contenedor de resultados principal
            # 's-search-result' es un atributo data-component-type estable en Amazon
            selector_resultados = 'div[data-component-type="s-search-result"]'
            page.wait_for_selector(selector_resultados, timeout=10000)
            print("✅ Resultados cargados. Extrayendo HTML...")

            # 4. Extracción de HTML (Snapshot)
            html_content = page.content()
            
            browser.close()

            # 5. Parsing con BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Buscamos todos los contenedores de resultados
            items = soup.select(selector_resultados)

            contador = 0
            for item in items:
                if contador >= 3: break # Solo queremos los primeros 3

                # Extracción de Título (buscando h2 y tags internos)
                title_tag = item.select_one("h2 a span")
                title = title_tag.get_text().strip() if title_tag else "Título no disponible"

                # Extracción de Precio
                # Amazon usa span.a-offscreen para el precio oculto accesible y span.a-price-whole para visual
                price_tag = item.select_one("span.a-price span.a-offscreen")
                price = price_tag.get_text().strip() if price_tag else "Precio no disponible"

                resultados.append({
                    "rank": contador + 1,
                    "titulo": title,
                    "precio": price
                })
                contador += 1

    except Exception as e:
        print(f"❌ Error Crítico durante la navegación/scraping: {e}")
        return []

    return resultados

# --- EJECUCIÓN DEL SYSTEM CHECK ---
if __name__ == "__main__":
    termino = "teclado gamer"
    
    print("--- 🚀 INICIANDO SYSTEM CHECK NIVEL 1 ---")
    
    # Paso 1: Tendencias
    analisis_tendencia = analizar_tendencia_pytrends(termino)
    print(f"\nResultados Pytrends: {analisis_tendencia}")
    print("-" * 40)

    # Paso 2 y 3: Navegación y Extracción
    top_productos = scraping_amazon_hibrido(termino)
    
    print("\nResultados Amazon:")
    if top_productos:
        for prod in top_productos:
            print(f"#{prod['rank']} | Precio: {prod['precio']} | Prod: {prod['titulo'][:60]}...")
    else:
        print("⚠️ No se pudieron extraer productos.")
        
    print("\n--- ✅ SYSTEM CHECK FINALIZADO ---")