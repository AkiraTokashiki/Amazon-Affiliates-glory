import logging
import google.generativeai as genai
from modules.night_shift.config_loader import load_config

logger = logging.getLogger("NIGHT_SHIFT_PROMPTS")

class PromptGenerator:
    def __init__(self):
        try:
            config = load_config()
            api_key = config["GEMINI_API_KEY"]
            genai.configure(api_key=api_key)
            
            # Priority list of models based on user preference and availability
            self.models = [
                "gemini-2.0-flash",     # Standard 2.0 (Stable)
                "gemini-2.0-flash-exp", # Experimental
                "gemini-1.5-flash"      # Fallback
            ]
            self.model = None
            self._init_model()
            
        except Exception as e:
            logger.error(f"Failed to configure Gemini for prompts: {e}")

    def _init_model(self):
        for model_name in self.models:
            try:
                # Test initialization
                m = genai.GenerativeModel(model_name)
                logger.info(f"Prompt Generator using model: {model_name}")
                self.model = m
                self.current_model_name = model_name
                return
            except Exception:
                continue
        logger.warning("Could not load specific Gemini 2.0 models, falling back to default.")
        self.model = genai.GenerativeModel("gemini-1.5-flash")
        self.current_model_name = "gemini-1.5-flash"

    def generate_prompt(self, emotion: str) -> str:
        """
        Generates a short, natural sentence in neutral Argentine Spanish for the given emotion.
        """
        if not self.model:
            return "Error: AI Model not loaded."

        prompt_text = f"""
        ACT AS: A scriptwriter for voice acting training.
        TASK: Write ONE short sentence (10-15 words) in Spanish (Argentina, Neutral).
        EMOTION: {emotion.upper()}
        
        CONSTRAINTS:
        - No swearing (sin malas palabras).
        - Natural, conversational tone.
        - Must be easy to understand for Spanish or Mexican speakers (neutral slang).
        - Do NOT include quotes or labels, just the sentence.
        
        EXAMPLE (Angry): "No puedo creer que otra vez se haya cortado la luz en medio de la reunión."
        EXAMPLE (Happy): "¡Qué buena noticia, al final pudimos conseguir las entradas para el recital!"
        
        OUTPUT:
        """
        
        try:
            response = self.model.generate_content(prompt_text)
            return response.text.strip().replace('"', '')
        except Exception as e:
            logger.error(f"Error generating prompt with primary model: {e}")
            
            # Fallback to 1.5 Flash if not already using it
            if "1.5" not in self.current_model_name:
                try:
                    logger.info("Retrying with gemini-1.5-flash...")
                    fallback_model = genai.GenerativeModel("gemini-1.5-flash")
                    response = fallback_model.generate_content(prompt_text)
                    return response.text.strip().replace('"', '')
                except Exception as e2:
                    logger.error(f"Fallback failed: {e2}")
            
            return f"Error: {str(e)}"
