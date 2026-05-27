# 🤖 Agent IA - Viral Money Machine

[Español] | [English]

---

## 🇪🇸 Español

Este es un sistema de automatización avanzado para identificar tendencias, buscar productos en Amazon y generar videos cortos virales automáticamente.

### ✨ Características
- **Trend Hunting**: Detección automática de tendencias.
- **Amazon Scraping**: Búsqueda de productos con links de afiliado.
- **IA Multimodal**: Usa Gemini 2.0 (Google) con fallback a Ollama (Local).
- **Edición Automática**: Genera video, audio (TTS) y subtítulos.
- **CEO Mode**: Control total vía Telegram (Voz/Texto).

### 🛠️ Configuración Rápida
1. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   playwright install  # Instala navegadores para scraping
   ```

2. **Configurar variables de entorno**:
   ```bash
   cp .env.example .env
   ```
   Edita `.env` y completa tus credenciales:
   - `GEMINI_API_KEY`: Tu API key de Google Gemini
   - `AMAZON_AFFILIATE_TAG`: Tu tag de afiliado de Amazon
   - `TELEGRAM_BOT_TOKEN`: (Opcional) Para control remoto

3. **Ejecutar**:
   ```bash
   python main.py  # Menú interactivo de prueba
   ```
   
   Otros comandos:
   - Bot Telegram: `python start_auto_mode.py`
   - Night Shift: `python start_night_shift.py`

---

## 🇺🇸 English

An advanced automation system to identify trends, scrape Amazon products, and generate viral short-form videos automatically.

### ✨ Features
- **Trend Hunting**: Automatic trend detection.
- **Amazon Scraping**: Product search with affiliate link injection.
- **Multimodal AI**: Leverages Gemini 2.0 with local Ollama fallback.
- **Auto-Editing**: Automatic video assembly, TTS, and subtitles.
- **CEO Mode**: Full control via Telegram (Voice/Text).

### 🛠️ Quick Setup
1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install  # Install browsers for scraping
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in your credentials:
   - `GEMINI_API_KEY`: Your Google Gemini API key
   - `AMAZON_AFFILIATE_TAG`: Your Amazon affiliate tag
   - `TELEGRAM_BOT_TOKEN`: (Optional) For remote control

3. **Run**:
   ```bash
   python main.py  # Interactive test menu
   ```
   
   Other commands:
   - Telegram Bot: `python start_auto_mode.py`
   - Night Shift: `python start_night_shift.py`

---

