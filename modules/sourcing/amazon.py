import logging
import time
import random
import os
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
from config import Config

logger = logging.getLogger(__name__)

# Configuración de Afiliado desde variable de entorno
AMAZON_TAG_DEFAULT = os.getenv("AMAZON_AFFILIATE_TAG", "charo23-21")

class AmazonScraper:
    def __init__(self):
        """
        Inicializa AmazonScraper usando configuración estándar de Playwright.
        """
        logger.info("[INIT] Inicializando AmazonScraper (Modo Estándar)...")
        
        self.p = sync_playwright().start()
        self.amazon_tag = getattr(Config, 'AMAZON_TAG', AMAZON_TAG_DEFAULT)
        
        # Lanzamos el navegador sin argumentos de evasión complejos, 
        # confiando en un comportamiento limpio.
        self.browser = self.p.chromium.launch(
            headless=Config.HEADLESS_MODE
        )
        
        # Contexto estándar
        self.context = self.browser.new_context(
            user_agent=Config.USER_AGENT,
            viewport={'width': 1280, 'height': 800}
        )
        self.page = None

    def _limpiar_precio(self, texto_precio):
        """Limpia el formato del precio."""
        if not texto_precio: return "0.00"
        clean = texto_precio.replace("€", "").replace("us$", "").replace("\xa0", "").strip()
        clean = clean.replace("\n", "").replace(",", ".")
        if clean.count(".") > 1:
            clean = clean.replace(".", "", clean.count(".") - 1)
        return clean

    def _generar_link(self, asin):
        """Genera el link de afiliado."""
        if not asin: return None
        return f"https://www.amazon.es/dp/{asin}?tag={self.amazon_tag}"

    def _extraer_titulo_cascada(self, item_soup):
        """Intenta varios selectores para encontrar el título."""
        # Intento 1
        tag = item_soup.select_one("h2 a span")
        if tag: return tag.get_text().strip()
        # Intento 2
        tag = item_soup.select_one("span.a-text-normal")
        if tag: return tag.get_text().strip()
        # Intento 3
        tag = item_soup.select_one("h2")
        if tag: return tag.get_text().strip()
        return "Titulo No Disponible"

    def buscar_productos(self, keyword, limite=3):
        resultados = []
        logger.info(f"[BUSQUEDA] Iniciando búsqueda para: '{keyword}'")

        try:
            self.page = self.context.new_page()
            
            # Navegación
            logger.info("🌐 Entrando a Amazon.es...")
            self.page.goto("https://www.amazon.es", timeout=Config.DEFAULT_TIMEOUT)
            
            # Manejo de Cookies (Si aparece)
            try:
                accept_btn = self.page.locator("#sp-cc-accept")
                if accept_btn.is_visible(timeout=3000):
                    accept_btn.click()
                    time.sleep(1)
            except:
                pass

            # Búsqueda usando método nativo de Playwright para escritura lenta
            input_selector = "#twotabsearchtextbox"
            search_input = self.page.locator(input_selector)
            
            # Esperamos que sea visible
            search_input.wait_for(state="visible")
            
            # [CLAVE] press_sequentially: Escribe caracter por caracter con delay
            # Esto soluciona el problema de "escribir muy rápido" sin usar hacks.
            logger.info(f"⌨️  Escribiendo '{keyword}'...")
            search_input.press_sequentially(keyword, delay=150) 
            
            time.sleep(1) # Pausa técnica
            self.page.press(input_selector, "Enter")

            # Espera de resultados
            result_selector = 'div[data-component-type="s-search-result"]'
            try:
                self.page.wait_for_selector(result_selector, timeout=15000)
            except PlaywrightTimeout:
                logger.error("❌ Timeout esperando resultados (Posible Captcha o error de carga).")
                # Si estamos en modo visual, damos tiempo al usuario para ver qué pasó
                if not Config.HEADLESS_MODE:
                    time.sleep(5)
                self.page.close()
                return []

            # Extracción
            html = self.page.content()
            soup = BeautifulSoup(html, 'html.parser')
            self.page.close()

            items = soup.select(result_selector)
            
            contador = 0
            for item in items:
                if contador >= limite: break

                asin = item.get('data-asin')
                if not asin: continue 

                title = self._extraer_titulo_cascada(item)
                
                # Extracción de precio (Cascada)
                raw_price = None
                price_tag = item.select_one("span.a-price span.a-offscreen")
                if price_tag: raw_price = price_tag.get_text()
                else:
                    price_whole = item.select_one("span.a-price-whole")
                    if price_whole: raw_price = price_whole.get_text()

                clean_price = self._limpiar_precio(raw_price)

                # Extracción de Rating (Texto)
                rating = "N/A"
                # Buscamos el texto alternativo genérico (funciona mejor que buscar estrellas específicas)
                rating_tag = item.select_one("span.a-icon-alt") 
                if rating_tag:
                    rating = rating_tag.get_text().split(" ")[0]

                img_tag = item.select_one("img.s-image")
                img_url = img_tag['src'] if img_tag else None
                affiliate_link = self._generar_link(asin)

                if img_url and affiliate_link: 
                    resultados.append({
                        "id": asin,
                        "titulo": title,
                        "precio": clean_price,
                        "rating": rating,
                        "imagen_url": img_url,
                        "affiliate_link": affiliate_link,
                        "origen": "Amazon"
                    })
                    contador += 1

            logger.info(f"[EXITO] {len(resultados)} productos encontrados.")
            return resultados

        except Exception as e:
            logger.error(f"[ERROR] Excepción general: {e}")
            if self.page: self.page.close()
            return []

    def cerrar(self):
        logger.info("[SHUTDOWN] Cerrando navegador.")
        if self.context: self.context.close()
        if self.browser: self.browser.close()
        if self.p: self.p.stop()