import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger("NIGHT_SHIFT_CONFIG")

def load_config():
    """
    Loads and validates necessary configuration variables.
    Returns a dictionary with config values.
    """
    config = {
        "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN"),
        "ALLOWED_CHAT_ID": os.getenv("ALLOWED_CHAT_ID"),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY"),
    }

    missing = [key for key, val in config.items() if val is None]
    
    if missing:
        logger.error(f"Missing configuration variables: {', '.join(missing)}")
        raise ValueError(f"Missing configuration variables: {', '.join(missing)}")

    return config
